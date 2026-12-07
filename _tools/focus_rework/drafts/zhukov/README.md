# Zhukov tree draft (alternate history, 1959 to 1974)

Zhukov's coup against Beria at the XXI Congress (27 January 1959) to his death on 18 June 1974. Open `zhukov_tree_draft.html`.

Sources: the leaders plan `Newtrees.drawio` (Zhukov 1958-61: Temporary Isolation, purge Beriaites, prepare party elections; then Zhukov elected 1961-74, or a neo-Stalinist coup with Polina Zhemchuzhina), the Beria outline's coup rule, `events/SOV_Zhukov_Events.txt` (SOV_ZKH.1-5, written but never called), and parallels from SOV_Khruschev, SOV_Khruschev_extended, SOV_Brezhnev, SOV_50s_Military.

- Chapter 1, the military government (1959-61): purge the Beriaites, Zhukov's real 1955-57 army positions, the outline's revert focuses, party elections, temporary isolation abroad. Ends at the XXII Congress with SOV_ZKH.1.
- The Four Forces carry over from Beria's tree; a new Old Guard meter (0-3) decides the vote: 3, or 2 with the Party irritated, elects Zhemchuzhina.
- Chapter 2, Zhukov's Union (1961-74): power projection, the restored Chinese alliance, détente only when it pays; ends with SOV_ZKH.3 (Ustinov or Andropov).
- Two objective plans: Restore Soviet Power Projection (the leaders plan's goal) and the Seven-Year and Eighth Plans.
- Timing: `ORDER` from `../beria/from_drawio/autoorder.py data.py 1959.3.3 1974.6.18`. Also passes if the coup comes at the earlier 1956 check.

Replaces the four-focus `SOV_Zhukov_Coup.txt` once validated. Nothing was tested in game.

## In game (`zhukov/to_game.py "../../../Cold War Iron Curtain"`)

- `SOV_Zhukov_Coup.txt` (chapter 1, loaded by `sov_beria.2`, which now also calls `SOV_zh_init`), `SOV_Zhukov_Union.txt` (chapter 2, loaded by `SOV_ZKH.1`), `SOV_Zhukov_Plans.txt` (the two plans, shared). Focus ids `SOV_zh_<draft id>`.
- `SOV_Zhukov_Effects.txt` / `SOV_Zhukov_Triggers.txt`: the Old Guard meter and `SOV_zh_old_guard_wins`.
- `events/SOV_Zhukov.txt`: six choice events (Molotov question, Berlin Wall, Novocherkassk, Ivan Denisovich, Sinyavsky-Daniel, test ban) and `sov_zhukov.20`, which fires `SOV_ZKH.3` on 18 June 1974.
- `events/SOV_Zhukov_Events.txt` (hand-edited): `SOV_ZKH.1` options gated by the Old Guard and loading chapter 2; `SOV_ZKH.3` AI weights follow the groomed heir. Localisation for `SOV_ZKH.*` lives in `SOV_Zhukov_l_english.yml`.
- `beria/to_game.py` no longer writes `SOV_Zhukov_Coup.txt`.
- Lint: only the vanilla keywords the lint cannot see without a vanilla install.
