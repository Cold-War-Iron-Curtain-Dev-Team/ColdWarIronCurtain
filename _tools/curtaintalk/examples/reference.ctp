# Cold War Reference Library (sample .ctp publication)
PUBLICATION cold_war_reference

# Gapless editions per bloc: Western and Eastern machines swap by game date.
EDITION print1949 FROM 1949-01-01 UNTIL 1972-12-31 ON bound_set BLOC west
EDITION terminal1973 FROM 1973-01-01 UNTIL 1986-12-31 ON retrieval_terminal BLOC west
EDITION mac1987 FROM 1987-01-01 UNTIL 1999-12-31 ON mac_desktop BLOC west
EDITION bse2 FROM 1950-01-01 UNTIL 1968-12-31 ON bse_print BLOC east
EDITION bse3 FROM 1969-01-01 UNTIL 1991-12-31 ON bse_volume BLOC east

# Retired permanent article IDs may never be reused.
RETIRED 5

# Declared citations: every paragraph ends with one or more ^key references.
SOURCE nato_text "The North Atlantic Treaty" | https://www.nato.int/cps/en/natohq/official_texts_17120.htm | Article 5
SOURCE korea_frus "Foreign Relations of the United States: Korea" | https://history.state.gov/milestones/1945-1952/korean-war | 1950-1953
SOURCE berlin_doc "Berlin Airlift and Wall" | https://history.state.gov/milestones/1953-1960/berlin-crises | 1948-1961
SOURCE usa_study "United States Country Study" | https://www.loc.gov/collections/country-studies/ | 1949-1969
SOURCE sputnik_nasa "Dawn of the Space Age" | https://www.nasa.gov/history/dawn-of-the-space-age/ | October 1957
SOURCE nato_germany "Accession of the Federal Republic of Germany" | https://www.nato.int/cps/en/natohq/declassified_138256.htm | May 1955

ARTICLE 1 country.usa "United States of America"
  SECTION Countries
  TAG USA
  REVISION 1949-01-01
    TEXT In 1949 the United States entered the postwar era as the largest industrial economy and a founding member of the United Nations. ^usa_study
  REVISION 1969-07-20
    TEXT Twenty years later, the Apollo 11 landing marked the culmination of a decade-long space program launched after [[tech.sputnik|Sputnik 1]] orbited Earth. ^usa_study ^sputnik_nasa
    SEE tech.sputnik history.nato
END ARTICLE

ARTICLE 2 history.berlin "Berlin Division and Crisis"
  SECTION History
  TAG DDR
  REVISION 1949-01-01
    TEXT Occupied by four powers after 1945, Berlin became the focal point of early Cold War tension during the 1948-1949 blockade and airlift. ^berlin_doc
  REVISION 1961-08-13
    TEXT On 13 August 1961, East German authorities sealed the border between East and West Berlin, constructing a barrier that divided the city for nearly three decades. ^berlin_doc
    SEE history.nato
END ARTICLE

ARTICLE 3 history.korea "War in Korea"
  SECTION History
  TAG KOR
  REVISION 1950-06-25
    TEXT On 25 June 1950, forces crossed the 38th parallel, prompting a United Nations intervention and drawing international attention to East Asian security. ^korea_frus
    SEE country.usa
END ARTICLE

ARTICLE 4 history.nato "North Atlantic Treaty Organization"
  SECTION History
  TAG USA
  REVISION 1949-04-04
    TEXT Twelve governments signed the North Atlantic Treaty in Washington while the [[history.berlin|Berlin crisis]] continued to unfold. Article 5 treated an attack on one signatory as an attack on all. ^nato_text
    SEE country.usa history.berlin
  REVISION 1951-01-01
    TEXT After the outbreak of [[history.korea|the war in Korea]], the alliance accelerated the creation of an integrated military command in Europe. ^nato_text ^korea_frus
    SEE history.korea history.berlin country.usa
  REVISION 1955-05-09
    TEXT The accession of the Federal Republic of Germany in May 1955 reshaped European defense planning and solidified the alliance along the [[history.berlin|divided German frontier]]. ^nato_text ^nato_germany
    SEE history.korea history.berlin country.usa
END ARTICLE

ARTICLE 6 tech.sputnik "Sputnik 1 and Early Satellites"
  SECTION Technology
  TAG SOV
  REVISION 1957-10-04
    TEXT On 4 October 1957, a Soviet R-7 booster placed the first artificial satellite into orbit, broadcasting a steady radio pulse audible around the globe. ^sputnik_nasa
    SEE country.usa
END ARTICLE

TOUR cold_war history.nato history.berlin history.korea tech.sputnik country.usa
