# VIN draft (VIN, tree VIN_1950s, file VIN_50s.txt): the political half of the Viet Minh tree, 1949 to the
# Third Party Congress (Sep 1960). Source: ~/Downloads/VIN_Political_Rework_1949.drawio (87 nodes), with its
# structural defects fixed here (see DF in tables.js). The economy, army and campaign branches and Geneva stay
# as they are. The Stalinist (VIN_STL_) political focuses are kept as they are; the 12 military VIN_STL_ focuses
# stay in the military branch and are not drawn.
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj,kind,lk
N=[]
def n(id,name,x,y,cost=25,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=(),av=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),av=list(av),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))
K='kept'
R='Same effects as today'

# ---------- 1949: RESISTANCE AND THE LETTERS ----------
n('R0','National Resistance against France',8,0,cost=17.5,tag='unlock',fx=[R,'Indochina struggle hook (indochina_struggle_vin_focus_standard), SWF_VIN.0'],was=['VIN_Toan_Quoc_Khang_Chien'])
n('DIEM','React to Ngo Dinh Diem\'s Manifesto',8,1,cost=17.5,pre=['R0'],f='1949.06.16',tag='lever',fx=[R],was=['VIN_Ngo_Dinh_Diem_Manifesto (moved from the end of the solidarity chain to the second row)'])
n('DANH','Tran Ngoc Danh\'s Letters',8,2,cost=17.5,pre=['DIEM'],f='1949.09.01',tag='unlock',fx=['Event VIN_Danh.1 (Sep to Oct 1949): Danh\'s letters to Moscow surface','Opens the six 1949-50 questions below'],was=['New (today VIN_Danh.1 fires without a focus)'],lk=[['Reads','SOV_Permit_Danh_Coup']])
n('REL','Utilizing Patriotic Cao Dai and Christian Organizations',1,3,cost=17.5,pre=['DANH'],tag='lever',fx=[R,'Event: A Brief on Patriotic Religious Organizations (new)'],was=['VIN_Integrate_Patriotic_Religious_Organizations'])
n('VQ','Fate of the Left Viet Quoc',4,3,cost=17.5,pre=['DANH'],tag='unlock',fx=['Event: Fate of the Left Viet Quoc Party (new)'],was=['New'])
n('COUPa','Support the Anti-Ho Stalinist Coup',7,3,cost=25,pre=['DANH'],ex=['COUPb'],tag='choice',alt=1,fx=['Sets VIN_Backs_Danh: the player starts the coup against Ho','Opens the kept Stalinist branch (VIN_STL_Prepare_Coup onward)'],was=['VIN_Danh.1 option "back Danh"'],lk=[['Reads','SOV_Permit_Danh_Coup (SOV)']])
n('COUPb','Sideline the Tran Ngoc Danh-Le Hy Clique',9,3,cost=25,pre=['DANH'],ex=['COUPa'],tag='choice',fx=['Sets VIN_Backs_Ho: the power-struggle minigame (VIN_Danh_Power_Struggle_Menu) on Ho\'s side'],was=['VIN_Danh.1 option "back Ho"'])
n('CHAU','Tran Du Chau Corruption Allegations',12,3,cost=17.5,pre=['DANH'],tag='unlock',fx=['Event: The Tran Du Chau Corruption Affair (new)'],was=['New'])
n('MEO','Closer Ties with the Vua Meo',15,3,cost=17.5,pre=['DANH'],tag='lever',fx=[R],was=['VIN_Closer_Ties_Chua_Meo'])
n('BUD','Retain the Supremacy of Buddhism',0.5,4,cost=25,pre=['REL'],ex=['HOC'],tag='choice',alt=1,fx=['Dang Ta: core attack up, research speed down','Religious law: state religion','Event: The Crystal Buddha Ho Chi Minh Cults (new)'],was=['New'])
n('HOC','Cultivate the Uncle Ho Cult of Personality',1.5,4,cost=25,pre=['REL'],ex=['BUD'],tag='choice',fx=['Dang Ta: core defence and research speed up','Religious law: religious freedom','Event: The Cult of Uncle Ho (new)'],was=['New'])
n('VQa','Ally with the Left Viet Quoc',3.5,4,cost=25,pre=['VQ'],ex=['VQb'],tag='choice',alt=1,fx=['Social liberal party renamed Tan Viet Quoc and Dang Xa Hoi Viet Nam, Nhuong Tong its leader','Chu Ba Phuong joins as a general','Event: Allying with the Tan Viet Quoc (new)'],was=['New'])
n('VQb','Assassinate Nhuong Tong',4.5,4,cost=25,pre=['VQ'],ex=['VQa'],tag='choice',fx=['Event: The Death of Nhuong Tong (8 Sep 1949)','CHI opinion -10; VNQDD outlawed'],was=['New'])
n('ROOT','Take the People as Our Foundation',8,4,cost=17.5,pre=['COUPa|COUPb'],tag='lever',fx=[R,'Starts the Tang Tuyet Minh event chain: her letter arrives in May 1950 (was the focus Fate of Tang Tuyet Minh)'],was=['VIN_Lay_Dan_Lam_Goc','Fate of Tang Tuyet Minh (drawio focus, folded into an event chain)'])
n('CHa','Improve the Army Logistics System',11.5,4,cost=25,pre=['CHAU'],ex=['CHb'],tag='choice',alt=1,fx=['Dang Ta: core defence down, supply and logistics up'],was=['New'])
n('CHb','Execute Chau and Enforce Anti-Corruption',12.5,4,cost=25,pre=['CHAU'],ex=['CHa'],f='1950.09.05',tag='choice',fx=['Event: The Execution of Chau; Tran Du Chau removed as a general','Dang Ta: core defence up, supply and logistics down'],was=['New'])
n('VAS','Contact Vong A Sang',14.5,4,cost=17.5,pre=['MEO'],ex=['NX'],tag='choice',fx=[R],was=['VIN_Contact_Vong_A_Sang'])
n('NX','Hijack the Nuoc Xu Movement',15.5,4,cost=25,pre=['MEO'],ex=['VAS'],tag='choice',alt=1,fx=['Event: The Remains of the Nuoc Xu Movement (new)','Decision to core FUL\'s claimed states (FUL should start with claims only)'],was=['New'])
n('YOUTH','Empower the Ho Chi Minh Youth Movement',5,5,cost=25,pre=['VQa|VQb','ROOT','HOC|BUD'],tag='lever',fx=['National spirit Ho Chi Minh Youth (as in the Eastern Bloc trees)','Event: The Ho Chi Minh Youth Movement (new)'],was=['New'])
n('TU','The First Trade Union Conference',8,5,cost=17.5,pre=['ROOT'],f='1950.01.01',tag='unlock',fx=['Event: The First Trade Union Conference'],was=['New'])
n('INTEL','Rally the Patriotic Intelligentsia and Allied Parties',11,5,cost=17.5,pre=['CHa|CHb','ROOT','VAS|NX'],tag='lever',fx=[R,'Absorbs The National Solidarity Bloc'],was=['VIN_Rally_The_Gio_Tri_Thuc','VIN_The_National_Solidarity_Bloc'])
n('TUa','Confirm the Trade Union\'s Neutrality',7.5,6,cost=25,pre=['TU'],ex=['TUb'],tag='choice',alt=1,fx=['Dang Ta: repair and construction speed up','Vietnamese Trade Union as a corporation (as VIE\'s Cuong De route)'],was=['New'])
n('TUb','Appoint Comrade Hoang Quoc Viet President',8.5,6,cost=25,pre=['TU'],ex=['TUa'],tag='choice',fx=['Dang Ta: consumer goods factories down, production cost down','Communist support +5%'],was=['VIN_Incorporate_the_Tong_Lien_Doan_Lao_Dong (overlap; economy focus keeps its building rewards)'])
# ---------- 1951 to 1953: CONGRESS AND STALIN, MIRRORED (as in the drawio) ----------
n('CONG2','The Second Party Congress',5.5,7,cost=28,pre=['TUa|TUb'],av=['YOUTH','INTEL'],f='1951.02.11',tag='unlock',fx=[R,'Hidden on the Stalinist path (VIN_Danh_Coup_Succeeded)'],was=['VIN_Dai_Hoi_II'])
n('UNION','The Fate of the Indochinese Union',3,8,cost=17.5,pre=['CONG2'],tag='unlock',fx=['The Second Congress splits or keeps the Indochinese Communist Party (Feb 1951)'],was=['New'])
n('ONEU','One Union, One Banner, One Revolution',2.5,9,cost=25,pre=['UNION'],ex=['THREE'],tag='choice',alt=1,fx=['Keeps the Indochinese Communist Party: claims on Laos and Cambodia, LOS and CAM opinion down'],was=['New'],lk=[['Feeds','VIN_FORPOL New Order in Indochina']])
n('THREE','Three Nations, Three Peoples, One Revolution',3.5,9,cost=25,pre=['UNION'],ex=['ONEU'],tag='choice',fx=['Separate Lao, Khmer and Vietnamese parties: Pathet Lao and Khmer Issarak support'],was=['New'],lk=[['Feeds','VIN_FORPOL New Order in Indochina']])
n('MULTI','Accept Multi-Partyism',5,8,cost=25,pre=['CONG2'],ex=['LIENV'],av=['TRU'],tag='choice',alt=1,fx=['Elections allowed; government to an elected socialist type; ruling ideology social democrat'],was=['New'])
n('LIENV','Found the Lien Viet Front',6,8,cost=28,pre=['CONG2'],ex=['MULTI'],f='1951.03.01',tag='choice',fx=[R],was=['VIN_Merge_Viet_Minh_Lien_Viet'])
n('STAL','The Fate of Stalin',10.5,7,cost=17.5,pre=['TUa|TUb'],tag='unlock',fx=['Bypassed when Stalin dies or lives on (world state)','On the Stalinist path VIN_STL_Enforce_Orthodoxy also satisfies the prerequisite (not drawn)'],was=['New header'],lk=[['Reads','SOV leader state']])
n('LIVES','Stalin Lives',10,8,cost=17.5,pre=['STAL'],ex=['DEATH'],tag='choice',alt=1,fx=[R],was=['VIN_Reign_of_Stalin'])
n('DEATH','The Death of Stalin',11,8,cost=17.5,pre=['STAL'],ex=['LIVES'],f='1953.03.05',tag='choice',fx=[R],was=['VIN_The_Death_of_Stalin'])
n('MAINT','Maintain the Lien Viet Front',7.5,9,cost=25,pre=['MULTI|LIENV','LIVES|DEATH'],ex=['REF'],tag='choice',alt=1,fx=['Needs the Congress fork and the Stalin fork','Leftist parties keep their names'],was=['New'])
n('REF','"Re-found" the Party',8.5,9,cost=25,pre=['MULTI|LIENV','LIVES|DEATH'],ex=['MAINT'],tag='choice',fx=['Needs the Congress fork and the Stalin fork','Leftist parties except the social democrats renamed to the name picked in the Second Congress chain'],was=['New'])
n('VCR','Retain the Viet Cach Party',7.5,10,cost=25,pre=['MAINT'],tag='lever',alt=1,fx=['Nationalist party renamed Dang Viet Nam Cach Mang Dong Minh; Truong Trung Phung as a general','Dang Ta: stability down, recruitable population up'],was=['New'])
n('VCD','Disband the Viet Cach Remnants',8.5,10,cost=25,pre=['REF'],tag='lever',fx=['Nationalist party banned','Dang Ta: stability up, recruitable population down'],was=['New'])
# ---------- 1953 to 1957: LAND REFORM AND NHAN VAN, side by side ----------
n('LAND','Land Reform Decree No. 197-HL',2.5,11,cost=28,pre=['VCR|VCD'],f='1953.12.04',tag='unlock',fx=[R],was=['VIN_Land_Reform_Du_Luat_197_HL'])
n('FLEX','Follow a Flexible Path',1,12,cost=17.5,pre=['LAND'],ex=['MAO'],tag='choice',alt=1,fx=[R],was=['VIN_Follow_a_Flexible_Path'])
n('MAO','Follow Mao\'s Advice',4,12,cost=17.5,pre=['LAND'],ex=['FLEX'],tag='choice',fx=[R,'Stalin\'s advice instead if Mao lost the civil war'],was=['VIN_Follow_Maos_Advice'])
n('PCC','Permit Class Collaboration',0.5,13,cost=17.5,pre=['FLEX'],tag='lever',alt=1,fx=[R],was=['VIN_Permit_Class_Collaborations'])
n('SLOW','Slow the Collectivization Drive',1.5,13,cost=17.5,pre=['FLEX'],tag='lever',alt=1,fx=[R],was=['VIN_Decrease_Collectivization_Process'])
n('R09','Resolution No. 09-NQ/TW',3.5,13,cost=17.5,pre=['MAO'],tag='lever',fx=[R],was=['VIN_Nghi_Quyet_So_09_NQ_TW'])
n('ACC','Accelerate Collectivization',4.5,13,cost=17.5,pre=['MAO'],tag='lever',fx=[R],was=['VIN_Speed_Up_Communization_Reform'])
n('NAM','Protect Nguyen Thi Nam and the Patriotic Landowners',1,14,cost=25,pre=['PCC','SLOW'],tag='lever',alt=1,fx=['Needs both: landlord executions capped; stability up'],was=['New'])
n('LYN','Ignore the Village Lynchings of Landlords',4,14,cost=25,pre=['R09','ACC'],tag='lever',fx=['Needs both: the 1953-56 excesses; stability down, communist support up'],was=['New'])
n('HARV','A Bountiful Harvest',1,15,cost=17.5,pre=['NAM'],tag='lever',alt=1,fx=[R],was=['VIN_A_Bountiful_Harvest'])
n('NEXT','The Next Step of the Revolution',4,15,cost=17.5,pre=['LYN'],tag='lever',fx=[R],was=['VIN_The_Next_Step_of_Revolution'])
n('NV','The Nhan Van-Giai Pham Affair',12.5,11,cost=28,pre=['VCR|VCD'],av=['HARV|NEXT'],f='1956.09.20',tag='unlock',fx=[R],was=['VIN_Nhan_Van_Giai_Pham_Affair'])
n('FLX2','Let a Hundred Flowers Bloom',11,12,cost=28,pre=['NV'],ex=['DRT'],tag='choice',alt=1,fx=[R],was=['VIN_Let_Hundred_Flowers_Bloom'])
n('DRT','Destroy Reactionary Thoughts',14,12,cost=28,pre=['NV'],ex=['FLX2'],tag='choice',fx=[R],was=['VIN_Destroy_Reactionary_Thoughts'])
n('POET','Permit the New Poetry Movement',10.5,13,cost=28,pre=['FLX2'],tag='lever',alt=1,fx=[R],was=['VIN_The_New_Poetry_Movement','VIN_People_Speak_We_Listen'])
n('LIB','Liberalize Culture and Thought',11.5,13,cost=28,pre=['FLX2'],tag='lever',alt=1,fx=[R],was=['VIN_Cultural_Liberalization','VIN_Accept_Democratization_and_Individualization'])
n('R30','Resolution No. 30 on Culture and Arts',13.5,13,cost=28,pre=['DRT'],tag='lever',fx=[R],was=['VIN_Nghi_Quyet_So_30_Van_Nghe'])
n('IDEO','Ideological Loyalty and Unity of Thought and Action',14.5,13,cost=28,pre=['DRT'],tag='lever',fx=[R],was=['VIN_Enforce_Ideological_Unity','VIN_The_Enemies_in_Our_Mind','VIN_The_Counterrevolutionary_Betrayal','VIN_Nothing_But_Punishment'])
n('HTC','Let a Hundred Thoughts Contend',11,14,cost=28,pre=['POET','LIB'],tag='lever',alt=1,fx=['Needs both'],was=['VIN_Let_Hundred_Thoughts_Contend','VIN_Across_the_Spectrum','VIN_Two_Thousand_Years_of_History'])
n('EWS','Every Writer Is a Soldier',14,14,cost=28,pre=['R30','IDEO'],tag='lever',fx=['Needs both'],was=['VIN_Every_Writer_is_a_Soldier','VIN_Enforce_Purges_Against_Revisionist_Arts','VIN_Stand_Together_In_Orthodoxy'])
n('PSL','The People Spoke, We Listened',11,15,cost=28,pre=['HTC'],tag='lever',alt=1,fx=[R],was=['VIN_People_Speak_We_Listen'])
n('UPB','A United Front of the Pen and the Bayonet',14,15,cost=28,pre=['EWS'],tag='lever',fx=[R],was=['VIN_Of_Our_Pen_and_Bayonet','VIN_A_United_Front','VIN_Do_Not_Be_Deceived'])
# ---------- 1957 to 1960: SUCCESSION AND THE THIRD CONGRESS ----------
n('DIR','The Succession Question',8,16,cost=28,pre=['HARV|NEXT','PSL|UPB'],tag='unlock',fx=['Needs land reform and the Nhan Van affair settled','Truong Chinh resigned in Oct 1956 over land reform; Ho Chi Minh holds the post himself until the Third Congress','The leader picked below becomes the party leader (historically Le Duan, who ran the Secretariat from 1957 and was elected First Secretary at the Third Congress in Sep 1960)'],was=['VIN_The_Successor_Question','Decide on our Revolution\'s direction (drawio)'])
n('PAT','Empower the National Patriotic Struggle',5,17,cost=17.5,pre=['DIR'],ex=['CLS','CHH'],tag='choice',alt=1,fx=['Military-led line'],was=['VIN_Unity_for_Independence'])
n('CLS','Re-emphasize the Class Struggle',8,17,cost=25,pre=['DIR'],ex=['PAT','CHH'],tag='choice',alt=1,fx=['Worker-led line'],was=['New'])
n('CHH','Carry Out the Party Rectification (Chinh Huan)',11,17,cost=17.5,pre=['DIR'],ex=['PAT','CLS'],tag='choice',fx=['Party-led line'],was=['VIN_Under_Political_Discipline'])
n('GIAP','Empower Vo Nguyen Giap',4.5,18,cost=28,pre=['PAT'],ex=['THANH'],tag='choice',alt=1,fx=['Giap becomes party leader'],was=['VIN_The_Peoples_General'])
n('THANH','Empower Nguyen Chi Thanh',5.5,18,cost=28,pre=['PAT'],ex=['GIAP'],tag='choice',alt=1,fx=['Nguyen Chi Thanh becomes party leader'],was=['VIN_The_Commissar'])
n('HQV','Empower Hoang Quoc Viet',7.5,18,cost=25,pre=['CLS'],ex=['TBI'],tag='choice',alt=1,fx=['Hoang Quoc Viet becomes party leader'],was=['VIN_A_Radical_Choice'])
n('TBI','Empower the Trade Union Cadres',8.5,18,cost=25,pre=['CLS'],ex=['HQV'],tag='choice',alt=1,fx=['A collective worker leadership; Hoang Quoc Viet stays in the Confederation'],was=['New (second option so the class line is a choice)'])
n('LED','Empower Le Duan',10.5,18,cost=28,pre=['CHH'],ex=['TCH'],tag='choice',fx=['Le Duan becomes First Secretary at the Third Congress (historical)'],was=['VIN_Our_Southern_Comrade'])
n('TCH','Keep Truong Chinh\'s Powers',11.5,18,cost=28,pre=['CHH'],ex=['LED'],tag='choice',alt=1,fx=['Off-history: Truong Chinh survives the land reform fallout and returns as General Secretary'],was=['VIN_The_Face_of_the_Party'])
n('LOVE','The Love of Our Nation',5,19,cost=17.5,pre=['GIAP|THANH'],tag='lever',alt=1,fx=['Merges the patriotic line'],was=['VIN_The_Virtue_of_Mind','VIN_The_National_Struggle'])
n('BRAVE','The Courage of Our Workers',8,19,cost=17.5,pre=['HQV|TBI'],tag='lever',alt=1,fx=['Merges the class line'],was=['VIN_The_Revolutionary_Struggle'])
n('HEART','The Strength of the People\'s Heart',11,19,cost=17.5,pre=['LED|TCH'],tag='lever',fx=['Merges the party line'],was=['VIN_The_Strength_in_Our_Heart'])
n('RPD','The Right Path to Democratization',7.5,20,cost=28,pre=['LOVE|BRAVE|HEART'],av=['PSL'],ex=['CONG3'],tag='choice',alt=1,fx=['Needs a line closed and the liberal culture line'],was=['VIN_The_Right_Path_to_Democratization'])
n('CONG3','The Third Party Congress',8.5,20,cost=28,pre=['LOVE|BRAVE|HEART'],ex=['RPD'],f='1960.09.05',tag='unlock',fx=[R,'Ends the 1949-60 political tree'],was=['VIN_Dai_Hoi_III'])
n('BUDA','The Budapest Model',7,21,cost=28,pre=['RPD'],ex=['UHO'],tag='choice',alt=1,fx=[R],was=['VIN_The_Budapest_Model'])
n('UHO','Uncle Ho\'s Approach',8,21,cost=28,pre=['RPD'],ex=['BUDA'],tag='choice',alt=1,fx=[R],was=['VIN_Ho_Chi_Minh_Promises'])
n('ENDS','Put an End to the Stalinist Model',7,22,cost=28,pre=['BUDA'],tag='lever',alt=1,fx=[R],was=['VIN_Double_Down_on_De_Stalinzation'])
n('SDEM','Agree to a Socialist Democracy',8,22,cost=28,pre=['UHO'],tag='lever',alt=1,fx=[R],was=['VIN_Agreement_for_Democracy'])

# ---------- STALINIST PATH (kept as is) ----------
STL='Kept as is: VIN_STL_'
n('STL_PREP','Prepare the Coup',21,0,cost=25,tag=K,alt=1,fx=['Unchanged; available after Support the Anti-Ho Stalinist Coup (VIN_Backs_Danh)'],was=[STL+'Prepare_Coup'])
n('STL_MOS','Contact the Moscow Cell',18.5,1,cost=25,pre=['STL_PREP'],tag=K,alt=1,fx=['Unchanged'],was=[STL+'Contact_Moscow_Cell'])
n('STL_AID','Transport Soviet Aid',21,1,cost=25,pre=['STL_PREP'],tag=K,alt=1,fx=['Unchanged'],was=[STL+'Transport_Soviet_Aid'])
n('STL_GL','Recruit the Giang-Liem Army Group',23.5,1,cost=25,pre=['STL_PREP'],tag=K,alt=1,fx=['Unchanged'],was=[STL+'Recruit_Giang_Liem_Army_Group'])
n('STL_CALL','Call Stalin',19.5,2,cost=25,pre=['STL_MOS|STL_AID'],tag=K,alt=1,fx=['Unchanged'],was=[STL+'Call_Stalin'])
n('STL_ISO','Isolate the Thermidorians',22.5,2,cost=25,pre=['STL_AID|STL_GL'],tag=K,alt=1,fx=['Unchanged'],was=[STL+'Isolate_Thermidorians'])
n('STL_PULL','Pull the Trigger',21,3,cost=25,pre=['STL_CALL','STL_ISO'],tag=K,alt=1,fx=['Unchanged; success sets VIN_Danh_Coup_Succeeded'],was=[STL+'Pull_The_Trigger'])
n('STL_GSD','General Secretary Tran Ngoc Danh',21,5,cost=25,tag=K,alt=1,fx=['Unchanged; shown after a successful coup'],was=[STL+'General_Secretary_Danh'])
n('STL_YTH','Uncle Danh\'s Communist Youth',19,6,cost=25,pre=['STL_GSD'],tag=K,alt=1,fx=['Unchanged'],was=[STL+'Uncle_Danh_Youth'])
n('STL_CULT','Cultivate the Cult of Uncle Danh',21,6,cost=25,pre=['STL_GSD'],tag=K,alt=1,fx=['Unchanged'],was=[STL+'Danh_Cult_of_Personality'])
n('STL_UNC','Uncover Ho\'s Mistakes',23,6,cost=25,pre=['STL_GSD'],tag=K,alt=1,fx=['Unchanged'],was=[STL+'Uncover_Ho_Mistakes'])
n('STL_SRV','Found the Soviet Republic of Vietnam',21,7,cost=25,pre=['STL_YTH|STL_CULT|STL_UNC'],tag=K,alt=1,fx=['Unchanged'],was=[STL+'Found_Soviet_Republic'])
n('STL_EMC','Host an Emergency Party Congress',19,8,cost=25,pre=['STL_SRV'],tag=K,alt=1,fx=['Unchanged'],was=[STL+'Hosting_Emergency_Congress'])
n('STL_KCC','Recruit Kieu Cong Cung and More Allies',21,8,cost=25,pre=['STL_SRV'],tag=K,alt=1,fx=['Unchanged'],was=[STL+'Recruit_Kieu_Cong_Cung'])
n('STL_CLS','Intensify the Class Struggle',23,8,cost=25,pre=['STL_SRV'],tag=K,alt=1,fx=['Unchanged'],was=[STL+'Intensify_Class_Struggle'])
n('STL_EB','Integrate into the Eastern Bloc',20,9,cost=25,pre=['STL_EMC|STL_KCC|STL_CLS'],tag=K,alt=1,fx=['Unchanged'],was=[STL+'Integrate_Eastern_Bloc'])
n('STL_COL','Collectivize the Liberated Zones',22,9,cost=25,pre=['STL_EMC|STL_KCC|STL_CLS'],tag=K,alt=1,fx=['Unchanged'],was=[STL+'Collectivize_Liberated_Zones'])
n('STL_ENF','Enforce Marxist-Leninist-Stalinist Orthodoxy',21,10,cost=25,pre=['STL_EB|STL_COL'],tag=K,alt=1,fx=['Unchanged; opens The Fate of Stalin (was: Reign/Death of Stalin directly)'],was=[STL+'Enforce_Orthodoxy'])
n('STL_VCP','Re-establish the Vietnamese Communist Party',21,11,cost=25,pre=['STL_ENF'],av=['LIVES|DEATH'],tag=K,alt=1,fx=['Unchanged'],was=[STL+'Reestablish_VCP'])
n('STL_VIC','Victory of Socialism!',20.5,12,cost=25,pre=['STL_VCP'],tag=K,alt=1,fx=['Unchanged'],was=[STL+'Victory_of_Socialism'])
n('STL_COM','Join COMECON and the Soviet Faction',21.5,12,cost=25,pre=['STL_VCP'],tag=K,alt=1,fx=['Unchanged; drawn beside Victory of Socialism (today it follows it)'],was=[STL+'Join_COMECON'])

# ---------- FOREIGN POLICY: VIN_FORPOL (shared focus) ----------
n('F2','Eyes Upon the World',31,0,cost=50,tag=K,fx=['Existing, under Our Position in the New Order and The Quest for UN Recognition','Its Sainteny branch is unchanged and not drawn'],was=['VIN_Eyes_Upon_the_World'])
n('FSB','Our Socialist Brothers',27.5,1,cost=50,pre=['F2'],tag=K,fx=['Existing'],was=['VIN_Our_Socialist_Brothers'])
n('FBD','Bamboo Diplomacy',29,1,cost=17.5,pre=['F2'],tag='lever',fx=[R,'Moved from the political tree'],was=['VIN_Bamboo_Diplomacy (VIN_50s.txt)'])
n('FNO','A New Order in Indochina',31,1,cost=50,pre=['F2'],tag=K,fx=['Existing'],was=['VIN_New_Order_in_Indochina'])
n('FIT','Establish International Ties',28.5,2,cost=17.5,pre=['FBD','FSB'],tag='lever',fx=[R,'Moved; needs Bamboo Diplomacy and Our Socialist Brothers'],was=['VIN_Establish_International_Ties (VIN_50s.txt)'])
n('FLK','Support the Lao Issara and Khmer Issarak',31,2,cost=17.5,pre=['FNO'],tag='lever',fx=[R,'Moved; bypassed once the Union question is answered with One Union (the parties are not split)'],was=['VIN_Support_Lao_Issara_Khmer_Issarak (VIN_50s.txt)'])
n('FLA','The Land of a Million Elephants',30.5,3,cost=50,pre=['FLK'],tag=K,fx=['Existing; prerequisite moves from New Order to the Lao/Khmer support focus'],was=['VIN_Land_of_a_Million_Elephants'])
n('FAN','The Land of Angkor',31.5,3,cost=50,pre=['FLK'],tag=K,fx=['Existing; prerequisite moves from New Order to the Lao/Khmer support focus'],was=['VIN_Land_of_Angkor'])
# China: VIN_FORPOL owns the fork; the drawio's Fate of Mainland China and its journeys fold into The Giant in the North
n('GN','The Giant in the North',34,1,cost=50,pre=['F2'],tag=K,fx=['Existing; absorbs the drawio\'s Fate of Mainland China','Bypassed once CHI or PRC ceases to exist'],was=['VIN_The_Giant_in_the_North','Fate of Mainland China (drawio)'],lk=[['Reads','CHI / PRC existence']])
n('RED','A Red Sun Over China',33.5,2,cost=5,pre=['GN'],ex=['WHITE'],tag=K,fx=['Existing; its Beijing visit and Asian revolution branches are unchanged and not drawn'],was=['VIN_Red_Sun_Over_China'])
n('WHITE','A White Sun Over China',34.5,2,cost=5,pre=['GN'],ex=['RED'],tag=K,alt=1,fx=['Existing; its Lu Han and Kunming branches are unchanged and not drawn'],was=['VIN_White_Sun_Over_China'])
n('BJG','The Beijing-Moscow Journey',33.5,3,cost=17.5,pre=['RED'],tag='lever',fx=[R,'Moved from the political tree; no longer a mutually exclusive pair (Red and White Sun already are)'],was=['VIN_1950_Trip_Beijing_Moscow (VIN_50s.txt)'])
n('NKG','The Nanking-Moscow Journey',34.5,3,cost=17.5,pre=['WHITE'],tag='lever',alt=1,fx=[R,'Moved from the political tree'],was=['VIN_1950_Trip_Nanking_Moscow (VIN_50s.txt)'])
n('GPD','Found the General Political Department',33.5,4,cost=17.5,pre=['BJG'],tag='lever',fx=[R,'Moved from the political tree'],was=['VIN_Found_Tong_Cuc_Chinh_Tri (VIN_50s.txt)'])
n('DANG','Learn from the Kuomintang Party-State Model',34.5,4,cost=17.5,pre=['NKG'],tag='lever',alt=1,fx=['Nationalist support +5%; Dang Ta stability +5%','Media law: party controlled'],was=['VIN_Learning_Hundred_Flowers_Campaign (replaced; anachronistic in 1950)'])
# America
n('AM','Status of Vietnamese-American "Friendship"',37,1,cost=17.5,pre=['F2'],tag='unlock',fx=['Event: Status of America\'s Friendship (new)'],was=['New (drawio placed it under the intelligentsia)'])
n('DEER','Host the New Deer Team',36.5,2,cost=25,pre=['AM'],ex=['CAUT'],tag='choice',alt=1,fx=['Only after USA completes USA_50s_Reestablish_Deer_Team; bypassed otherwise'],was=['New'],lk=[['Reads','USA_50s_Reestablish_Deer_Team']])
n('CAUT','Wary of the American Imperialist Agenda',37.5,2,cost=25,pre=['AM'],ex=['DEER'],tag='choice',fx=['Only if the USA backs VIE or FRE through its tree and never VIN; bypassed otherwise'],was=['New'],lk=[['Reads','USA support for VIE / FRE']])
n('TRU','Pursue Closer Ties with Truman',36.5,3,cost=25,pre=['DEER'],tag='choice',alt=1,fx=['VIN and USA event: Ho\'s telegram to Truman','Opinion -15 with SOV and its subjects','Makes Accept Multi-Partyism available in the political tree'],was=['New'],lk=[['Sends','event to USA (new)']])
n('SOCB','Cement Ties with the Socialist Bloc',37.5,3,cost=25,pre=['CAUT'],tag='lever',fx=['Better trade with COMECON members','Opinion +15 with SOV and its subjects'],was=['New'])

n('DT','Status of the Dang Ta',17,13,0,tag='event',kind='event',fx=['New dynamic national spirit for the party, added at game start','Ho cult / Buddhism, Chau fork, trade union, Dang Ta model, Viet Cach fork move its modifiers','See the panel for the proposed starting values'],was=['New'])

START, END = '1949.5.23', '1960.12.31'
ORDER = ('R0 DIEM DANH COUPb ROOT VQ VQb TU REL HOC YOUTH TUb CHAU CHb MEO VAS INTEL '
         'CONG2 LIENV UNION THREE F2 GN RED BJG GPD AM CAUT SOCB STAL DEATH REF VCD LAND MAO R09 ACC LYN NEXT '
         'NV DRT R30 IDEO EWS UPB DIR CHH LED HEART CONG3').split()
META = dict(
    out='vin_tree_draft.html', title='VIN Tree Draft',
    hero_h='The Viet Minh 1949 to 1960: letters, purges and a party re-founded',
    hero_p='The political half of VIN_1950s, rebuilt from the 2026 drawio draft. The 1949 Danh letters open six two-way questions that merge into the Ho Chi Minh Youth, the Trade Union and the intelligentsia; the 1951 Congress re-founds the party and picks a General Secretary; land reform, the Indochinese Union and Nhan Van-Giai Pham lead to the Third Congress. The Stalinist coup branch is kept as it is. America, the China fork and three more foreign-policy focuses move to VIN_FORPOL. Long cross-branch prerequisites are availability checks (listed in each tooltip), not lines.',
    window='Democratic Republic of Vietnam · National Focus', sub='Ho Chi Minh · May 1949 to 1960 · draft 1',
    nav=[['Party', 0], ['Stalinist path', 17], ['Foreign policy', 27]],
    histx=0, first='DANH', end_label='Third Party Congress',
    timeline_h='Timeline check: the historical path against the dates',
    links_p='The political tree reads the Soviet answer to Danh and Stalin\'s fate; VIN_FORPOL reads the American Deer Team and the fate of China.',
    moved_h='Moved to VIN_FORPOL', moved_p='Foreign policy focuses from today\'s political tree and the drawio. The rest of VIN_FORPOL is unchanged.',
    note='From a static parse of <code>development-branch</code> (VIN_50s.txt, VIN_FORPOL.txt) and the drawio, 13 Dec 2026. Costs are proposals; the economy, army, campaign and Geneva branches are not drawn and do not change. Nothing was tested in game.',
    zones=[['Party and state, 1949 to 1960 (clicked)', 0, 16], ['Stalinist path (kept as is)', 17, 25], ['Foreign policy: VIN_FORPOL', 27, 38]],
    branches=[['Party and State', 0, 16], ['Stalinist Path (kept as is)', 18, 24, 0], ['Foreign Policy', 27.5, 37.5]],
    cols=40, foreign=[[27, 39]], inlay=[23, 6], rows=23,
    panel=dict(x=17, y=14, w=9, html='<h3>Status of the Dang Ta (proposal)</h3><small>Dynamic spirit; starting values, each moved by focuses</small><table class="ff"><tr><th>Modifier</th><th>Start</th><th>Moved by</th></tr><tr><td>Stability</td><td>+5%</td><td>Dang Ta model +5%, Viet Cach fork &plusmn;5%</td></tr><tr><td>Core defence / attack</td><td>0</td><td>Ho cult +10% def, Buddhism +10% att, Chau fork &plusmn;5%</td></tr><tr><td>Research speed</td><td>0</td><td>Ho cult +3%, Buddhism -3%</td></tr><tr><td>Supply consumption</td><td>0</td><td>Chau fork &plusmn;10%</td></tr><tr><td>Recruitable population</td><td>0</td><td>Viet Cach fork &plusmn;0.5%</td></tr><tr><td>Production / construction</td><td>0</td><td>Trade union fork +10%</td></tr></table>'))
