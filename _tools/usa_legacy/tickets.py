"""Candidate registry. Keys keep the mod's historic spelling for global flags."""
import json
from collections import defaultdict
from core import *

stock=json.loads((HERE/'stock.json').read_text())
profiles={row[0]:row[1:] for row in (line.split('|') for line in (HERE/'profiles.tsv').read_text(encoding='utf-8').splitlines() if not line.startswith('#'))}
# The two fields are ordered with the historical nominee first.
fields={
 1980:('carter brown mondale ted_kennedy muskie shriver wilson wallace','reagen ford bushsr connally baker dole anderson_gop agnew rockefeller landgrebe','anderson_ind'),
 1984:('mondale brown clinton mcdonald mcgovern hart jackson glenn askew udall stevenson ted_kennedy muskie shriver wilson','reagen bushsr dole baker anderson_gop connally brooke haig rumsfeld landgrebe','anderson_ind'),
 1988:('dukakis jackson bradley mcdonald clinton mcgovern brown gore biden trump_dem cuomo gephardt hart glenn kerry inouye simon carey askew udall stevenson mondale','bushsr dole robertson trump connally reagen laxalt kemp gingrich baker haig rumsfeld chafee dupont brooke landgrebe','iacocca cronkite lucey'),
 1992:('clinton gore bradley dukakis jackson biden trump_dem brown cuomo gephardt hart glenn kerry inouye simon carey askew','bushsr dole robertson duke trump buchanan kemp gingrich baker haig rumsfeld chafee dupont laxalt','perot iacocca cronkite lucey'),
 1996:('clinton gore kennedy_jr larouche biden trump_dem dukakis jackson brown cuomo gephardt kerry hart','dole buchanan trump kemp gingrich robertson bushsr duke','perot'),
 2000:('gore bradley clinton kennedy_jr larouche biden jackson kerry cuomo dukakis brown gephardt hart','bushjr mccain dole buchanan kemp gingrich robertson bushsr duke','trump perot nader')
}
# The incumbent's record allows a second campaign even for an unusual first winner.
new={
'laxalt':('Paul Laxalt','Paul_Laxalt','conservative_republican'),
'mcdonald':('Larry McDonald','Larry_McDonald','southern_populism'),
'biden':('Joe Biden','Joe_Biden','democratic_america'),
'trump':('Donald Trump','Donald_Trump','republican'),
'trump_dem':('Donald Trump','Donald_Trump','democratic_america'),
'perot':('Ross Perot','Ross_Perot','centrism'),
'hart':('Gary Hart','Gary_Hart','atari_democrat'),
'glenn':('John Glenn','John_Glenn','democratic_america'),
'cuomo':('Mario Cuomo','Mario_Cuomo','progressive_democrat'),
'gephardt':('Dick Gephardt','Dick_Gephardt','democratic_america'),
'kemp':('Jack Kemp','Jack_Kemp','republican'),
'gingrich':('Newt Gingrich','Newt_Gingrich','conservative_republican'),
'askew':('Reubin Askew','Reuben_Askew','new_south_democrat'),
'brooke':('Edward Brooke','Edward_Brooke','rockefeller_republican'),
'haig':('Alexander Haig','Alexander_Haig','neoconservatism'),
'rumsfeld':('Donald Rumsfeld','Donald_Rumsfeld','republican'),
'udall':('Mo Udall','Mo_Udall','progressive_democrat'),
'stevenson':('Adlai Stevenson III','Adlai_Stevenson_III','democratic_america'),
'inouye':('Daniel Inouye','Daniel_Inouye','democratic_america'),
'chafee':('John Chafee','John_Chafee','rockefeller_republican'),
'kerry':('John Kerry','John_Kerry','democratic_america'),
'simon':('Paul Simon','Paul_Simon','progressive_democrat'),
'dupont':('Pete du Pont','Pete_Du_Pont','republican'),
'carey':('Hugh Carey','Hugh_Carey','democratic_america'),
'iacocca':('Lee Iacocca','Lee_Iacocca','centrism'),
'cronkite':('Walter Cronkite','Walter_Cronkite','centrism')}
vp_names={'winona_laduke':'Winona LaDuke','george_h_w_bush':'George H. W. Bush','mo_udall':'Mo Udall','diane_feinstein':'Dianne Feinstein','independent':'James Stockdale','cheney':'Dick Cheney','lieberman':'Joe Lieberman','kemp':'Jack Kemp','choate':'Pat Choate','howard_baker':'Howard Baker','john_lafalce':'John LaFalce','adlai_stevenson_iii':'Adlai Stevenson III'}
def vice(k,y):
    if k=='nader':return 'winona_laduke'
    if k=='bushjr': return 'cheney'
    if k=='mccain': return 'tom_ridge'
    if k=='gore' and y==2000:return 'lieberman'
    if k=='perot' and y>=1996:return 'choate'
    if y==1980 and k=='bushsr':return 'bob_dole'
    if y==1980 and k=='baker':return 'jack_kemp'
    if y==1984 and k=='bushsr':return 'jack_kemp'
    if y==1984 and k=='haig':return 'bob_dole'
    if y==1984 and k=='glenn':return 'jim_hunt'
    if y==1984 and k=='jackson':return 'diane_feinstein'
    if y>=1984 and k=='landgrebe':return 'george_h_w_bush'
    if y==1988 and k=='gore':return 'bill_clinton'
    if y>=1992 and k=='bradley':return 'ann_richards'
    if y>=1992 and k=='kemp':return 'bob_dole'
    if k=='mondale' and y==1980:return 'ted_kennedy'
    return profiles[k][0]
def portrait_file(pic):
    return 'gfx/leaders/'+('placeholders/' if pic.startswith('placeholder_') else 'USA/')+pic
def office(k):
    return {'trump_dem':'trump','anderson_ind':'anderson','anderson_gop':'anderson'}.get(k,k)
def suffix(y):
    return str(y)[-2:]
def key(k,y):
    return k+'_'+suffix(y)
def history(k,y):
    return key(office(k) if k=='trump_dem' else k,y)
def data(k,y):
    if key(k,y) in stock: return stock[key(k,y)]
    if k in ('lucey','bradley','nader'):
        title,ideology={'lucey':('Patrick Lucey','centrism'),'bradley':('Bill Bradley','progressive_democrat'),'nader':('Ralph Nader','centrism')}[k]
        return title,'placeholder_silhouette_1.dds',ideology,None,None,None
    if k=='clinton' and y<1992:
        return 'Bill Clinton',f'Bill_Clinton_{suffix(y+1)}.dds','new_democrat',None,None,None
    if k=='mcgovern' and y==1988:
        return 'George McGovern','George_McGovern_89.dds','progressive_democrat',None,None,None
    if k in new:
        n,pic,i=new[k]
        variants=['_00s','_90s','_80s'] if y>=2000 else (['_90s','_80s'] if y>=1992 else ['_80s'])
        if k=='perot': variants=['_93' if y==1992 else '_97']
        path=next((pic+v+'.dds' for v in variants if (MOD/'gfx/leaders/USA'/(pic+v+'.dds')).exists()),None)
        assert path,(k,y,pic)
        return n,path,i,None,None,None
    return next(r for id,r in reversed(stock.items()) if id[:-3]==k)
pre={'reagen':[68,72,76],'brown':[76],'ford':[76],'carter':[76],'muskie':[72,76],'mcgovern':[72,76],'wallace':[68,72,76],'mondale':[76]}
prior=defaultdict(list)
for k,years in pre.items():prior[k]=[f'{k}_{y}' for y in years]
races={}
party=['Social_Democratic','conservative','centrist']
for y,f in fields.items():
    races[y]=[]
    for group,people in enumerate(f):
        for k in people.split():
            races[y].append((k,group))
    assert len(set(k for k,g in races[y]))==len(races[y])
    for k,g in races[y]:
        if history(k,y) not in prior[office(k)]: prior[office(k)].append(history(k,y))
def before(k,y):
    return [v for v in prior[office(k)] if int(v[-2:])>0 and 1900+int(v[-2:])<y]
def served(k,y):
    old=before(k,y)
    return 'OR = { '+' '.join('has_global_flag = '+x for x in old)+' }' if old else 'always = no'
def nominee(k,y):
    return data(k,y)[4] if key(k,y) in stock and data(k,y)[4] else 'usl_nom_'+key(k,y)
def force(k,y):
    if y not in (1992,1996):return ''
    names={'bushsr':'BUSH','kennedy_jr':'KENNEDY'}
    if key(k,y) not in stock:return ''
    return 'has_game_rule = { rule = USA_%s_ELECTION option = USA_%s_%s }'%(y,y,names.get(k,k.upper()))
def default(y):
    return f'has_game_rule = {{ rule = USA_{y}_ELECTION option = DEFAULT }}' if y in (1992,1996) else ''
def eligible(k,y):
    old=before(k,y)
    conditions=[]
    if len(old)>=2:
        conditions.append('NOT = { count_triggers = { amount = 2 '+' '.join('has_global_flag = '+x for x in old)+' } }')
    if y==1980:
        conditions += {'carter':['has_global_flag = carter_76'],'mondale':['NOT = { has_global_flag = carter_76 }'],'wallace':['has_global_flag = wallace_76'],'ted_kennedy':['NOT = { has_global_flag = Chappaquiddick }'],'rockefeller':['has_country_leader = { name = "Nelson Rockefeller" ruling_only = yes }'],'anderson_ind':['NOT = { has_global_flag = anderson_gop_nominee_1980 }']}.get(k,[])
    if y==1988 and k in ('clinton','mcgovern','brown','connally','reagen'):conditions.append('has_global_flag = '+history(k,1984))
    if y==1996 and k in ('bushsr','duke','hart'):conditions.append('has_global_flag = '+history(k,1992))
    if y==2000 and k in ('cuomo','dukakis','brown','gephardt','hart','robertson','bushsr','duke'):conditions.append('has_global_flag = '+history(k,1996))
    if k=='mcdonald':conditions.append(flag('mcdonald_safe') if y==1984 else 'has_global_flag = mcdonald_84')
    if k=='lucey' and y==1988:conditions.append('has_global_flag = anderson_ind_80')
    if y==1992 and k in ('lucey','laxalt','bradley'):conditions.append('has_global_flag = '+history(k,1988))
    if y==2000 and k=='nader':conditions.append(flag('green_ballot'))
    if k=='ted_kennedy' and y==1984:conditions.append('has_global_flag = ted_kennedy_80')
    if k=='kennedy_jr':conditions.append('OR = { has_global_flag = jfk_60 '+force(k,y)+' }' if y==1996 else flag('kennedy_safe'))
    if k=='anderson_ind' and y==1984:conditions.append('has_global_flag = anderson_ind_80')
    if k=='anderson_gop' and y==1984:conditions.append('has_global_flag = anderson_gop_80')
    if k=='biden' and y==1988:conditions.append(flag('biden_stays'))
    if k=='trump_dem': conditions.append(flag('trump_labor'))
    if k=='trump' and y<2000: conditions.append(unless(flag('trump_labor')))
    if k=='trump' and y==2000:conditions.append(flag('reform_bid'))
    if k=='perot' and y==2000:conditions.extend(['has_global_flag = perot_96',unless(flag('reform_bid'))])
    if k=='perot' and y<2000:conditions.append(unless(flag('perot_out_'+suffix(y))))
    if k in ('iacocca','cronkite') and y==1988: conditions.append(flag('draft_'+k))
    # Late return routes for candidates whose constituencies have dispersed.
    if (k in ('muskie','shriver','wilson','landgrebe') and y>=1984
          or k=='mondale' and y>=1988
          or k in ('brooke','stevenson','udall') and y>=1988
          or y==1992 and k in ('carey','askew','glenn','simon','inouye','baker','haig','rumsfeld','chafee','dupont','cronkite','iacocca')
          or y==1996 and k in ('dukakis','brown','cuomo','gephardt','robertson')
          or y==2000 and k in ('clinton','larouche','dole','buchanan','gingrich')):
        conditions.append(served(k,y))
    return ' '.join(conditions) or 'always = yes'
