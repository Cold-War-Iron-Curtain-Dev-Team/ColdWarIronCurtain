Tech tree folder tab icons - brief for the artist

Already filled with icons that exist in the mod (see ICONS in make_tab_group_art.py);
they can stay or be replaced. None are missing.
Icon colours follow the group: green land, blue navy, red air, yellow industry, purple rocketry/WMD
(GROUP_COLOUR in the script).

Files to deliver (one per tab), into Cold War Iron Curtain/gfx/interface/techtree/:
  cwic_tab_infantry, cwic_tab_support, cwic_tab_artillery, cwic_tab_armour,
  cwic_tab_armour_modules (tank guns & modules), cwic_tab_naval, cwic_tab_naval_modules,
  cwic_tab_light_air, cwic_tab_heavy_air, cwic_tab_helicopter, cwic_tab_industry,
  cwic_tab_electronics (computers), cwic_tab_rocket, cwic_tab_wmd   (.dds)

Format: 146 x 49 px, two frames side by side, 73 x 49 each.
  frame 1 (left)  = selected tab  (teal fill)
  frame 2 (right) = idle tab
Start from cwic_tab_blank.png and draw the same icon on both frames.
Keep the icon inside the magenta box in cwic_tab_template_4x.png (8 px margin).

Style: same as the top bar buttons (gfx/interface/topbar/toolbar/*.dds):
line art, about 1 px lines, with a soft glow, in the group's colour.

Optional group header tiles (first tile of each group, not clickable), 73 x 49, one frame:
  cwic_tab_group_army, _navy, _air, _civilian, _special
They are labels, not buttons: no slot, just the emblem on the panel with a group-colour bar
on the left and a divider on the right. Keep that look so they are not mistaken for tabs.

Do not re-run make_tab_group_art.py after hand-made icons are in: it overwrites these files
(or remove those tabs from TABS in the script first).
