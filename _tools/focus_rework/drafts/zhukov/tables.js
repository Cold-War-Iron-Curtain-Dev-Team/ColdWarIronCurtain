const EV=[
['1959.01.27','XXI Congress: Zhukov\'s coup (if two forces are irritated)','sov_beria.2 loads this tree','Beria tree coup check'],
['1959.05.27','Berlin ultimatum deadline','Let the Berlin Ultimatum Lapse','berlincrisis events'],
['1960.02.13','Mikoyan\'s Havana trade agreement','The Havana Trade Agreement','cuba events'],
['1960.05.01','U-2 shot down','The U-2 Incident','None'],
['1960.07.16','Soviet experts recalled from China (in reality)','Keep the Advisers in China','PRC trees'],
['1960.09.05','Lumumba dismissed','Back Lumumba','congo_mutiny events'],
['1961.04.12','Gagarin','Gagarin','flavorsov.2'],
['1961.08.13','The Berlin Wall','The Berlin Wall','berlincrisis events'],
['1961.10.17','XXII Congress: the election','The XXII Congress','SOV_ZKH.1'],
['1962.05.24','Presidium approves Anadyr','Operation Anadyr / No Missiles','cubamc events'],
['1962.06.01','Novocherkassk price rise','The Novocherkassk Price Rise','SOV_Khruschev: meat production'],
['1962.11.18','Ivan Denisovich published','One Day in the Life of Ivan Denisovich','None'],
['1963.08.05','Partial Test Ban Treaty','The Partial Test Ban','None'],
['1964.07.15','Kolkhoz pensions law','Pensions for Collective Farmers','SOV_Khruschev focus'],
['1965.02.07','Aid to Hanoi','Joint Aid to Hanoi','Vietnam events'],
['1965.05.09','Victory Day a holiday','Victory Day, a Holiday','SOV_Brezhnev focus'],
['1965.09.27','Kosygin reform','The Kosygin Reform / Defence Industry First','SOV_Brezhnev focus'],
['1966.02.10','Sinyavsky-Daniel trial','The Sinyavsky-Daniel Trial','SOV_Brezhnev focus'],
['1966.03.29','XXIII Congress','The XXIII Congress','SOV_Brezhnev focus'],
['1967.06.05','Six-Day War','The Mediterranean Squadron','SIX_DAYS_WAR events'],
['1967.10.12','Universal Military Duty law','Two-Year Conscription','SOV_Brezhnev: Reduce Conscription Time'],
['1968.08.20','Prague','Operation Danube / Leave Prague','prague_spring events'],
['1969.04','Zhukov\'s memoirs','Memoirs and Reflections','None'],
['1970.08.12','Moscow Treaty','The Moscow Treaty with Bonn','WGR_60s Ostpolitik'],
['1971.03.30','XXIV Congress','The XXIV Congress','SOV_Brezhnev focus'],
['1971.08.09','Indo-Soviet treaty','The Indo-Soviet Treaty','None'],
['1972.05.26','SALT I','SALT I','Breznev_Events SALT'],
['1973.10.12','Yom Kippur airlift','The Yom Kippur Airlift','None'],
['1974.06.18','Zhukov dies (real date)','Event: Ustinov or Andropov','SOV_ZKH.3']];
const MV=[['1961 to 1970','Polina Zhemchuzhina\'s tree (neo-Stalinist coup), then Masherov (SOV_ZKH.2)','not drafted'],['1974 onwards','Ustinov or Andropov after Zhukov (SOV_ZKH.3); the existing SOV_Ustinov and SOV_Andropov trees','existing trees']];
const DF=[['The coup tree was 4 focuses','SOV_Zhukov_Coup has only the outline\'s revert focuses','A full tree: two chapters and two objective plans'],['The SOV_ZKH events are unused','Five events exist with no caller','The election, both deaths and the successors are wired in'],['No Zhukov parallels','Nothing models Zhukov in power','His real 1955-57 positions (one-man command, the truth about 1941, spetsnaz) and the 1959-74 calendar']];
const INB=[['Berlin','berlincrisis events','Let the Ultimatum Lapse; The Berlin Wall'],['Cuba','cuba and cubamc events','Havana Trade Agreement; Anadyr'],['Congo','congo_mutiny events','Back Lumumba'],['China','PRC trees','Keep the Advisers; Restore the Alliance'],['Middle East','SIX_DAYS_WAR events','The Mediterranean Squadron'],['Prague Spring','prague_spring events','Operation Danube / Leave Prague']];
const FLG=[['SOV_beria_army / _people / _party','Beria Four Forces','carried over; read by the XXII Congress vote'],['SOV_zh_old_guard (new)','this tree','0-3; decides Zhukov or Zhemchuzhina']];
