# Troika tree draft (historical, 1953 to 1956)

The historical succession from Stalin's death to the XX Congress, as its own tree. Replaces the 73 shared focuses of `SOV_Troika.txt`. Open `troika_tree_draft.html`.

- Beria is arrested on 26 June 1953 and tried; his own takeover is decided at Stalin's death, so the old pro-Beria path is gone.
- Khrushchev's camp and Malenkov's camp run side by side, with the old guard as swing votes; the Presidium seats decide the January 1955 plenum.
- The Pospelov or Shatalin commission leads to the Stalin tree's XX Congress focus, which loads SOV_Khruschev or the new Malenkov tree.
- Only the decisive dates are floors (Beria's arrest, the September Plenum, the agricultural debate, Malenkov's resignation, the commissions); the rest of 1953-56 history fires as events, as the swarm guide asks.
- Timing: `ORDER` from `../beria/from_drawio/autoorder.py data.py 1953.3.5 1956.2.14`. Not in game yet: coding it replaces `SOV_Troika.txt`, whose focus ids are referenced by the AI strategy plans and `common/decisions/SOV.txt`.

## In game (`troika/to_game.py "../../../Cold War Iron Curtain"`)

- `SOV_Troika_Tree.txt` (tree `SOV_Troika_Tree`, ids `SOV_tk_*`) and `SOV_Troika_Plans.txt`; loaded by `soviet_leader_change.1` (Troika option), which also creates Malenkov as leader and copies the Presidium seat count (`SOV_tk_init`).
- `SOV_Troika_Effects.txt`: seats per faction (`SOV_tk_khr`, `SOV_tk_mal`, `SOV_tk_ber`).
- `events/SOV_Troika_Tree.txt`: the six courtships of the swing votes, the June uprising, the January 1955 plenum (`sov_troika.10`, options gated by the seat count) and the XX Congress (`sov_troika.20`, 14 Feb 1956), which loads `SOV_Khruschev` (Pospelov) or `SOV_Malenkov_Union` (Shatalin). Reuses `SOV_STL.*` and `Beria_Arriest.1`.
- The old `SOV_Troika.txt` stays on disk, no longer reached; its focus ids are still referenced by AI plans and `common/decisions/SOV.txt`, so it was not deleted.
