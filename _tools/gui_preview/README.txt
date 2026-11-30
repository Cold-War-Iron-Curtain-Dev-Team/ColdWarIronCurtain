GUI preview and text-fit check (no third-party modules)

  set HOI4_DIR=<folder that holds hoi4.exe>

  python -I -B _tools/gui_preview/lint_fit.py USA_MKUltra_GUI.gui
  python -I -B _tools/gui_preview/lint_fit.py WP_Psychotronics_gui.gui
      Every text box in the window file, against every text its selectors can
      return in any state, measured with the game's own bitmap fonts. Reports
      texts that wrap past their box and characters the font has no glyph for
      (the mod's hoi_16mbs has no en or em dash).

  python -I -B _tools/gui_preview/render_mkultra.py <output folder>
  python -I -B _tools/gui_preview/render_psychotronics.py <output folder>
      Draw the windows to PNG from the real .gui layout, sprites, fonts, text and
      selectors, for the sample game state written in the script.

These are previews, not screenshots: effect files, tooltips, hover states and the
engine's exact text metrics are not reproduced. Triggers the evaluator does not
know count as false and are listed at the end of a run.

Real screenshots (drives a running game; Windows PowerShell 5.1)

  hoi4ctl.ps1 is a small remote control for the game window: -Do status | focus |
  run -Text "step|step|...". Steps: click:x,y  drag:x1,y1,x2,y2  key:vk[,count]
  type:text  sleep:ms  cap:path[,scale]  capr:path,x,y,w,h. Input is sent only
  while hoi4 is the foreground window. Coordinates are screen pixels.

  Console-only debug events put the windows into a filled-in state
  (events/CWIC_psych_debug_events.txt): event cwic_psych_debug.1 to .5 as the
  United States, .10 to .15 after "tag SOV". An event fired from the console
  sometimes leaves a blank popup with an "Ok" button; dismiss it before typing
  the next command, because it swallows the Enter key.

  Checked in game on 1.19.5: a progress bar ignores "scale" and is drawn at its
  sprite size, and the mod's hoi_16mbs font draws a missing glyph as "?".
