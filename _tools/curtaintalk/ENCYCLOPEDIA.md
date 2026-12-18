# CWIC Reference Encyclopedia

[Open the offline reader](CWIC-Reference.html) · [Open HyperCurtain](HyperCurtain.html) · [Edit the stack](examples/encyclopedia.ct)

The first CurtainTalk demonstration is a player reference for Cold War Iron Curtain. It runs inside an original four-color Mac OS 8–style desktop, with a 310 × 238 display, a striped window title, an open-book icon and a 720 ms startup. All screen graphics come from CurtainTalk commands. The standalone HTML adds a monitor bezel, keyboard controls and a Restart button. It works offline.

Choose **Factions**, follow **See: Treaties**, return to **Index**, then use **Resume: Treaties**. Every article also links to the next page. One automatic bookmark remembers the last article during the current run. Restart clears it. Reading an entry cannot trigger a campaign event, change an idea or award a bonus.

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

To add an article, add a named index button, article card and Resume branch. Adjust numbering, related links and the final Next link. Recheck the layout and reachable states. The current 12 articles yield 25 interactive states, one initial index, twelve reading pages and twelve remembered index variants.

Run `node build.js` after changing the source example or reader template. It regenerates both HTML files. Run `node cli.js check examples/encyclopedia.ct --target motion` to exercise the native package compiler in memory. The [language guide](LANGUAGE.md) lists the export commands. The standalone terminal has no dependency on a running campaign. Generated packages still require separate in-game validation.
