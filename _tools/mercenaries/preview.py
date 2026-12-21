"""Render sample pages from the mod scripts via the existing CWIC offline GUI previewer."""
import os
from pathlib import Path
import sys
import re
from simulate import Game
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"gui_preview"))
import guirender as gui

class Fixture(gui.Eval):
    def var(self,name,ctx):
        if str(name).endswith("^num"):
            return len(ctx.arrays.get(str(name).split("^")[0],[]))
        return super().var(name,ctx)
    def one(self,k,op,v,ctx):
        if k=="cwic_merc_based":
            return (v=="yes")==("cm_company" in ctx.flags)
        return super().one(k,op,v,ctx)
    def text(self,key,ctx,literal=False):
        if not literal and key in self.data.loc:
            key=self.data.loc[key]
            literal=True
        if key:
            key=re.sub(r"\[\?cm_(?:base|site|target|area)\.GetName\]","Accra",key)
            key=re.sub(r"\[\?[^\]]+\.GetName\]","Malaya",key)
            key=key.replace("[FRA.GetName]","France")
        return super().text(key,ctx,literal)

if __name__=="__main__":
    dest=Path(sys.argv[1])
    dest.mkdir(exist_ok=True,parents=True)
    data=gui.Data()
    g=Game()
    g.run(1,"establish_company")
    g.run(2,"offer_contract")
    g.run(1,"read_offer")
    d=g.db[1]
    d["cm_building"]=[0,4,3,3,4,2,3,5,1,2,1,4,2]
    d.update(cm_type=8,cm_delta=1,cm_kit=8,cm_program=7,cm_result=1,cm_project=7)
    g.run(1,"add_equipment")
    d.update(cm_open_ui=1,cm_level=4,cm_name=2,cm_rep=74,cm_funds=46.2,cm_slots=4)
    g.run(1,"recalculate")
    d.update(cm_wins=14,cm_funds=46.2,cm_level=4,cm_rep=74)
    for idx in range(11):
        if idx==7:
            g.run(1,"start_contract")
            g.run(1,"next_client")
        if idx==10:
            g.run(2,"resolve")
        state=gui.State(flags=["cm_company"] if idx else [],
            vars={k:v for k,v in d.items() if not isinstance(v,list)},
            arrays={k:v for k,v in d.items() if isinstance(v,list)})
        state.arrays["global.cm_board"]=g.db[0]["cm_board"]
        state.vars["cm_tab"]=idx or 1
        renderer=gui.Renderer(data,state,"CWIC_Mercenaries.gui","CWIC_Mercenaries.txt")
        renderer.ev=Fixture(data,state)
        renderer.render("cm_window",os.path.join(dest,f"page{idx}.png"),margin=0)
    print("11 offline fixture pages in",dest)
    print("Missing:",sorted(data.missing)[:20])
