PUBLICATION library
# The reference library a player opens from the book button. Each article is written as of
# its revision date: a reader never sees a revision before its day, so no text may know a
# later event. Facts and sources were checked on 2026-12-19/20; the claim table is in
# _local/encyclopedia-research/content/claims-history-people.tsv (not shipped).
#
# Article numbers are permanent (saves keep them). 1-12 are reserved for the twelve
# mechanics articles of the earlier library (src/encyclopedia.js), 13 is About,
# 101-112 history, 201-210 people, 301-311 technology and 401-410 culture, in the earlier
# library's order (a number whose topic falls outside every edition stays unused). New topics
# follow each list: history from 113, people from 211, technology from 312, culture from 411.
# Each section beyond the first articles lives in its own file under library/, one writer each.

EDITION mac FROM 1987-08-11 UNTIL 1991-05-12 ON mac1987

INCLUDE library/history.ctp
INCLUDE library/people.ctp
INCLUDE library/technology.ctp
INCLUDE library/culture.ctp

SOURCE hcguide "HyperCard User's Guide" | Apple Computer, 1987: https://www.vintageapple.org/macmanuals/pdf/HyperCard_Users_Guide_1987.pdf | p. 3
SOURCE cwic "Cold War Iron Curtain: the reference library stack" | _tools/curtaintalk/publications/library.ctp and src/mac1987.js | this repository
SOURCE treaty "The North Atlantic Treaty" | NATO: https://nato.int/en/about-us/official-texts-and-resources/official-texts/1949/04/04/the-north-atlantic-treaty | Article 5 and signing line
SOURCE ohnato "North Atlantic Treaty Organization (NATO), 1949" | US Department of State, Office of the Historian: https://history.state.gov/milestones/1945-1952/nato | founding members, Korean War and enlargement paragraphs
SOURCE ohairlift "The Berlin Airlift, 1948-1949" | US Department of State, Office of the Historian: https://history.state.gov/milestones/1945-1952/berlin-airlift | final paragraphs
SOURCE saceur "The North Atlantic Council appoints General Dwight D. Eisenhower to be the first SACEUR" | NATO: https://www.nato.int/en/news-and-events/articles/news/1950/12/19/the-north-atlantic-council-appoints-general-dwight-d-eisenhower-to-be-the-first-supreme-allied-commander-europe-saceur | 19 December 1950
SOURCE ohchina "The Chinese Revolution of 1949" | US Department of State, Office of the Historian: https://history.state.gov/milestones/1945-1952/chinese-rev | main text
SOURCE ohkorea "The Korean War, 1950-1953" | US Department of State, Office of the Historian: https://history.state.gov/milestones/1945-1952/korean-war | main text
SOURCE armistice "Armistice Agreement for the Restoration of the South Korean State (1953)" | US National Archives, Milestone Documents: https://www.archives.gov/milestone-documents/armistice-agreement-restoration-south-korean-state | background, summary and Article I extract
SOURCE uniting "Uniting for Peace, General Assembly resolution 377 (V): introductory note" | UN Audiovisual Library of International Law: https://legal.un.org/avl/ha/ufp/ufp.html | introductory note
SOURCE marienfelde "Scene of Migration (Marienfelde Refugee Center)" | Stiftung Berliner Mauer: https://www.stiftung-berliner-mauer.de/en/marienfelde-refugee-center/historical-site/scene-of-migration | main text
SOURCE chronik13 "Chronicle of the Berlin Wall: 13 August 1961" | Chronik der Mauer (bpb, ZZF, Deutschlandradio): https://www.chronik-der-mauer.de/en/chronicle/182142/13-august-1961 | 13 August entry
SOURCE chroniksep61 "Chronicle of the Berlin Wall: September 1961" | Chronik der Mauer: https://www.chronik-der-mauer.de/en/chronicle//_year1961/_month9/?month=9&year=1961&opennid=176669&moc=1 | 9 September 1961 entry
SOURCE chroniknov89 "Chronicle of the Berlin Wall: November 1989" | Chronik der Mauer: https://www.chronik-der-mauer.de/en/chronicle//_year1989/_month11/?month=11&year=1989&opennid=182538&moc=1 | 9 November, 6.50 p.m., 8.15 p.m. and 11.30 p.m.
SOURCE ohberlin "The Berlin Crisis, 1958-1961" | US Department of State, Office of the Historian: https://history.state.gov/milestones/1953-1960/berlin-crises | main text
SOURCE bwf "The Berlin Wall" | Stiftung Berliner Mauer: https://www.stiftung-berliner-mauer.de/en/topics/berlin-wall | border strip section
SOURCE frus196 "FRUS 1961-63, vol. XIV, doc. 196: editorial note" | US Department of State, Office of the Historian: https://history.state.gov/historicaldocuments/frus1961-63v14/d196 | Checkpoint Charlie, 27-28 October 1961
SOURCE twoplusfour "Enabling people to live in freedom and democracy: the signing of the 2+4 Treaty" | German Federal Government: https://www.bundesregierung.de/breg-en/service/archive/signing-2-4-agreement-1785632 | main text
SOURCE ohcuba "The Cuban Missile Crisis, October 1962" | US Department of State, Office of the Historian: https://history.state.gov/milestones/1961-1968/cuban-missile-crisis | main text
SOURCE frus18 "FRUS 1961-63, vol. XI, doc. 18: transcript of a meeting at the White House, 16 October 1962, 11.50 a.m." | US Department of State, Office of the Historian: https://history.state.gov/historicaldocuments/frus1961-63v11/d18 | source note
SOURCE ohafg "The Soviet Invasion of Afghanistan and the U.S. Response, 1978-1980" | US Department of State, Office of the Historian: https://history.state.gov/milestones/1977-1980/soviet-invasion-afghanistan | background, main text and US response
SOURCE pdb165 "FRUS 1977-80, vol. XII, doc. 165: Prospects for Insurgency in Afghanistan, 14 January 1980" | US Department of State, Office of the Historian: https://history.state.gov/historicaldocuments/frus1977-80v12/d165 | annex text
SOURCE nsaafg "Volume II: Afghanistan: Lessons from the Last War, Part 3" | National Security Archive: https://nsarchive.gwu.edu/briefing-book/afghanistan-russia-programs/2001-10-09/volume-ii-afghanistan-lessons-last-war-part-3 | Pakistan section
SOURCE rferl "Twenty Years After Pullout, Soviet-Afghan Conflict Still Haunts" | Radio Free Europe/Radio Liberty: https://www.rferl.org/a/Twenty_Years_After_Pullout_SovietAfghan_Conflict_Still_Haunts/1493064.html | main text
SOURCE nobelbio "Lech Walesa: Biographical" | Nobel Foundation: https://www.nobelprize.org/prizes/peace/1983/walesa/biographical/ | biography
SOURCE nobel83 "The Nobel Peace Prize 1983" | Nobel Foundation: https://www.nobelprize.org/prizes/peace/1983/summary/ | summary
SOURCE ecs "How did Solidarnosc (Solidarity) come to be?" | European Solidarity Centre, Gdansk: https://ecs.gda.pl/en/how-did-solidarnosc-solidarity-come-to-be/ | main text
SOURCE ipn "The elections of 4 June 1989: the defeat of the communist system and the triumph of Solidarity" | Institute of National Remembrance, Poland: https://eng.ipn.gov.pl/en/news/4206,The-elections-of-4-June-1989-The-defeat-of-the-communist-system-and-the-triumph-.html | main text

ARTICLE 13 about "About this library"
  SECTION About
  REVISION 1987-08-11
    TEXT This library is a HyperCard stack of short entries on the postwar world. Each entry is a run of cards, and on a compact Macintosh a card fills the whole screen. ^hcguide ^cwic
    TEXT To read an entry, click its title on the Index card. The arrows at the foot of the card turn its pages, the buttons under See also open related entries, Index returns to the list and Quit puts the library away. Entries are revised when events overtake them. ^cwic
    TEXT The library was made for Cold War Iron Curtain. Its typefaces and pictures were drawn for it, and every paragraph rests on the sources listed with it in the library's source file. ^cwic
END ARTICLE

ARTICLE 101 history.nato "North Atlantic Treaty"
  SECTION History
  REVISION 1987-08-11
    TEXT On 4 April 1949 twelve governments signed the North Atlantic Treaty in Washington: the United States, Canada, Belgium, Denmark, France, Iceland, Italy, Luxembourg, the Netherlands, Norway, Portugal and the United Kingdom. The Soviet blockade of West Berlin was still in force; it was lifted on 12 May. ^treaty ^ohnato ^ohairlift
    TEXT Under Article 5 the parties agreed that an armed attack against one or more of them in Europe or North America shall be considered an attack against them all. Each would answer with such action, including armed force, as it judged necessary. ^treaty
    TEXT The treaty did not at first put an allied army in the field. The war in [[history.korea|Korea]] led the members to integrate their forces under a central headquarters, and on 19 December 1950 the North Atlantic Council appointed General Dwight D. Eisenhower the first Supreme Allied Commander Europe. The Federal Republic of Germany joined the alliance in 1955. ^ohnato ^saceur
    SEE history.wall
END ARTICLE

ARTICLE 102 history.korea "Korean War"
  SECTION History
  TAG KOR
  REVISION 1987-08-11
    TEXT On 1 October 1949 Mao Zedong proclaimed the People's Republic of China. Chiang Kai-shek and his forces withdrew to Taiwan, and the United States went on recognizing the Republic of China there as the government of China. ^ohchina
    TEXT On 25 June 1950 war broke out along the 38th parallel, the line dividing Korea, when the North's army invaded the South. The Soviet Union was then boycotting the Security Council, and a force authorized by the United Nations and led by the United States pushed the North's army back above the parallel and beyond. ^ohkorea ^armistice ^uniting
    TEXT The People's Republic of China entered the war late in 1950. The front settled near the old dividing line, and the armistice signed on 27 July 1953 set a demilitarized zone, each side drawing back two kilometres from the line. It stopped the fighting but was not a peace treaty. The two Koreas remain separate, holding almost the same ground as in June 1950. ^ohkorea ^armistice
    SEE history.nato
END ARTICLE

ARTICLE 105 history.wall "Berlin Wall"
  SECTION History
  TAG DDR
  REVISION 1987-08-11
    TEXT Before August 1961 nearly three million people had left the German Democratic Republic for West Germany. ^marienfelde
    TEXT In the early morning of 13 August 1961 East German border police began tearing up streets along the sector border in Berlin and piling the asphalt and paving stones into barricades. The barbed wire was soon expanded into concrete walls and guard towers, with a border strip behind them that the West calls the death strip. ^chronik13 ^ohberlin ^bwf
    TEXT West Berlin stayed in Western hands, but its firms lost some 60,000 workers who lived in the East. On 27 and 28 October 1961 American and Soviet tanks faced each other at Checkpoint Charlie before both drew back. The wall still divides the city. ^ohberlin ^chroniksep61 ^frus196
    SEE history.nato
  REVISION 1989-11-10
    TEXT Before August 1961 nearly three million people had left the German Democratic Republic for West Germany. ^marienfelde
    TEXT In the early morning of 13 August 1961 East German border police began tearing up streets along the sector border in Berlin and piling the asphalt and paving stones into barricades. The barbed wire was soon expanded into concrete walls and guard towers, with a border strip behind them that the West calls the death strip. ^chronik13 ^ohberlin ^bwf
    TEXT West Berlin stayed in Western hands, but its firms lost some 60,000 workers who lived in the East. On 27 and 28 October 1961 American and Soviet tanks faced each other at Checkpoint Charlie before both drew back. ^ohberlin ^chroniksep61 ^frus196
    TEXT On the evening of 9 November 1989 an East German announcement that new travel rules applied at once drew crowds to the crossings. The guards had been told to send people back until the next day, but at about 11.30 p.m. the officers at Bornholmer Strasse opened the barrier and stopped checking passports. ^chroniknov89
    SEE history.nato
  REVISION 1990-10-03
    TEXT Before August 1961 nearly three million people had left the German Democratic Republic for West Germany. ^marienfelde
    TEXT In the early morning of 13 August 1961 East German border police began tearing up streets along the sector border in Berlin and piling the asphalt and paving stones into barricades. The barbed wire was soon expanded into concrete walls and guard towers, with a border strip behind them that the West called the death strip. ^chronik13 ^ohberlin ^bwf
    TEXT West Berlin stayed in Western hands, but its firms lost some 60,000 workers who lived in the East. On 27 and 28 October 1961 American and Soviet tanks faced each other at Checkpoint Charlie before both drew back. ^ohberlin ^chroniksep61 ^frus196
    TEXT On the evening of 9 November 1989 an East German announcement that new travel rules applied at once drew crowds to the crossings. The guards had been told to send people back until the next day, but at about 11.30 p.m. the officers at Bornholmer Strasse opened the barrier and stopped checking passports. ^chroniknov89
    TEXT On 12 September 1990 the foreign ministers of the two German states and the Four Powers signed the Two plus Four Treaty in Moscow. Germany was united on 3 October 1990. ^twoplusfour
    SEE history.nato
END ARTICLE

ARTICLE 106 history.cuba "Cuban Missile Crisis"
  SECTION History
  TAG CUB
  REVISION 1987-08-11
    TEXT On 14 October 1962 an American U-2 aircraft photographed Soviet missile sites under construction in Cuba. President John F. Kennedy was told of the photographs on the morning of 16 October. ^ohcuba ^frus18
    TEXT His advisers were divided. Some, including all the Joint Chiefs of Staff, argued for an air strike to destroy the missiles. Kennedy chose a naval quarantine of Cuba instead and announced it on national television on the evening of 22 October. ^ohcuba
    TEXT Messages passed between the White House and the Kremlin, directly and indirectly. On 28 October Nikita Khrushchev announced that the Soviet missiles would be dismantled and removed from Cuba, and the United States gave a guarantee that it would not attack the island. ^ohcuba
END ARTICLE

ARTICLE 109 history.afghanistan "War in Afghanistan"
  SECTION History
  TAG AFG
  REVISION 1987-08-11
    TEXT Soviet forces entered Afghanistan on 24 December 1979, during a struggle between the factions of the ruling People's Democratic Party. Soviet troops killed Hafizullah Amin and installed Babrak Karmal in his place. ^ohafg
    TEXT Within weeks Soviet and government forces held the towns and the main roads, while the resistance fought on in the countryside. Pakistan gave shelter to some three million Afghan refugees and became the route by which outside aid reached the resistance. ^pdb165 ^nsaafg
    TEXT The invasion strained detente. The United States answered with sanctions and trade embargoes and called for a boycott of the 1980 Olympic Games in Moscow. Soviet troops are still fighting in Afghanistan. ^ohafg ^rferl
  REVISION 1989-02-16
    TEXT Soviet forces entered Afghanistan on 24 December 1979, during a struggle between the factions of the ruling People's Democratic Party. Soviet troops killed Hafizullah Amin and installed Babrak Karmal in his place. ^ohafg
    TEXT Within weeks Soviet and government forces held the towns and the main roads, while the resistance fought on in the countryside. Pakistan gave shelter to some three million Afghan refugees and became the route by which outside aid reached the resistance. ^pdb165 ^nsaafg
    TEXT The invasion strained detente. The United States answered with sanctions and trade embargoes and called for a boycott of the 1980 Olympic Games in Moscow. ^ohafg
    TEXT The last Soviet troops crossed the border into Uzbekistan near Termez on 15 February 1989. The fighting inside Afghanistan goes on. ^rferl
END ARTICLE

ARTICLE 206 people.walesa "Lech Walesa"
  SECTION People
  TAG POL
  REVISION 1987-08-11
    TEXT Lech Walesa went to work as an electrician in the Gdansk shipyards in 1967. In 1976 he was dismissed for his activity as a shop steward. ^nobelbio
    TEXT In August 1980 he led the strike at the Gdansk shipyard. It began over the dismissal of Anna Walentynowicz, who was punished for her opposition work, and grew into a demand for the right to form independent trade unions. ^nobelbio ^ecs
    TEXT Under martial law Walesa kept in touch with the leaders of Solidarity working underground. In 1983 he received the Nobel Peace Prize for his non-violent struggle for free trade unions and human rights in Poland. ^nobelbio ^nobel83
  REVISION 1989-06-10
    TEXT Lech Walesa went to work as an electrician in the Gdansk shipyards in 1967. In 1976 he was dismissed for his activity as a shop steward. ^nobelbio
    TEXT In August 1980 he led the strike at the Gdansk shipyard. It began over the dismissal of Anna Walentynowicz, who was punished for her opposition work, and grew into a demand for the right to form independent trade unions. ^nobelbio ^ecs
    TEXT Under martial law Walesa kept in touch with the leaders of Solidarity working underground. In 1983 he received the Nobel Peace Prize for his non-violent struggle for free trade unions and human rights in Poland. ^nobelbio ^nobel83
    TEXT Talks at the Round Table led to elections on 4 June 1989. In the first round the opposition won 160 of the 161 seats it could contest in the Sejm and 92 of the 100 seats in the Senate. ^ipn
  REVISION 1990-12-15
    TEXT Lech Walesa went to work as an electrician in the Gdansk shipyards in 1967. In 1976 he was dismissed for his activity as a shop steward. ^nobelbio
    TEXT In August 1980 he led the strike at the Gdansk shipyard. It began over the dismissal of Anna Walentynowicz, who was punished for her opposition work, and grew into a demand for the right to form independent trade unions. ^nobelbio ^ecs
    TEXT Under martial law Walesa kept in touch with the leaders of Solidarity working underground. In 1983 he received the Nobel Peace Prize for his non-violent struggle for free trade unions and human rights in Poland. ^nobelbio ^nobel83
    TEXT Talks at the Round Table led to elections on 4 June 1989. In the first round the opposition won 160 of the 161 seats it could contest in the Sejm and 92 of the 100 seats in the Senate. ^ipn
    TEXT In December 1990 Walesa was elected President of the Republic of Poland in a general ballot. ^nobelbio
END ARTICLE
