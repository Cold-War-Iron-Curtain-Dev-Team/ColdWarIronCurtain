"""All control states are also checked inside the click effect before mutation."""
from common import *
from catalogue import *

objects, triggers, actions = [], [], []
TABS = ["Headquarters","Personnel","Squads","Ordnance","Research","Contracts","Deployments","Global Market","Finances","Archives"]
OWN = call("has_company")
BASED = call("based")
FREE = call("free_person")
IDLE = check("cm_phase = 0")
READY = check("cm_out^cm_s = 0")
def tab(n):
    return check(f"cm_tab = {n}")

def visible(key, test):
    if test:
        triggers.append(block(key+"_visible",test))

def icon(key,x,y,sprite,test="",scale=1):
    objects.append(block("iconType",f'name = "{key}" position = {{ x = {x} y = {y} }}',
                         f'spriteType = "GFX_cm_{sprite}" scale = {scale} alwaystransparent = yes'))
    visible(key,test)

def label(key,x,y,text,test="",width=772,height=32,font="hoi_18mbs",align="left"):
    key = "cm_text_"+key
    loc(key,text)
    objects.append(block("instantTextBoxType", f'name = "{key}" position = {{ x = {x} y = {y} }}',
                         f'font = "{font}" text = "{key}" format = {align} maxWidth = {width} maxHeight = {height}',
                         'fixedsize = yes alwaystransparent = yes'))
    visible(key,test)

def button(key,x,y,title,test,execute,enabled="",style="button",tip=None):
    key = "cm_btn_"+key
    loc(key,title)
    obj = [f'name = "{key}" position = {{ x = {x} y = {y} }}', f'spriteType = "GFX_cm_{style}"',
           f'buttonText = "{key}" buttonFont = "hoi_16mbs" clicksound = click_default']
    if tip:
        obj.append('pdx_tooltip = "' + loc(key+"_tt",tip)+'"')
    objects.append(block("buttonType",*obj))
    visible(key,test)
    if enabled:
        triggers.append(block(key+"_click_enabled",enabled))
    actions.append(block(key+"_click",cond(join(test, enabled,call("enabled")),execute,call("refresh"))))

def cycle(var,maximum,start=1,step=1):
    if step < 0:
        return join(add(var,-1),cond(check(f"{var} < {start}"),put(var,maximum),add(var,-1)))
    return join(add(var,1),cond("NOT = { "+check(f"{var} < {maximum}")+" }",put(var,start)))

def spend(cost):
    return join(tmp("cm_delta",cost),op("multiply_temp_variable","cm_delta",-1),call("change_funds"))

def funds(cost):
    return "NOT = { "+check(f"cm_funds < {cost}")+" }"

def sheet(n,title,rows,controls,own=True,extra=""):
    test=join(tab(n), OWN if own else "", extra)
    prefix=str(n)+("_setup" if extra else "")
    label(prefix+"_title",241,99,"§Y"+title+"§!",test)
    for i, row in enumerate(rows):
        row_test = test
        if n==7 and i==1:
            row_test=join(test,check("cm_phase > 0"))
        if n==7 and i in (2,3):
            row_test=join(test,check("cm_phase = 2"),call("is_field"))
        if n==10 and i in (1,2,3,4,5):
            row_test=join(test,check("cm_log_job^num > 0"))
        if n==6 and i in (1,2,5,6,7,8):
            row_test=join(test,check("cm_brief > 0"))
        label(prefix+"_"+str(i),243,152+33*i,row,row_test)
    for i,spec in enumerate(controls):
        if not spec:
            continue
        name,script,*opts=spec
        button(prefix+"_"+str(i),243+197*(i%4),466+41*(i//4),name,test,script,
               opts[0] if opts else "", "action" if len(opts)>1 else "button", opts[1] if len(opts)>1 else None)

def head():
    for i,t in seq(TABS):
        allowed = "" if i in (1,7,8,10) else OWN
        script=put("cm_tab",i)
        if i==6:
            script=join(script,call("read_offer"))
        if i==7:
            script=join(script,cond("NOT = { has_variable = cm_recall_target }",call("next_client")))
        for active in (True,False):
            test=tab(i) if active else "NOT = { "+tab(i)+" }"
            button(f"nav{i}_{int(active)}",24,96+48*(i-1),t,test,script,allowed,"current" if active else "tab")
    for i in range(1,4):
        icon("cm_crest"+str(i),26,19,"crest"+str(i),check(f"cm_emblem = {i}"))
    label("heading",97,22,"§YPRIVATE MILITARY AFFAIRS§!   |   "+choices("company","cm_name",NAMES),width=820,font="hoi_18mbs")
    label("status",97,51,"Level [?cm_level|0]   |   $[?cm_funds|1]M   |   Standing [?cm_rep|0]   |   Loyalty [?cm_loyalty|0]   |   Morale [?cm_morale|0]   |   Exposure [?cm_exposure|0]",OWN,900,22,"hoi_16mbs")
    label("independent",97,51,"Charter a state-backed company or open Global Market to hire independent contractors.", "cwic_merc_has_company = no",880)
    objects.append(block("buttonType",'name = "cm_exit" position = { x = 993 y = 23 } spriteType = "GFX_closebutton" shortcut = "ESCAPE" clicksound = click_close'))
    actions.append(block("cm_exit_click",put("cm_open_ui",0),call("dirty")))
    label("index",28,590,"§gOPERATIONS DESK§!",width=170,font="hoi_16mbs")
    charter=choices("charter","cm_charter",CHARTERS)
    director=selector("director",[(check(f"cm_home = {pool}")+" "+check(f"cm_director = {i}"),name)
                                  for pool in sorted(set(HOME.values())) for i,name in seq(director_names(pool))]
                      +[(check(f"cm_director = {i}"),name) for i,name in seq(DIRECTORS)])
    sheet(1,"ARTICLES OF INCORPORATION",[
        "Select an owned headquarters state, corporate charter, and managing director.",
        "Company: §Y[CM_company]§!     Director: "+director,
        "Charter: "+charter,
        "Headquarters State: [?cm_site.GetName]",
        choices("terms","cm_charter",["Ministry oversight reinforces Loyalty, but raises operational exposure.",
                "Lower mission overhead; missed payroll damages Loyalty sharply.",
                "Lower recruitment costs; restricted to aligned or allied clients.",
                "Higher starting squad experience and reduced payroll overhead.",
                "Commercial front structure lowers diplomatic exposure on contracts."]),
        "Operating Capital: $20M   |   Establishment Overhead: $5M",
        "Chartering costs $25M from treasury and 25 Political Power.",
        "With the national economy disabled, each $1M spends 1 Political Power.",
        "To hire contractors without a company, open Global Market."],
        [("Company Name",cycle("cm_name",7),"NOT = { has_country_flag = cm_kahle }"),
         ("Director",cycle("cm_director",7)),("Emblem",cycle("cm_emblem",4)),
         ("Charter Type",cycle("cm_charter",6),"NOT = { has_country_flag = cm_kahle }"),
         ("Next State",call("next_site")),("Sign Charter",call("establish_company"),call("can_found"),"Authorize startup outlays and activate the company charter.")],
         False,"cwic_merc_has_company = no")
    test=join(tab(1),OWN)
    icon("cm_site_plan",241,146,"map",test)
    for i,(name,_) in seq(FACILITIES):
        x,y=253+134*((i-1)%4),149+95*((i-1)//4)
        for level in range(1,6):
            icon(f"cm_b{i}_{level}",x,y,f"b{i}_{level}",join(test,check(f"cm_building^{i} = {level}")))
        label(f"fac{i}",x-7,y+74,name,test,136,20,"hoi_16mbs","center")
    label("head",241,99,"§Y[?cm_base.GetName]§!   |   [CM_charter]   |   [CM_director]",test)
    fac=choices("facility","cm_fac",[x[0] for x in FACILITIES])
    detail=choices("detail","cm_fac",[x[1] for x in FACILITIES])
    label("build",800,154,"§Y"+fac+"§!\\nLevel [?cm_building^cm_fac|0] / 5\\n\\n"+detail+"\\n\\nUpgrade: $[?cm_construction|0]M\\n\\nMonths Left: [?cm_left^0|0] / [?cm_left^1|0]\\n\\nSite: [?cm_site.GetName]",test,223,280,"hoi_16mbs")
    label("next",245,570,"Next Tier:   Standing [?cm_need_rep|0]   Foreign Wins [?cm_wins|0]/[?cm_need_wins|0]   Combat [?cm_skill^1|0]/[?cm_need_skill|0]   $10M",test,780,22,"hoi_16mbs")
    label("hq_alert",245,597,selector("site",[(BASED,"Compound operational. Command level must exceed Company Level for promotion.")],"§RHeadquarters disrupted. Relocate to a controlled state or retake the site.§!"),test,780,22,"hoi_16mbs")
    can_build=join(BASED, funds("cm_construction"),check("cm_building^cm_fac < 5"),
        "NOT = { check_variable = { cm_queue^0 = cm_fac } } NOT = { check_variable = { cm_queue^1 = cm_fac } }",
        "OR = { check_variable = { cm_queue^0 = 0 } AND = { check_variable = { cm_building^1 > 2 } check_variable = { cm_queue^1 = 0 } } }",
        "OR = { check_variable = { cm_fac < 9 } check_variable = { cm_fac > 9 } has_tech = early_helicopter }",
        "OR = { check_variable = { cm_fac < 12 } check_variable = { cm_level = 5 } }")
    for i,(name,script,enabled) in enumerate([
        ("Next Facility",cycle("cm_fac",13),""),("Upgrade",call("construct"),can_build),
        ("Next State",call("next_site"),""),("Relocate - $5M",call("move"),join(call("site_ok"),funds(5),"NOT = { check_variable = { cm_site = cm_base } }")),
        ("Reorganize",join(cycle("cm_charter",6),spend(8),add("cm_loyalty",-10),"set_country_flag = { flag = cm_reform days = 365 }"),
         join(BASED,funds(8),"NOT = { has_country_flag = cm_reform } NOT = { has_country_flag = cm_kahle }")),
        ("New Director",join(cycle("cm_director",7),spend(3),add("cm_loyalty",4)),join(BASED,funds(3)))]):
        button("build"+str(i),243+197*(i%4),466+41*(i//4),name,test,script,enabled,"action" if i==1 else "button",
               "Spend $8M and 10 Loyalty to change corporate charter (once per year)." if i==4 else None)
