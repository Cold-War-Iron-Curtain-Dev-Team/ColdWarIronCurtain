"""Render the policy window against a test fixture with CWIC's offline GUI inspector."""
import argparse
import re
from pathlib import Path
import build
from test_policy import Session
import guirender as gui

class Fixture(gui.Eval):
    # The generic renderer does not know the campaign's state ownership or partner IDs.
    def one(self, k, op, v, ctx):
        if k=='controls_state':
            return True
        if k.isdigit():
            # A state's own figures: the fixture marks Florida and Illinois as reporting high strain.
            return k in ('1638','1637')
        if k=='var:wod_partner':
            return v==[('tag','=','MEX')]
        return super().one(k,op,v,ctx)
    def text(self,key,ctx,literal=False):
        raw=key if literal else self.data.loc.get(key)
        if raw and '.GetName]' in raw:
            raw=raw.replace('[?wod_location.GetName]','Miami').replace('[?wod_partner.GetName]','Mexico')
            return super().text(raw,ctx,True)
        return super().text(key,ctx,literal)

def render(target):
    target.mkdir(parents=True,exist_ok=True)
    data=gui.Data()
    # Every page as the United States, then as a country without a congress.
    for tag,i,title in [(tag,i,title) for tag in ('USA','MEX') for i,title in enumerate(build.tabs)]:
        x=Session()
        x.v.update(wod_penalty=1,wod_era=3,wod_open=1,wod_city_view=1,wod_metro=15,wod_expertise=7,wod_chief=0,
                   wod_control=1,wod_trust=5,wod_ceiling=6,wod_place_report=29,wod_beds=3,
                   wod_place_crime=25,wod_place_trust=53,wod_place_custody=2,wod_partner_trust=4,
                   wod_place_seen=1,wod_place_sample=25,wod_months=38,wod_path=1)
        x.v.update({'wod_seen^0':1,'wod_estimate^0':31,'wod_prior^0':26,'wod_age^0':1,
                    'wod_listed^15':1,'wod_reported^15':30,'wod_tenure^0':38})
        x.date=(1986,10,1)
        x.flags.update({'wod_dea','wod_dawn','wod_act'})
        if i==2:
            x.v.update(wod_cap=10,wod_authority=1)
            x.run('wod_propose_schedules')
            x.run('wod_commit_schedules')
            x.choose(212)
            x.click('committee')
        else:
            x.flags.remove('wod_act')
            x.grant()
            x.run('wod_update_services')
            x.run('wod_florida_month')
        x.v['wod_location']=1638
        x.v.update(wod_has_returns=1,wod_place_report=29,wod_beds=3,wod_last_year=34,
                   wod_place_crime=25,wod_place_trust=53,wod_place_custody=2,
                   wod_place_seen=1,wod_place_sample=25)
        x.v['wod_metro_seen^15']=1
        x.v['wod_residents^15']=958
        x.v['wod_residual^'+str(list(build.US).index('FL'))]=3800
        x.v.update(wod_national_pop=208000,wod_urban_pop=77000)
        if i==6:
            x.choose(209,0)
            x.choose(211,0)
            x.choose(212,0)
        x.v['wod_tab']=i
        arrays={}
        for key,value in x.v.items():
            if re.search(r'\^\d+$',key):
                name,idx=key.split('^')
                arrays.setdefault(name,[0]*len(build.METROS))[int(idx)]=value
        s=gui.State(tag=tag,date=x.date,flags=x.flags,vars=x.v,arrays=arrays)
        r=gui.Renderer(data,s,'CWIC_drug_policy.gui','CWIC_drug_policy.txt')
        r.ev=Fixture(data,s)
        path=target/(('' if tag=='USA' else 'Mexico-')+title.replace(' ','-')+'.png')
        r.render('wod_policy_window',str(path))
        assert not r.report,r.report
        print(path)
    missing=[m for m in data.missing if 'sort_button' in m or 'wod_' in m]
    assert not missing,missing

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    render(parser.parse_args().directory)
