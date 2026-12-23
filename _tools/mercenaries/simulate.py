"""Execute the mod's ledger and assignment effects offline. No game launch.

Only used commands are implemented. Engine inputs, random draws, geography,
events, external APIs and combat observations are controlled test fixtures.
"""
import math
import operator
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"intelligence"))
from pdx_parse import MOD, parse

def read(path):
    return parse(path.read_text(encoding="utf-8-sig"))

DEFS={k:v for sub in ("scripted_effects","scripted_triggers")
      for p in (MOD/"common"/sub).glob("*Mercenaries*.txt") for k,_,v in read(p)}
# The national spending rule is run as shipped, so a test sees the same refusal as the game.
NATIONAL={"scripted_effects/IC_Economic_Scripted_Effects.txt":("cwic_try_elective_spend","cwic_post_funded_spend"),
          "scripted_triggers/IC_Economic_System_Triggers.txt":("cwic_can_afford_elective",)}
for source,wanted in NATIONAL.items():
    found={k:v for k,_,v in read(MOD/"common"/source) if k in wanted}
    assert set(found)==set(wanted),source
    DEFS.update(found)
CMP={"=":operator.eq,"<":operator.lt,">":operator.gt}

class Game:
    def __init__(self):
        self.db={0:{}}
        for i in (1,2,3):
            self.db[i]=dict(currentMoney=2,political_power=200,capital=100+i,owned_states=[100+i])
            self.db[100+i]=dict(owner=i,controller=i)
        self.stack=[1]
        self.tmp={}
        self.economy=True
        self.rule="DEFAULT"
        self.wars=set()
        self.date=(1949,5,23)
        self.draw=0
        self.trace=[]
        self.events=[]
        # The days an event was sent ahead, by (country, id), where it was.
        self.delays={}
        self.frm=None
        # A test's own answer to a random draw, by the variable drawn into.
        self.rolls={}
        # A historical game, and what an effect took from or added to a state's resources.
        self.historical=True
        self.resources=[]
    @property
    def d(self):
        return self.db[self.stack[-1]]
    def ref(self,k):
        if k=="capital_scope":
            return self.d["capital"]
        if k in ("THIS","PREV"):
            return self.stack[-1 if k=="THIS" else -2]
        if k=="ROOT":
            return self.stack[0]
        if k=="FROM":
            return self.frm
        return self.val(k[4:])
    def field(self,k):
        d=self.d
        if k.startswith(("PREV.","THIS.","ROOT.","FROM.","global.")):
            a,k=k.split(".",1)
            d=self.db[0 if a=="global" else self.ref(a)]
        if "^" in k:
            k,i=k.split("^")
            return d,k,"num" if i=="num" else int(self.val(i))
        return d,k,None
    def val(self,k):
        if isinstance(k,list):
            x=0
            for op,_,v in k:
                y=self.val(v) if op!="round" else 0
                x={"value":y,"add":x+y,"subtract":x-y,"multiply":x*y,"round":math.floor(x+0.5)}[op]
            return x
        try:
            return float(k)
        except ValueError:
            pass
        if k in ("PREV.id","THIS.id","ROOT.id","FROM.id","PREV","THIS","ROOT","FROM"):
            return self.ref(k.split(".")[0])
        if k in self.tmp:
            return self.tmp[k]
        d,key,i=self.field(k)
        if i=="num":
            return len(d.get(key,[]))
        if i is None:
            return d.get(key,0)
        return d[key][i] if key in d else 0
    def assign(self,k,v,temp=False):
        if temp:
            self.tmp[k]=v
            return
        d,key,i=self.field(k)
        if i is None:
            d[key]=v
        else:
            d[key][i]=v
    def nested(self,i,body,fn):
        if i not in self.db:
            return False
        self.stack.append(i)
        try:
            return fn(body)
        finally:
            self.stack.pop()
    def branch(self,body):
        taken=False
        for k,o,v in body:
            if k in ("if","else_if","else"):
                if k=="if":
                    taken=False
                if not taken and self.truth([e for e in v if e[0]=="limit"]):
                    taken=True
                    yield from self.branch([e for e in v if e[0]!="limit"])
            else:
                yield k,o,v
    def truth(self,body):
        return all(self.one(k,o,v) for k,o,v in self.branch(body))
    def one(self,k,o,v):
        yes=v=="yes"
        if k in ("AND","limit"):
            return self.truth(v)
        if k=="custom_trigger_tooltip":
            return self.truth([e for e in v if e[0]!="tooltip"])
        if k=="NOT":
            return not self.truth(v)
        if k=="OR":
            return any(self.truth([e]) for e in v)
        if k=="any_of":
            for i in self.val(v[0][2]) or []:
                self.tmp[v[1][2]]=i
                if self.truth(v[2:]):
                    return True
            return False
        if k=="check_variable":
            return all(CMP[c](self.val(a),self.val(b)) for a,c,b in v)
        if k in DEFS:
            return self.truth(DEFS[k])==yes
        if k.startswith("var:") or k in ("capital_scope","PREV","ROOT","FROM"):
            return self.nested(self.ref(k),v,self.truth)
        if k in ("has_country_flag","has_variable"):
            return v in self.d
        if k=="has_global_flag":
            return v in self.db[0]
        if k=="any_country":
            return any(self.nested(i,v,self.truth) for i in (1,2,3))
        if k=="date":
            return CMP[o](self.date,tuple(map(int,v.split("."))))
        if k=="DOC":
            return self.nested(3,v,self.truth)
        if k=="has_game_rule":
            return v[-1][2]==self.rule
        if k in ("cwic_economy_enabled","cwic_economy_disabled"):
            return (k.endswith("enabled")==self.economy)==yes
        if k=="has_war_with" and v=="COG":
            return False
        if k=="has_war_with":
            return frozenset((self.stack[-1],self.ref(v))) in self.wars
        if k=="has_war":
            return any(self.stack[-1] in war for war in self.wars)==yes
        if k=="original_tag":
            return v==self.d.get("tag")
        if k=="tag" and v!="PREV":
            return v==self.d.get("tag")
        if k in ("is_owned_by","is_controlled_by","tag"):
            return v=="PREV" and self.ref(v)==self.d.get({"is_owned_by":"owner","is_controlled_by":"controller","tag":"id"}[k],self.stack[-1])
        if k in ("num_of_controlled_states","industrial_complex","air_base","infrastructure"):
            # A state's own figure where a test gives it one.
            return CMP[o](self.d.get(k,3),self.val(v))
        if k=="has_state_flag":
            return v in self.d
        if k=="is_coastal":
            return bool(self.d.get("coastal"))==yes
        if k=="has_tech":
            return v not in self.d.get("no_tech",())
        if k=="has_manpower":
            return CMP[o](self.d.get("manpower",1000),self.val(v))
        if k=="has_equipment":
            return all(CMP[c](self.d.get(a,0),float(b)) for a,c,b in v)
        if k=="has_political_power":
            return CMP[o](self.val("political_power"),self.val(v))
        if k in ("always","exists","insurgency_check","has_government"):
            return yes
        if k in ("is_ai","has_capitulated","CWIC_has_exceeded_maximum_divisions",
                 "CWIC_indochina_wartime_cap_active","cwic_esp_has_service","cwic_esp_network_at_least"):
            return not yes
        if k=="country_exists":
            return any(isinstance(d,dict) and d.get("tag")==v for d in self.db.values())
        if k=="has_template":
            return False
        if k=="is_historical_focus_on":
            return self.historical==yes
        if k=="has_completed_focus":
            return v in self.d.get("focuses",())
        if k.endswith("_temp_variable"):
            self.execute([(k,o,v)])
            return True
        raise ValueError(("trigger",k))
    def run(self,i,key,frm=None):
        # frm is the country a targeted decision or an event names as FROM.
        self.tmp.clear()
        self.stack=[i]
        self.frm=frm
        self.execute(DEFS["cwic_merc_"+key])
    def execute(self,body):
        for k,_,v in self.branch(body):
            if k in DEFS:
                self.execute(DEFS[k])
            elif k.startswith("var:") or k in ("capital_scope","PREV","ROOT","FROM"):
                self.nested(self.ref(k),v,self.execute)
            elif k=="random_country":
                # The only use is a scope for an effect that writes global arrays.
                self.nested(1,[e for e in v if e[0]!="limit"],self.execute)
            elif k=="cwic_change_money":
                # As the national effect: a debit the cash does not cover empties it and borrows the rest.
                change=self.val("money_change_temp")
                if change<0 and -change>self.d["currentMoney"]:
                    self.d["borrowed"]=round(self.d.get("borrowed",0)-change-self.d["currentMoney"],5)
                    self.d["currentMoney"]=0
                else:
                    self.d["currentMoney"]=round(self.d["currentMoney"]+change,5)
            elif k=="add_political_power":
                self.d["political_power"]+=self.val(v)
            elif k=="set_variable_to_random":
                args={a:b for a,_,b in v}
                low=self.draw if args["var"]=="cm_draw" else self.val(args.get("min",0))
                self.assign(args["var"],self.rolls.get(args["var"],low))
            elif k in ("add_to_array","remove_from_array"):
                a,_,b=v[0]
                d,key,_=self.field(a)
                arr=d.setdefault(key,[])
                if k=="add_to_array":
                    arr.append(self.val(b))
                else:
                    arr.remove(self.val(b))
            elif k=="clear_array":
                self.d[v]=[]
            elif k=="round_variable":
                self.assign(v,math.floor(self.val(v)+0.5))
            elif k.startswith("clamp_"):
                args={a:b for a,_,b in v}
                self.assign(args["var"],max(self.val(args["min"]),min(self.val(args["max"]),self.val(args["var"]))),"temp" in k)
            elif k in ("clear_variable","clr_country_flag","clr_state_flag"):
                self.d.pop(v,None)
            elif k in ("set_country_flag","set_global_flag","set_state_flag"):
                # Seen in the game on 2026-12-22 (fixture_company.py): a flag written with days and no
                # value is not set at all; has_country_flag stays false. With value = 1 it is set.
                held={a:b for a,_,b in v} if not isinstance(v,str) else {"flag":v,"value":1}
                if self.val(held.get("value",0 if "days" in held else 1))>0:
                    (self.db[0] if k=="set_global_flag" else self.d)[held["flag"]]=1
            elif k.endswith("_variable"):
                a,_,b=v[0]
                x,y=self.val(a),self.val(b)
                y={"set":y,"add":x+y,"subtract":x-y,"multiply":x*y,"divide":x/y if y else 0,"modulo":math.fmod(x,y) if y else 0}[k.split("_")[0]]
                # The game keeps five decimals. Without this a price of 0.009 would not equal nine thousandths.
                self.assign(a,round(y,5) if isinstance(y,float) else y,"temp" in k)
            elif k in ("for_loop_effect","for_each_loop","for_each_scope_loop"):
                args={a:b for a,_,b in v}
                code=[e for e in v if e[0] not in ("array","index","value","start","end","break")]
                stop=args.get("break")
                if stop:
                    self.tmp[stop]=0
                items=range(int(self.val(args.get("start",0))),int(self.val(args["end"]))) if "end" in args else list(self.val(args["array"]) or [])
                for j,x in enumerate(items):
                    self.tmp[args.get("index","i")]=j
                    self.tmp[args.get("value","v")]=x
                    if k=="for_each_scope_loop":
                        self.nested(x,code,self.execute)
                    else:
                        self.execute(code)
                    if stop and self.tmp.get(stop):
                        break
            elif k=="hidden_effect":
                self.execute(v)
            elif k in ("country_event","random","random_list","add_opinion_modifier","army_experience","division_template","create_unit","add_dynamic_modifier","add_stability","add_war_support","add_equipment_to_stockpile","add_tech_bonus","add_manpower",
                       "add_corps_commander_role","remove_unit_leader_role","custom_effect_tooltip","damage_building","news_event","add_resource"):
                self.trace.append(k)
                if k=="add_resource":
                    held=dict((a,b) for a,_,b in v)
                    self.resources.append((held["type"],float(held["amount"]),int(held["state"])))
                if k=="country_event":
                    held=dict((a,b) for a,_,b in v)
                    self.events.append((self.stack[-1],held["id"]))
                    if "days" in held:
                        self.delays[(self.stack[-1],held["id"])]=int(held["days"])
            else:
                raise ValueError(("effect",k))
