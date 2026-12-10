# Democratic Republic of Burma draft (tree BCP_DRB, shared focuses in BCP_50s, BCP_60s and MYR_50s once BCP_drb_open is set).
# Adds an economy branch and an armed-forces branch to the 12 existing focuses. Off-history throughout.
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj,kind,lk
N=[]
def n(id,name,x,y,cost=50,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))

# ---------- THE REPUBLIC (existing, positions as in BCP_DRB.txt) ----------
n('V0','Found the Democratic Republic',4,0,35,tag='unlock',alt=1,fx=['BCP.11; opens the tree'],was=['BCP_60s_Found_the_Democratic_Republic_of_Burma'])
n('V1a','Join the Beijing Pact',0,1,35,['V0'],ex=['V1b'],tag='choice',alt=1,fx=['BCP.12: PRC sphere'],was=['BCP_60s_Join_the_Beijing_Pact'])
n('V1b','Self-Reliance',2,1,35,['V0'],ex=['V1a'],tag='choice',alt=1,fx=['Neutral abroad, communist at home'],was=['BCP_60s_Self_Reliance'])
n('V1c','Secure Our Hold on Power',7,1,35,['V0'],tag='lever',alt=1,fx=['Martial law; stability'],was=['BCP_60s_Secure_our_Hold_on_Power'])
n('V2','Absorb the Red Flags',1,2,35,['V1a|V1b'],tag='lever',alt=1,fx=['CPB annexed'],was=['BCP_60s_Incorporate_the_Red_Flag_Faction'])
n('V3','Execute Ne Win',5,2,35,['V1c'],ex=['V3b'],tag='choice',alt=1,fx=['Army purged'],was=['BCP_60s_Execute_Ne_Win'])
n('V3b','Exile Ne Win',7,2,35,['V1c'],ex=['V3'],tag='choice',alt=1,fx=['The officers kept, watched'],was=['BCP_60s_Exile_Ne_Win'])
n('V4','Minority Protection',9,2,35,['V1c'],tag='lever',alt=1,fx=['Karen and Mon regions'],was=['BCP_60s_Ensure_Minority_Protection'])
n('V5','The Burmese Leap',1,3,50,['V2'],tag='lever',alt=1,fx=['Great Leap idea'],was=['BCP_60s_Launch_the_Burmese_Great_Leap_Forward'])
n('V6','Family Farms Combined',7,3,50,['V3|V3b','V4'],tag='lever',alt=1,fx=['Collective farms'],was=['BCP_60s_Combine_Family_Farms'])
n('V7','Industrial Rehabilitation',3,4,50,['V5','V6'],tag='lever',alt=1,fx=['Needs both: civilian factories'],was=['BCP_60s_Commence_Industrial_Rehabilitation'])
n('V8','A Sino-Burmese Pact',5,4,35,['V5','V6'],tag='lever',alt=1,fx=['Defensive pact with PRC'],was=['BCP_60s_Propose_a_Sino_Burmese_Mutual_Defense_Pact'])

# ---------- REBUILDING THE ECONOMY ----------
n('E1','The Stabilisation Programme',13,1,50,['V0'],tag='lever',alt=1,fx=['Stability +5%, political power +50'],was=['BCP_60s_Begin_the_Industrial_Stabilization_Program'])
n('E2','The Industrial Base',11,2,50,['E1'],ex=['E3'],tag='choice',alt=1,fx=['Two arms factories with slots'],was=['BCP_60s_Construct_the_Burmese_Industrial_Base'])
n('E3','The Thaton Textile Mill',13,2,50,['E1'],ex=['E2'],tag='choice',alt=1,fx=['Two civilian factories with slots'],was=['BCP_60s_Found_the_Thaton_Textile_Mill'])
n('E4','Electrify Burma',15,2,50,['E1'],tag='lever',alt=1,fx=['Energy research bonus'],was=['BCP_60s_Bring_Electricity_to_the_Burmese_People'])
n('E5','The Mandalay Road',11,3,50,['E2|E3'],tag='lever',alt=1,fx=['Infrastructure in two states'],was=['BCP_60s_Modernize_the_Mandalay_Road'])
n('E6','Southern Ports',13,3,50,['E2|E3'],tag='lever',alt=1,fx=['A dockyard in a coastal state'],was=['BCP_60s_Construct_Trade_Ports_Along_the_Southern_Coast'])
n('E7','Food for the Towns',15,3,50,['E4'],tag='lever',alt=1,fx=['An agri-industrial complex'],was=['BCP_60s_Attempt_Food_Security_in_Urban_Areas'])
n('E8','The Chindwin Industrial Centres',13,4,50,['E5','E7'],tag='lever',alt=1,fx=['Needs the road and the food plan: arms and civilian factory'],was=['BCP_60s_Construct_Industrial_Centers_Along_the_Chindwin_River'])

# ---------- THE PEOPLE'S ARMED FORCES ----------
n('M1','A Regular Army',19,1,50,['V0'],tag='lever',alt=1,fx=['Army experience +25, political power +25'],was=['New'])
n('M2','Support Weapons',17,2,50,['M1'],tag='lever',alt=1,fx=['Support research bonus'],was=['BCP_60s_Modernize_Support_Weapon_Systems'])
n('M3','Heavy Artillery',19,2,50,['M1'],tag='lever',alt=1,fx=['Artillery research bonus'],was=['BCP_60s_Launch_Heavy_Artillery_Development'])
n('M4','Clear Out the KMT',21,2,50,['M1'],tag='lever',alt=1,fx=['Army experience; CHI opinion down, PRC up'],was=['BCP_60s_Destroy_KMT_Remnants'])
n('M5','The People\'s Air Force',17,3,50,['M2|M3'],tag='lever',alt=1,fx=['Air experience +25'],was=['BCP_60s_Burmese_Peoples_Liberation_Air_Force'])
n('M6','The People\'s Navy',21,3,50,['M4'],tag='lever',alt=1,fx=['Navy experience; destroyer research bonus'],was=['BCP_60s_Burmese_Peoples_Liberation_Navy'])
n('M7','Chinese MiGs',16,4,50,['M5'],ex=['M8'],tag='choice',alt=1,fx=['75 aircraft from PRC'],was=['BCP_60s_Purchase_Chinese_MiG_21s'])
n('M8','Soviet MiGs',18,4,50,['M5'],ex=['M7'],tag='choice',alt=1,fx=['75 aircraft from SOV'],was=['New'])
n('M9','The People\'s Armed Forces',20,4,50,['M3','M6'],tag='lever',alt=1,fx=['Needs artillery and the navy: experience in all three arms, stability +3%'],was=['New'])

START, END = '1960.1.1', '1975.1.1'
ORDER = []
META = dict(
    out='bcpdrb_tree_draft.html', title='Democratic Republic of Burma Draft',
    hero_h='The Democratic Republic of Burma: economy and armed forces',
    hero_p='BCP_DRB holds the shared focuses shown in BCP_50s, BCP_60s and MYR_50s once the Democratic Republic is founded. It had twelve focuses on politics and foreign policy and no military. This draft adds Rebuilding the Economy (8 focuses) and The People\'s Armed Forces (9 focuses), reusing ids deleted in the BCP_60s rebuild.',
    window='Democratic Republic of Burma · National Focus', sub='Economy and armed forces · draft 1',
    nav=[['The Republic', 0], ['Economy', 11], ['Armed Forces', 17]],
    histx=0, first='V0', end_label='Tree end',
    timeline_h='Timeline check: every focus is off-history, so there is no historical path',
    links_p='The armed forces branch sends opinion to CHI and PRC and buys aircraft from PRC or SOV.',
    moved_h='Left for other content', moved_p='Nothing moves out.',
    note='Review draft. Existing focuses keep their positions. Every focus is off-history.',
    zones=[['The Republic', 0, 9.5], ['Rebuilding the Economy', 11, 15], ['The People\'s Armed Forces', 17, 21]],
    branches=[['The Republic', 0, 9.5], ['Rebuilding the Economy', 11, 15], ['The People\'s Armed Forces', 17, 21]],
    cols=23, foreign=[], inlay=[5.2, 7], rows=6)
