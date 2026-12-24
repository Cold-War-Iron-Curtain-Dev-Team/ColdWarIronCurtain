# Democratic Republic of Burma, part 2 draft (tree BCP_DRB2): loaded when BCP_DRB's last focus,
# BCP_60s_Commence_Industrial_Rehabilitation, completes (hook added at build time). Off-history throughout.
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj,kind,lk
N=[]
def n(id,name,x,y,cost=50,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))
# Levers only: political power, stability, policy steps (increase_*_policy), opinion modifiers,
# set_autonomy / sphere effects already used by BCP_DRB, add_ideas of ideas already defined.

# ---------- THE PARTY-STATE ----------
n('P1','The Second Party Congress',3,0,50,tag='unlock',alt=1,fx=['Opens the party-state branch; political power +50'],was=['New'])
n('P2','A Party Constitution',2,1,50,['P1'],tag='lever',alt=1,fx=['Stability +5%'],was=['New'])
n('P4','A Central Planning Commission',4.5,1,50,['P1'],tag='unlock',alt=1,fx=['Opens the Second Plan; political power +50'],was=['New'])
n('P3a','Purge the Red Flag Remnant',1,2,35,['P2'],ex=['P3b'],tag='choice',alt=1,fx=['Stability -3%, policing step'],was=['New'])
n('P3b','Rehabilitate the Red Flag Remnant',3,2,35,['P2'],ex=['P3a'],tag='choice',alt=1,fx=['Stability +3%, political power +25'],was=['New'])
n('P5','Mass Organisations',4.5,2,50,['P4'],tag='lever',alt=1,fx=['Services step; stability +3%'],was=['New'])
n('P6a','Ba Thein Tin Succeeds',2,3,35,['P3a|P3b','P5'],ex=['P6b'],tag='choice',alt=1,fx=['Needs the Red Flag question and the mass organisations: PRC opinion up, political power +50'],was=['New'])
n('P6b','A Collective Leadership',4,3,35,['P3a|P3b','P5'],ex=['P6a'],tag='choice',alt=1,fx=['Stability +5%; political power -25'],was=['New'])

# ---------- THE ECONOMY ----------
n('E1','The Second Plan',9.5,2,50,['P4'],tag='unlock',alt=1,fx=['Needs the Planning Commission: development spending step'],was=['New'])
n('E2','Teak and Rice for Export',8.5,3,50,['E1'],tag='lever',alt=1,fx=['Trade opinion with PRC and IND up; political power +25'],was=['New'])
n('E3','The Irrawaddy Dams',10.5,3,50,['E1'],tag='lever',alt=1,fx=['Infrastructure step'],was=['New'])
n('E4a','The Communes',8,4,50,['E2'],ex=['E4b'],tag='choice',alt=1,fx=['Agriculture step; stability -5%; PRC opinion up'],was=['New'])
n('E4b','The Cooperatives',9,4,50,['E2'],ex=['E4a'],tag='choice',alt=1,fx=['Agriculture step; stability +3%'],was=['New'])
n('E5','Tenasserim Tin',10.5,4,50,['E2','E3'],tag='lever',alt=1,fx=['Needs exports and the dams: industry step'],was=['New'])

# ---------- THE NATIONALITIES ----------
n('Q1','The Shan and Kachin Question',16,0,50,tag='unlock',alt=1,fx=['Opens the nationalities branch'],was=['New'])
n('Q3','Karen Integration',14,0,50,tag='lever',alt=1,fx=['Stability +3%; army experience +10'],was=['New'])
n('Q2a','Autonomous Regions',14,1,50,['Q1','Q3'],ex=['Q2b'],tag='choice',alt=1,fx=['Needs the hills and the Karen settled: minority policy step; stability +3%'],was=['New'])
n('Q2b','A Unitary State',15,1,50,['Q1','Q3'],ex=['Q2a'],tag='choice',alt=1,fx=['Needs the hills and the Karen settled: policing step; stability -3%; political power +50'],was=['New'])
n('Q4','The Arakan Frontier',16.5,1,50,['Q1'],tag='lever',alt=1,fx=['PAK opinion; policing step'],was=['New'])

# ---------- ABROAD ----------
n('F1','The Sino-Soviet Choice',22,0,35,tag='unlock',alt=1,fx=['Reads beijing_pact: the Beijing option needs it; opens the three lines'],was=['New'])
n('F2a','Lean on Beijing',20.5,1,35,['F1'],ex=['F2b','F2c'],tag='choice',alt=1,fx=['Needs beijing_pact: PRC autonomy (set_autonomy as in BCP_DRB), PRC opinion up'],was=['New'])
n('F2b','Lean on Moscow',22,1,35,['F1'],ex=['F2a','F2c'],tag='choice',alt=1,fx=['SOV sphere (add_to_sphere as in BCP_DRB); PRC opinion down'],was=['New'])
n('F2c','A Neutral Line',23.5,1,35,['F1'],ex=['F2a','F2b'],tag='choice',alt=1,fx=['Stability +5%; PRC and SOV opinion small up'],was=['New'])
n('F3','The Indochina War',20.5,2,50,['F2a|F2b'],tag='initiative',alt=1,fx=['Aid to VIN and LAO: opinion up, equipment sent'],was=['New'],lk=[['Sends','VIN, LAO opinion']])
n('F4','Thailand\'s Insurgency',22,2,50,['F2a|F2c'],tag='initiative',alt=1,fx=['Aid to TTM: TTM opinion up, SIA opinion down'],was=['New'],lk=[['Sends','TTM opinion']])
n('F5','India and Bangladesh',23.5,2,35,['F2b|F2c'],f='1971.12.16',tag='initiative',alt=1,fx=['After Bangladesh\'s independence (outside event): IND and BAN opinion up'],was=['New'])
n('F6','A Seat at the United Nations',22,3,50,['F3|F4','F5'],f='1971.10.25',tag='lever',alt=1,fx=['Needs a regional record and India\'s backing; after Resolution 2758 (outside event): political power +50; opinion with the non-aligned'],was=['New'])

START, END = '1962.1.1', '1980.1.1'
ORDER = []
META = dict(
    out='bcpdrb2_tree_draft.html', title='Democratic Republic of Burma, Part 2 Draft',
    hero_h='The Democratic Republic of Burma after the first plan',
    hero_p='BCP_DRB2 follows BCP_DRB, the twelve-focus tree for a victorious Burma Communist Party or a National United Front government that founds the Democratic Republic. BCP_DRB2 loads when BCP_DRB\'s last focus, Commence Industrial Rehabilitation (BCP_60s_Commence_Industrial_Rehabilitation), completes. The party-state branch covers the second party congress, the Red Flag remnant and the choice of successor or collective leadership. The economic branch covers the second plan, teak and rice exports, the Irrawaddy dams, communes or cooperatives, and Tenasserim tin. The nationalities branch addresses Shan, Kachin and Karen affairs and the Arakan frontier, with a choice between regional autonomy and a unitary state. Foreign policy starts with a choice between Beijing, Moscow and neutrality. The Beijing option requires the Beijing Pact flag. Later focuses cover Indochina, Thailand, relations with India and Bangladesh, and a seat at the United Nations.',
    window='Democratic Republic of Burma · National Focus', sub='After the first plan · draft 1',
    nav=[['Party-State', 0], ['Economy', 8], ['Nationalities', 14], ['Abroad', 20]],
    histx=0, first='P1', end_label='Tree end',
    timeline_h='Timeline check: every focus is off-history, so there is no historical path',
    links_p='The Abroad branch reads the Beijing Pact flag set by PRC_SOV_60s and sends opinion to Vietnam, Laos, the Thai communists, India and Bangladesh.',
    moved_h='Left for other content', moved_p='Nothing moves out; this tree is new.',
    note='Review draft, 9 Dec 2026. No game files are included. The load hook is added at build time. Every focus is off-history. The only date floors are for two outside events that the mod does not fire: Bangladesh\'s independence on 16 December 1971 and the adoption of UN Resolution 2758 on 25 October 1971.',
    zones=[['The party-state', 0, 5.5], ['The economy', 7.5, 11.5], ['The nationalities', 13.5, 17], ['Abroad', 19.5, 24.5]],
    branches=[['The Party-State', 0, 5.5], ['The Economy', 7.5, 11.5], ['The Nationalities', 13.5, 17], ['Abroad', 19.5, 24.5]],
    cols=26, foreign=[[19.5, 24.5]], inlay=[5.2, 7], rows=6)
