# Play-test script: the Cultural and Technological Museum

What to do in the game, in order, and what should happen. It covers the open gates in
`_tools/intelligence/MUSEUM_ACCEPTANCE.md`. Nothing here has been run in the game unless that
record says so.

Sections 2 and 3 come from `mkultra-dev`'s `MKUltra_Playtest_Script.md` (its sections 5 and 8),
where the museum was built. Rows for the exhibits added since then are marked.

## Before you start

- **Playset:** Cold War Iron Curtain alone. Launch with `-debug_mode` so the console (the key
  left of 1) is available.
- **Save:** use a throwaway game.
- **Logs:** after each section, copy `logs/error.log` and `logs/game.log` from the game's user
  folder before launching again; the next launch overwrites them.
- **What counts as a finding:** any line in `error.log` that contains `museum`,
  `cwic_startup`, `cwic_windows_95` or `utf-8-bom`.
- **After editing text,** enter `reload loc` at the console (it answers "loc reloaded!") and
  enter the event again; there is no need to restart.
- **To hear a cue,** pause the game's music first in the music controller (the note button at
  the top right).

## 1. Load (gate 1)

| Step | Expected |
| --- | --- |
| Start a new game on each bookmark in turn (1949 and 1980; there are no others) as the United States, on `development-branch` with this branch merged | Reaches the map paused. No hit in `error.log` for the words above. (Seen on both on 1 December 2026 while the museum was on `mkultra-dev`; the 1980 bookmark seen on this branch on 2 December 2026) |
| Open the music player | The museum radio station is listed with its three tracks |

## 2. The computer exhibits (gate 2)

As the United States:

| Console | Expected |
| --- | --- |
| `event cwic_museum.52` | Windows 95, as a newspaper page. The startup sound plays once; the picture stands in the tall slot beside the text |
| `event cwic_museum.152` | The world report |
| `event cwic_museum.50` | The Macintosh. Its chime plays once (under a second long) |
| `event cwic_museum.150` | The news event. No second chime for a country that already heard it |
| `event cwic_museum.51` | The Macintosh Quadra 840AV. Its chime plays once (about two seconds) |
| `event cwic_museum.151` | The news event. No second chime for a country that already heard it |
| `event cwic_museum.53` | Windows 98. Its sound plays once (about seven seconds) |
| `event cwic_museum.153` | The news event. No second sound for a country that already heard it |

On a normal run the four should appear on 24 January 1984, 29 July 1993, 24 August 1995 and
25 June 1998.

## 3. Every exhibit at the console (gates 3 and 4)

Exhibits arrive by themselves on their historical day, each as a newspaper page for its host;
none opens in the telegram window. To see one at once, play its host country and enter:

- `event cwic_museum.N` for the exhibit;
- `event cwic_museum.1NN` for its world report.

On 1 December a report entered at the console appeared for the tester even though the script
was not delivering it to other countries. So the console cannot show whether a world report
reaches them. For that, play a country that is not a host and let the day come (section 4).

| As | Console | Look for |
| --- | --- | --- |
| United States | `event cwic_museum.50`, `.51`, `.52`, `.53` | The four computer exhibits of section 2 |
| United States | `event cwic_museum.54` then `.154` | Steve Jobs leaves Apple (1985): the Macintosh Quadra AV crash chime plays once, about a second and a quarter (added 1 December 2026) |
| United States | `event cwic_museum.55`, `.57`, `.59` | System 7, Mac OS 8 and Mac OS 9 (added 1 December 2026) |
| United States | `event cwic_museum.56` then `.156`, then `.58` | Apple buys NeXT and Jobs comes back (1996), then becomes interim chief executive (1997) (added 1 December 2026) |
| United States | `event cwic_museum.8`, then `event cwic_museum.9` and `.109` | Atari's dumped stock (1983) gives the one-year spirit "The Home Video Game Slump"; Warner's sale of Atari (1984) removes it if it is still running (added 2 December 2026) |
| United States | `event cwic_museum.7` then `.107` | Google incorporated in California (4 September 1998); PageRank spirit & tech bonuses |
| United States | `event cwic_museum.11` then `.111` | DOOM. Text fits its window; the news text reads as an agency report |
| United States | `event cwic_museum.17` | Myst: its cue plays once |
| United States | `event cwic_museum.13` | Fallout: the first two lines of the opening narration play once, about three seconds (heard on 1 December 2026) |
| United States | `event cwic_museum.60` then `.160` | The Amiga 1000 at Lincoln Center |
| Canada (`tag CAN`) | `event cwic_museum.14` | Baldur's Gate: its cue plays once |
| Canada | `event cwic_museum.70`, `.71`, `.72`, `.73` | Matrox and ATI in the 1990s; each gives one research bonus |
| United Kingdom (`tag ENG`) | `event cwic_museum.24` then `.124` | George Harrison: no sound at all |
| United Kingdom | `event cwic_museum.61` | Amstrad buys Sinclair |
| Japan (`tag JAP`) | `event cwic_museum.30` | Dragon Quest III: the spirit lasts 7 days; the text marks the 35% as satire |
| Japan | `event cwic_museum.62`, `.63` | Super Mario Bros. and the Game Boy |
| Japan | `event cwic_museum.80` | Clock Tower on the Super Famicom (Japan only, no world report) |
| Japan | `event cwic_museum.81`, `.82`, `.83`, `.84`, `.86`, `.87`, `.88` | Famicom Disk System, Mega Drive, Super Famicom, Saturn, Nintendo 64, Dreamcast, PlayStation; each builds an office park in Keihanshin (Nintendo) or the Tokyo Metropolitan Area (Sega, Sony). Reports `.183`, `.184`, `.186`, `.187`, `.188` (added 2 December 2026) |
| Japan | `event cwic_museum.85` | Gundam Wing on TV Asahi: the one-year spirit "Gundam Wing on Television" (added 2 December 2026) |
| Japan | `event cwic_museum.93` then `.193`, then `.95` | The first MSX computer (Mitsubishi, 1983) and NEC's PC Engine (1987): each builds an office park in the Tokyo Metropolitan Area and gives one research bonus (computing, consumer electronics). Report `.193` (added 2 December 2026) |
| Japan | `event cwic_museum.96` then `.196` | Street Fighter II (Capcom, 1991): an office park in Keihanshin and one software research bonus. Report `.196` (added 2 December 2026) |
| Japan | `event cwic_museum.94`, `.98`, `.97` | Nausicaa (1984), Akira (1988) and Sailor Moon (1992): the spirits "Nausicaa in the Cinemas" (180 days), "Akira in the Cinemas" (180 days) and "Sailor Moon on Television" (one year). No world reports (added 2 December 2026) |
| Japan | `event cwic_museum.99` then `.199`, then `.74` and `.174` | Sony's MiniDisc (1992) and PlayStation 2 (2000): each builds an office park in the Tokyo Metropolitan Area and gives one research bonus (consumer electronics, computer hardware) (added 2 December 2026) |
| Japan | `event cwic_museum.76` then `.176` | The asteroid probe Hayabusa (2003): an office park in the Tokyo Metropolitan Area and one electronics research bonus. It fires late in the museum's span (9 May 2003; the pulse stops after July 2003) (added 2 December 2026) |
| Japan | `event cwic_museum.75` then `.175` | Spirited Away (2001): the 180-day spirit "Spirited Away in the Cinemas"; a world report (added 2 December 2026) |
| Japan | `event cwic_museum.77` | Pocket Monsters Red and Green (1996): an office park in Keihanshin (Nintendo) and one software research bonus; no world report (added 2 December 2026) |
| Japan | `event cwic_museum.78`, then `.68` | The Tamagotchi (1996) and i-mode (1999): each builds an office park in the Tokyo Metropolitan Area and gives one research bonus (consumer electronics, internet); no world reports (added 2 December 2026) |
| Japan | `event cwic_museum.79` then `.179` | Toyota's Prius (1997): an office park in Chuo-Tokai (state 532) and one electronics research bonus (added 2 December 2026) |
| Japan | `event cwic_museum.69` then `.169` | Sony's AIBO (1999): an office park in the Tokyo Metropolitan Area and one computing research bonus (added 2 December 2026) |
| Japan | `event cwic_museum.200` then `.300` | Saru Getchu, sold abroad as Ape Escape (1999): an office park in the Tokyo Metropolitan Area and one software research bonus. The first exhibit of the block from 200, whose reports are N+100 (added 2 December 2026) |
| Japan | `event cwic_museum.201`, then `.202` | Konami's Metal Gear (MSX2, 1987) and Metal Gear 2: Solid Snake (1990): each builds an office park in Keihanshin (Konami's Kobe) and gives one software research bonus, and each plays its own recording once, about 17 seconds. No world reports (added 2 December 2026) |
| Japan | `event cwic_museum.203` then `.303` | Konami's Metal Gear Solid (1998): an office park in the Tokyo Metropolitan Area and one software research bonus. Its closing song, "The Best Is Yet to Come", plays once, about 45 seconds; the report `.303` stays silent for Japan, which has heard it (added 2 December 2026) |
| Germany or any non-host (`tag WGR`) | `event cwic_museum.303` | The report plays the Metal Gear Solid song to a player who has not heard it |
| Japan | `event cwic_museum.209` then `.309` | Nintendo's The Legend of Zelda: Ocarina of Time (21 November 1998): an office park in Keihanshin and one software research bonus. The recording plays once, about 25 seconds; the report `.309` stays silent for Japan, which has heard it. The report is the 23 November American release. The picture is the Nintendo 64 card (added 5 December 2026) |
| Germany or any non-host (`tag WGR`) | `event cwic_museum.309` | The report plays the Ocarina recording to a player who has not heard it |
| Japan | `event cwic_museum.36` then `.136` | Evangelion premieres on TV Tokyo (1995): its opening song, "A Cruel Angel's Thesis", plays once, about 31 seconds; the report `.136` stays silent for Japan, which has heard it (cue added 2 December 2026) |
| Germany or any non-host (`tag WGR`) | `event cwic_museum.136` | The report plays the Evangelion song to a player who has not heard it |
| Poland (`tag POL`) | `event cwic_museum.204` | CD Projekt is set up in Warsaw (1994): an office park in Warszawskie (state 10) and one software research bonus; no world report. Poland is a new host (added 2 December 2026) |
| Sweden (`tag SWE`) | `event cwic_museum.205` | Target Games' computer game division trades as Paradox Entertainment (2000): an office park in Stockholm (state 141) and one software research bonus; no world report. Sweden is a new host (added 2 December 2026) |
| Finland (`tag FIN`) | `event cwic_museum.206`, `.207`, `.208` | The Finnish demo scene: the first Assembly party in Kauniainen (1992) and Future Crew's Second Reality (1993) each give one research bonus (computing, software); the founding of Remedy in Espoo (1995) builds an office park in Uusimaa (state 111) and gives one software research bonus. No world reports (added 2 December 2026) |
| Finland (`tag FIN`) | `event cwic_museum.64` then `.164` | Torvalds's announcement; Finland is a museum host |
| Germany (`tag WGR`) | `event cwic_museum.65`, `.66` | The .mp3 extension and the Btx hack |
| Germany | `event cwic_museum.91` | The first Love Parade (1989): stability; no world report (added 2 December 2026) |
| France (`tag FRA`) | `event cwic_museum.67` | Another World |
| France | `event cwic_museum.92` | Alone in the Dark (1992): an office park in Rhone-Alpes (added 2 December 2026) |
| Soviet Union (`tag SOV`) | `event cwic_museum.89` | Tetris on the Elektronika 60 (1984): one software research bonus; the Tetris recording plays once, about 17 seconds; no world report (added 2 December 2026) |
| Soviet Union | `event cwic_museum.90` then `.190` | Elorg signs the Tetris console rights to Nintendo (1989): an office park in Moskva, and the Tetris recording again. The report `.190` stays silent for the Soviet Union, which has heard it (added 2 December 2026) |
| Germany or any non-host (`tag WGR`) | `event cwic_museum.190` | The report plays the Tetris recording to a player who has not heard it |

**Economic effects.** The exhibits added from the evening of 1 December (8, 9, 54-59,
81-92, 93-99, 74-79, 68-69 and from 200) carry an economic effect. The exceptions are Tetris (89), which gives a research bonus,
and the Love Parade (91), which gives stability. The effect is one of:

- **An office park**, with an extra building slot, in the maker's home state:
  - Apple and Atari: San Francisco Bay, state 378;
  - Nintendo, Capcom, and Konami before 1993 (Metal Gear, Metal Gear 2): Keihanshin, 1608;
  - Sega, Sony, Mitsubishi (the MSX), NEC, Bandai, NTT DoCoMo, Konami from 1993 (Metal Gear
    Solid) and the space institute ISAS (Hayabusa): Tokyo Metropolitan Area, 282;
  - Toyota: Chuo-Tokai, 532;
  - CD Projekt: Warszawskie (Warsaw), 10;
  - Paradox Entertainment: Stockholm, 141;
  - Remedy: Uusimaa (Espoo), 111;
  - another core state if that one is not owned and controlled.

  Check that the building appears in the state.
- **Or a timed spirit** for a slump, a recovery, a film or a television series. Check that it
  appears among the national spirits.

**On a normal run,** note the day each exhibit appears and compare it with the dated comment
above its event in `events/CWIC_Museum_events.txt`.

## 4. Letting time run (gate 3)

**The clock stall.** `development-branch` stops the clock about 26 hours into every new game,
and `error.log` fills with `AI tried to post an invalid command: deploy_air_wing_command`. From
then on the console no longer runs commands. The cause is outside the museum (see the record).
The fix, one line on six units in `common/units/air.txt`, reached `development-branch` on
2 December 2026 (f9749b3c99) but has not yet been seen in the game. On a copy without it, do one
of these:

- enter the console command `ai` before the first day ends (it answers "AI is now OFF");
- add the fix to the test copy.

**When an exhibit arrives.** An exhibit is due a few hours after midnight on the day in the
comment above its event. Seen on 1 December from a start on 28 December 1983:

- the Macintosh arrived on 24 January 1984 for the United States, once;
- its world report reached the Soviet Union on 26 January, once. The Soviet Union was not a host
  then; it became one on 2 December.

For any other exhibit, note the day and the hour.

**What to look for on a world report.** Play a country that is not a host and let the
exhibit's day pass. Italy will do: the hosts are USA, CAN, ENG, WGR, FRA, JAP, FIN, SOV, POL and SWE.

- The report should appear two days later, once.
- A country that had the exhibit should never get the report.

**What every page should look like.**

- **Picture:** a photograph in the tall picture slot, with a caption and a credit under it.
- **Text:** the text beside it must be readable from its first word to its last, with the
  option below.
- **Headline:** it must sit between the two boxes of the masthead ("Local Weather" on the left,
  "International Edition" on the right) without touching either. Until 1 December 2026 most
  museum headlines ran over them.
