# CWIC World Factbook 98

Open the book beside Latest News on the campaign toolbar. In the checkout, open [World-Factbook.html](World-Factbook.html) directly with a desktop browser. Keep the reader beside its source and asset folders. No web server, embedded browser, plugin or game executable modification is needed. [CWIC-Reference.html](CWIC-Reference.html) remains the original standalone Macintosh stack.

## Reading

- The first computer is Windows 95. Open Settings to try the original Mac OS 8 display or Mac OS 9. The Windows computer is a Packard Bell multimedia PC. Its controls are the oval keys on the MediaSelect bar below the monitor. The OS 9 case uses an 800 × 476 display including the controls beside the central card. The Quadra retains the 696 × 596 monitor and 620 × 476 four-colour screen. Restart repeats startup. A prior campaign's original library bookmark is recognized.
- Desktop opens a working computer desktop. On Windows 95, open World Factbook, World Atlas or Media Library. My Computer opens Settings and Network Neighborhood opens the list of countries. The Recycle Bin is decoration. The Macintosh desktops have Factbook, World Atlas, Media and Preferences. The pictures down the home screen lead to Museum articles. Follow Guided Tours to travel from Washington in April 1949 to the end of the Soviet Union. Each stop links to a player comparison. Switch to the named country's dossier for a different perspective.
- Click a blue article reference to open the comparison window. Drag its upper frame, use the independent history controls and choose Swap or Replace. The link mode in Settings changes the default. Native reading history is six pages per direction. The desktop reader keeps up to 32 entries, favourites, a text search and the scroll position of each article.
- Historical map layers have individual dates. Choose an area in the desktop atlas or use Map directory in CWIC. Coverage includes dependencies. Some geographic entities lack a corresponding game tag. Dossier entries separate editorial histories, CWIC setup files and live campaign data. Scenario claims, file names, flags and starting governments come from the mod. They are not a statement about current national borders or a complete political history. In particular, the GER file is called Germany and its scenario label is International Monetary Fund.
- The local reader has no save connection. Only the in-game Live campaign screen reads the game date, government leader, alliance and country name. The native clipboard, history and preferences use the player country's flags and variables. No event rewards are fired by the Museum viewer.

## Media and reuse

Use the two chapter buttons to play the first or second three-second segment. The native film player uses 36-frame animation strips at 12 fps per chapter, poster frames, optional English description subtitles, replay, and audio-only listening. The sound-effect API lets a started segment finish. A rapid second click can overlap the previous clip. The desktop edition uses VP9 with Opus at 24 fps. Its player supports play, pause, stop, frame stepping, replay, volume, mute, speed, full screen, seeking and chapter jumps. The photo viewer has manual previous and next controls in CWIC and an optional timer offline.

| Recording | Source excerpt | Usage record |
| --- | --- | --- |
| [New Moon](https://commons.wikimedia.org/wiki/File:1957-10-07_New_Moon.ogv) | 00:15–00:21 | Universal Newsreel, public-domain record. Reconstruction of the launch. |
| [The Cuban Crisis](https://commons.wikimedia.org/wiki/File:1962-10-25_The_Cuban_Crisis.ogg) | 00:52.6–00:58.6 | Universal Newsreel, public-domain record. American coverage during the crisis. |
| [The first step](https://commons.wikimedia.org/wiki/File:Apollo_11_Landing_-_first_steps_on_the_moon.ogv) | 00:48.4–00:54.4 | NASA, US government work. Lunar module television transmission. |

[The media ledger](factbook/media.json) records download URLs, source digests, credits, timings and the editorial captions. The startup cues, flag artwork, news images and gameplay references already belong to the CWIC checkout. The country flags are navigational illustrations. Photo credits come from [the Museum picture ledger](../assets/museum_news/pictures.tsv) where matched. Eleven event records have only an internal picture reference. This build makes no new external redistribution claim for existing mod assets.

**Windows 95.** [win95.py](factbook/win95.py) redraws the startup screen and desktop in code. The [font credits](factbook/assets/win95/NOTICE.md) are kept beside the fonts.

**The Packard Bell.** [packard_bell.py](factbook/packard_bell.py) draws the computer and its keys in code. It follows the machine photographed on the cover of the [October 1996 Packard Bell booklet](https://archive.org/details/packard-bell-booklet-1996-page-07). The bar has two rows of keys so it can hold all the controls. The photograph is a reference only and is not in the mod.

**Map licence.** The dated boundaries, derived map artwork and globe use [CShapes 2.0](https://icr.ethz.ch/data/cshapes/). Their [separate attribution and CC BY-NC-SA 4.0 terms](factbook/assets/atlas/NOTICE.md) travel with the source layers and the game artwork. Keep these assets and adaptations noncommercial and under the same terms. Reference screenshots and external recording links are design evidence only and are excluded from the mod.

## Editing and testing

Open [Factbook Studio](World-Factbook.html?studio=1) in a browser. The preview applies edits to existing articles in memory. Save the .ct file explicitly to keep your edits. Adding or removing entries requires a rebuild. Media inspection accepts a local file, shows the trim and poster position and exports editing notes. Loading a file does not package it in CWIC. The source must be reviewed and added to the media ledger first.

The publication dialect lives in [factbook/publication.js](factbook/publication.js) and the book in [world.ct](factbook/world.ct). An ARTICLE starts a record. TEXT appends a paragraph. Inline links use double brackets with a target and optional label. SEE supplies sidebar entries. SOURCE gives an article its citation. MOVIE declares a manifest ID, PLAY links a movie to a page, TOUR orders entries, THEME registers each computer and VISUAL selects a transition and duration in milliseconds.

```text
SOURCE nato|https://www.nato.int/
ARTICLE example.start|History|The Atlantic alliance|1949|nato|USA
TEXT Read about the [[history.nato|founding treaty]].
SEE country.USA country.ENG
```

From this folder, use Node 22 and run the following commands.

```powershell
node factbook/cli.js check factbook/world.ct --target cwic
node factbook/cli.js run factbook/world.ct --click history.nato --click link:country.USA --click os:mac9 --json
node factbook/bundle.js
node --test --test-reporter=spec
node factbook/verify.js
node ship.js --finance-only --check
node study/build.js --check
```

The original motion target and standalone stack format remain available. The publication target uses a separate compiler because the number of possible pairs of open pages already exceeds three million. The game export uses shared eight-page sheets, numeric page identifiers, a binary dispatch tree, named hot regions and a bounded history for each pane. Live strings are evaluated separately. The native build groups both color editions on one set of page textures. Startup frames, case artwork and the classic palette have separate assets.

For a publication rebuild, use Python 3.12 with Pillow, NumPy, DejaVu Sans, DejaVu Serif and DejaVu Sans Mono. The shipped source data already includes the country records, atlas layers and movie excerpts. To refresh the inputs, first run `python factbook/extract.py`. To regenerate the maps from a local CShapes GeoJSON use `python factbook/atlas.py PATH_TO_GEOJSON`. To re-encode from the original files named in films.json use `python factbook/media.py DIRECTORY_OF_MASTERS --bench compression.json` with FFmpeg and ffprobe on PATH. The import option `--import-to preview.webm --start 12 --length 6` accepts a single local file instead of a directory.

```powershell
node factbook/bundle.js
python factbook/art.py
python factbook/render.py
python factbook/native.py
node factbook/verify.js --update
node factbook/verify.js
node --test --test-reporter=spec
```

The receipt update records the current generated resources. Review the diff before accepting a new receipt. Check the layout and article IDs when changing catalogue order. The native numeric page IDs are build-specific. A save carried across a future reordering may point to a different article. The finance-only fixture deliberately skips this package. The optional browser walkthrough uses Playwright, Chromium and FFmpeg. Set CHROME and PLAYWRIGHT_MODULE when they are outside the default search paths. Run `node factbook/capture.js OUTPUT_DIRECTORY` outside the mod assets. It records silent screen video and asserts playback progress independently.

To make a private portable reader from the checkout use `python factbook/portable.py DESTINATION.zip`. Extract it before opening World-Factbook.html. This command includes existing CWIC assets and the corresponding credit records for local review.
