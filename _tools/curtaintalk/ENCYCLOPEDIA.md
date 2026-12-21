# CWIC Reference Encyclopedia

[Open the offline reader](CWIC-Reference.html) · [Open HyperCurtain](HyperCurtain.html) · [Edit the stack](examples/encyclopedia.ct)

The book beside News and Intro under the clock opens the CWIC Reference Library during a campaign. The Macintosh is available from both bookmarks, including when Finance is disabled. Read **Factions**, follow **See: Treaties**, then choose **Index** and **Resume: Treaties**. Next advances through all twelve articles and wraps to the first. Reading the encyclopedia has no campaign rewards or costs.

## Power and bookmarks

On first use, the Mac plays CWIC's existing Quadra startup sound and runs an 8.42-second sequence. Restart clears the current country's bookmark and plays it again. Quit, Close and the book button close the monitor and preserve the bookmark. Open it again to go directly to the index. Resume stays disabled until you visit an article.

| Elapsed time | What appears |
| --- | --- |
| 0.00–1.50 s | Black display, then the smiling Macintosh |
| 1.50–2.40 s | Welcome to Mac OS |
| 2.40–5.80 s | Progress bar and twelve extension icons |
| 5.80–7.70 s | Desktop initialization, Finder, selected Reference volume and opening outlines |
| 7.70–8.42 s | Library fade and progress bar |
| From 8.42 s | Interactive index |

The four-color 310 × 238 screen comes from the CurtainTalk stack. The [monitor generator](src/monitor.js) draws the case and controls around a 620 × 476 native display. The artwork is an original interpretation of the startup stages described in [Teach Yourself Macintosh in 24 Hours, 1997, page 5](https://vintageapple.org/macbooks/pdf/Teach_Yourself_Macintosh_in_24_Hours_1997.pdf#page=26). The desktop is part of the opening animation. The book is the interactive application.

The standalone reader uses the same visual sequence, a browser-drawn case, keyboard controls and an in-memory bookmark. The native CWIC host supplies the sound and the saved country state. Browser Restart and reopening a closed offline reader start fresh.

## Where the entries come from

The first edition covers twelve topics. The scope is a selection of CWIC systems and mechanics. The sources below identify the material to revisit when a game system changes.

| Entries | Repository sources |
| --- | --- |
| Campaign starts | [1949](../../Cold%20War%20Iron%20Curtain/common/bookmarks/the_gathering_storm.txt) and [1980](../../Cold%20War%20Iron%20Curtain/common/bookmarks/1980.txt) bookmark definitions |
| Factions, Treaties, Comecon | [Faction system](../../CWIC%20Backup/documentation/Faction_Documentation.md), first section and treaty packages |
| Military doctrine | [Doctrine system](../../CWIC%20Backup/documentation/Doctrine_System.md), tracks and mastery |
| Museum | [Museum documentation](../../CWIC%20Backup/documentation/Museum_Documentation.md), host and world editions |
| Fiscal overview, Taxes and spending, Domestic credit, Inflation, Crisis alerts | [English Economy Guide](../../Cold%20War%20Iron%20Curtain/localisation/english/CWIC_econ_guide_l_english.yml), topics 1–6 and the domestic lending tooltip |
| Stock exchanges | [Market data pack](../stock_market/README.md) and [Finance desk](examples/desk.ct) |

## How to change the reference

Open the encyclopedia in HyperCurtain. Each article inherits `BACKGROUND article`. Change a SET line to revise a single page. Edit the shared field geometry to resize the entire collection. The article's ON ENTER handler updates `lastPage`. The index uses that value to label and route Resume.

To add an article, add its named index button, article card and Resume branch. Update the article count, page numbers, related links and final Next link. Assign the button key a new permanent integer in the `ids` table in [src/encyclopedia.js](src/encyclopedia.js). Preserve the numbers of existing articles and reserve retired numbers. The exporter follows button keys to find the matching article and bookmarked index. It rejects a missing article or a Resume link that leads elsewhere.

Each new article currently adds two interactive states. Twelve articles use 25 states out of 32, one clean index plus an article and a remembered index for each topic. The shipped build adds an immediate route to the same clean index for warm opens, yielding 26 routes. For a larger second edition, split the catalogue into volumes or decouple bookmarks from rendered index variants before expanding the state budget.

### Rebuild and verify

From `_tools/curtaintalk` with Node.js 18 or later, run the following commands.

```sh
node cli.js check examples/encyclopedia.ct --target motion
node build.js
node ship.js
node ship.js --check
node --test
```

The build refreshes the two HTML readers. Shipping generates CWIC's mounted application, effects, triggers, English tooltips, controls and textures, plus the existing Finance resources. The two hand-authored connections are the book in `CWIC_opening_screen.gui` and its click handler in `CWIC_Opening_Screen_scripted_gui.txt`. Change the generator or the stack before regenerating.

The host writes `cwic_encyclopedia_bookmark` on article entry and tracks first use with `cwic_encyclopedia_seen`. Closing clears only the current route. The monitor's visibility follows the route flags, so a Quit inside the stack also hides the case. There is no calendar hook. Old saves initialize on first use. An unknown bookmark opens the clean index. Saves made during a timed route can replay its visuals on load because the engine shows the window again. See [native checks and measurements](CWIC_TESTING.md#cwic-reference-encyclopedia) for the tested campaigns, timings and known limitations.
