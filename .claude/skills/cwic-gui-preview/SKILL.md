---
name: cwic-gui-preview
description: Check text fit and render PNG previews of CWIC scripted GUI windows without launching HOI4.
argument-hint: "[window or .gui file] [optional name filter]"
---

# Preview CWIC interface work

Window and optional filter: $ARGUMENTS

If no window is specified, use the one under discussion or ask which to preview.

The tools are in `_tools/gui_preview/`. They read the real layout, sprites, fonts and English text. They are previews, not the game.

## Set up

Set `HOI4_DIR` to the Hearts of Iron IV install folder. Without it the tools assume the default Steam path on drive C, and vanilla sprites and fonts go missing.

```bash
export HOI4_DIR="<game folder>"
```

Before editing, check `.cwicformatignore`. Several windows (Geneva Conference, Burma struggle, Presidium inlays) are generated; change their generator instead. Feature READMEs name the generators for banking, the stock market, venture capital and mercenaries.

## 1. Measure the text

```bash
python -B _tools/gui_preview/lint_fit.py <file>.gui [name-filter-regex]
```

Give the file name only, not its path. It tests each text box against every text its selectors can show. Run it first; it takes seconds.

If text does not fit, try in this order: shorten the text, widen the box within its panel, then use a smaller font already used in that window.

## 2. Render

Use the feature's script if there is one. Send output to a temporary folder, not the repository.

| Window | Command |
|---|---|
| Stock market, venture capital | `python -B _tools/gui_preview/render_stock_screen.py "<out>" [--bookmark 1949] [--venture-only]` |
| Mercenaries | `python -B _tools/gui_preview/render_mercenaries.py "<out>" [name ...]` |
| Black operations files | `python -B _tools/gui_preview/render_blackops_files.py "<out>"` |
| MKUltra | `python -B _tools/gui_preview/render_mkultra.py "<out>" [name ...]` |
| Psychotronics | `python -B _tools/gui_preview/render_psychotronics.py "<out>"` |
| US Congress (needs the Pillow package) | `python -B _tools/check_us_congress_gui.py --game-dir "<game folder>" --preview-dir "<out>"` |

For any other window, write a short script in the temporary folder that imports `guirender`, modelled on `render_psychotronics.py`. Commit it only if the user wants to keep it.

Open the PNGs and look at them. Render the awkward states too: empty lists, longest names, largest numbers, every tab. Read the printed report: unknown triggers count as false, so a missing element may be a limit of the preview and not a bug.

## 3. Check the wiring

- Every `spriteType` and texture exists, with matching letter case.
- Element names in the `.gui` file match the `scripted_guis` triggers and effects, such as `<button>_click`.
- Each window has a way to close.

Run `python _tools/case_check/case_check.py` after adding textures.

## What a preview cannot show

Clicks, effects, tooltips, hover states, animation, live refresh, exact font metrics, and other resolutions or UI scales. List what still needs a look in game.

## Controlling a running game

`_tools/gui_preview/hoi4ctl.ps1` can capture and click in a running game. It takes over the user's mouse, keyboard and foreground window, and captures cover the whole primary screen. Use it only when the user asks you to drive the game in this session. Start with `-Do status`, and pass `-GamePid` if more than one game is running. Never start or close the game without being asked.
