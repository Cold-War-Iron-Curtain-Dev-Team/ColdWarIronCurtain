# Quadrumvirate tree draft (alternate history, 1966 to 1987)

Kruglov, Ryasnoy, Merkulov and Meshyk after Beria's Union, from the team's leaders plan (`Newtrees.drawio`, CWIC USSR folder: Quadrumvirate 1965-1987, then Razlatsky in 1977 or Bakatin in 1987). Open `quadrumvirate_tree_draft.html`.

## The design

- **A Soviet reform and opening**, as under Deng in China, that takes Beria's policies further: kolkhoz contracts after Beria's purchase prices, enterprise autonomy after his economic charters, more special economic zones and a joint ventures law after his zones and Western investment, a looser Union after his Korenizatsiya. Real events outside the Kremlin stay and are answered (the Six-Day War, Prague, Zhenbao, Ostpolitik, SALT, Apollo-Soyuz, the oil shock, Afghanistan, Solidarity, Chernobyl).
- **The Balance of the Four** (proposed): Kruglov (the state), Ryasnoy (security and opening), Merkulov (ideology and the Party), Meshyk (the republics), each starting at 25. At the 1977 Constitution a member above 40 or below 10 breaks the collective and Razlatsky takes power (his tree is not drafted).
- **Reform Strain** (proposed, 0 to 100): fast reform, dual-track prices, Western loans and republic autonomy raise it; the plans and stabilising focuses lower it. At the 1987 Union Congress a crisis economy (the existing `CWIC_is_fiscal_crisis`, `CWIC_is_stagflation`, `CWIC_is_debt_trap`, or Strain above 70) with strong republics (a confederation, republic militias) breaks the Union apart as Yugoslavia did; otherwise Bakatin follows, and the existing Solidarity chain can reach its Round Table.
- **Two objective plans** of the usual shape: the Four Modernisations (1966-77: agriculture, industry, defence, science, the opening) and the Socialist Market Economy (1977-87: prices, energy for export, consumer goods, finance, the coastal cities).
- **Two chapters:** the collective (to the 1977 Constitution) and the second collective (to the 1987 Union Congress). 73 clicked focuses, 34 objectives; the AI's default path is 57 focuses with every dated focus within 35 days.

## Not done or not checked

- No game files. The two meters, the Razlatsky and Bakatin trees and the collapse wars are not built.
- Objective targets are proposals; progress numbers are samples. Nothing was tested in game.

## Draft 2 (7 Dec 2026)

Rebuilt on the mod's own late-Soviet trees (`SOV_Brezhnev`, `SOV_Brezhnev_live`, `SOV_Andropov`, `SOV_Ustinov`, `SOV_Ogarkov`) and the Soviet historical events. Every `was` line names the existing focus a node continues.

- Each member plays a real Politburo part: Kruglov as Kosygin, Ryasnoy as Andropov, Merkulov as Suslov, Meshyk as Shcherbytsky.
- The reforms Brezhnev's tree offers and then tones down (Kosygin, Shchekino, Khudenko, family contracts, cooperative workshops, OGAS) are carried through here.
- Chapter 2 keeps the real calendar: congresses, Andropov's corruption cases, the Law on Labour Collectives, Geneva, Samantha Smith, KAL 007, Chernobyl, Alma-Ata. "The Ailing Collective" is the Chernenko-years parallel.
- Objectives use the Brezhnev tree's real projects (VAZ, KamAZ, Tyumen, BAM, Kursk) and the existing `computerization` variable.
- `ORDER` comes from `../beria/from_drawio/autoorder.py data.py 1966.5.1 1987.12.31`.
