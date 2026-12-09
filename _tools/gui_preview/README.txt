GUI preview and text-fit check (no third-party modules)

  set HOI4_DIR=<folder that holds hoi4.exe>

What is drawn
  The MKUltra and Warsaw Pact layers each have three pieces of interface:
    - the case files: an open folder (register on the left, a file's sheet on
      the right), interface/USA_MKUltra_GUI.gui and WP_Psychotronics_gui.gui;
    - a folder tab that hangs off the WMD window and opens the folder;
    - a header with bars on the decision category.
  Textures and the typewriter fonts are in interface/CWIC_case_files.gfx; the
  textures are drawn by _tools/assets/case_files/make_case_file_art.ps1.

  python -I -B _tools/gui_preview/lint_fit.py USA_MKUltra_GUI.gui
  python -I -B _tools/gui_preview/lint_fit.py WP_Psychotronics_gui.gui
      Every text box in the window file, against every text its selectors can
      return in any state, measured with the game's own bitmap fonts. Reports
      texts that wrap past their box and characters the font has no glyph for
      (the mod's hoi_16mbs has no en or em dash).

  python -I -B _tools/gui_preview/measure_fields.py <font> <width> <selector or text key> ...
  python -I -B _tools/gui_preview/measure_fields.py --fonts
      Before laying a window out: the most lines each field can need at a width
      in a font. The file sheets were sized from this.

  python -I -B _tools/gui_preview/render_mkultra.py <output folder>
  python -I -B _tools/gui_preview/render_psychotronics.py <output folder>
      Draw the folder (empty and with a file out), the WMD tab and the decision
      header to PNG from the real .gui layout, sprites, fonts, text and
      selectors, for the sample game state written in the script.

  python -I -B _tools/gui_preview/render_finance_markets.py [<output folder>] [--stress]
      The Finance window with the Markets tab (preview) open: parent and child windows
      together, for sample data from the stock market's reference engine. --stress fills
      every field with extreme values and reports what does not fit.

These are previews, not screenshots: effect files, tooltips, hover states and the
engine's exact text metrics are not reproduced, and "orientation" is ignored (a
window is drawn alone, at its own origin). Triggers the evaluator does not know
count as false and are listed at the end of a run.

Real screenshots (drives a running game; Windows PowerShell 5.1)

  hoi4ctl.ps1 is a small remote control for the game window: -Do status | focus |
  run -Text "step|step|...". Steps: click:x,y  drag:x1,y1,x2,y2  key:vk[,count]
  type:text  sleep:ms  cap:path[,scale]  capr:path,x,y,w,h. Input is sent only
  while hoi4 is the foreground window. Coordinates are screen pixels.

  Console-only debug events put the folders into a filled-in state
  (events/CWIC_psych_debug_events.txt): event cwic_psych_debug.1 to .5 as the
  United States, .10 to .15 after "tag SOV". An event fired from the console
  sometimes leaves a blank popup with an "Ok" button; dismiss it before typing
  the next command, because it swallows the Enter key.

Things learned by looking in game or at the files
  - A child scripted GUI (parent_scripted_gui) must be read after its parent,
    and the files in common/scripted_guis are read in name order. Read first, the
    engine logs "Parent window for <gui> is not found" in error.log and draws the
    child as a free window at its own coordinates, always visible. That is why the
    folder tabs live in WMD_Tab_case_files.txt, which sorts after WMD_Tab.txt (1.19.5).
  - A scripted GUI named in a decision category is drawn under the category's
    picture and description, above its decisions (1.19.5).
  - A child window with a plain position and no orientation sits at that offset
    from its parent's top-left corner (1.19.5; dragging the pair was not tried).
  - A progress bar ignores "scale" and is drawn at its sprite size (1.19.5).
  - The mod's hoi_16mbs font draws a missing glyph as "?" (1.19.5).
  - The mod's Bohemiantypewriter fonts have black glyph textures, so they cannot
    be coloured: every colour code prints black. The case files use the game's
    hoi4_typewriter16/22 font files (white glyphs) under their own font names,
    with the colour codes remapped to inks that read on paper.

Typing into the console safely (added December 2026)
  A command typed while the console is closed goes to the game: its letters are
  hotkeys, its space unpauses and its digits set the speed. Put a need: step before
  every type: step. With the console open the face beside its title is at 45,140 on a
  3440x1440 screen: need:45,140,206,162,123,30. pix:x,y prints a pixel, to find the
  values on another screen. A popup that opens while a command is being typed can
  still take the rest of it, so close popups first.

  The need: step only proves the console is open. The map pixel at that place changes
  with the weather and the map mode, so do not use need: to prove the console is closed;
  use pix: and compare it with the open value.

  The clock stall of December 1, 2026 (the clock stopping about 26 hours into a new
  game) is fixed on this branch; the console command "ai" is no longer needed before
  unpausing (see MERGE_ACCEPTANCE.md, the later runs of December 1). An event entered at
  the console is shown to the player in cases where the script would not deliver it, so
  the console cannot prove that a broadcast news event reaches other countries.
