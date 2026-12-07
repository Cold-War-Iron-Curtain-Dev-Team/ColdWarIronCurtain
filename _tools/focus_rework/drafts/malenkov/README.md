# Malenkov tree draft (alternate history, 1956 to 1988)

The Shatalin line of the Troika: Malenkov from the XX Congress to his death on 14 January 1988. Replaces `SOV_Beria_Malenkov.txt`. Open `malenkov_tree_draft.html`.

Design (from the user): Malenkov reforms the Union through a European union of the eastern states, which becomes one country annexing most of them as union republics; his faction, the technocrats, turns the economy corporatist; after his death the European Socialist Union elects its leader every five years among the eastern leaders.

- Chapter 1 (1956-62): the technocrats, socialist corporatism (branch councils, conglomerates, profit-sharing), agriculture, the bloc in 1956 and the Treaty of Moscow (1958) founding the European Socialist Community.
- Chapter 2 (1962-77): Community institutions, the common market on the real Comecon calendar, the managers' party against the apparatus (October 1964), accession (Bulgaria first, as Zhivkov asked in reality), the West.
- Chapter 3 (1977-88): the Treaty of Union, union republics by referendum, the Union constitution with elections every five years, the Union plan, Malenkov's last years.
- Mechanics: Integration (0-100), Technocrats against the Apparatus (-3 to +3), an accession stage per member.
- Timing: `ORDER` from `../beria/from_drawio/autoorder.py data.py 1956.2.25 1988.1.14`. Nothing was tested in game.

## In game (`malenkov/to_game.py "../../../Cold War Iron Curtain"`)

- Three trees: `SOV_Malenkov_Union` (chapter 1), `SOV_Malenkov_Community` (chapter 2, loaded by `sov_malenkov.1` after the Treaty of Moscow, from 25 Mar 1962), `SOV_Malenkov_ESU` (chapter 3, loaded by `sov_malenkov.2` after the Union Treaty is drafted, from 7 Oct 1977); `SOV_Malenkov_Plans.txt`. Ids `SOV_ml_*`.
- `SOV_Malenkov_Effects.txt`: Integration (`SOV_ml_integration`) and the Technocrats (`SOV_ml_technocrats`).
- Accession: the republic focuses annex BUL, DDR, CZE, HUN and MON when Integration and the country's opinion of the Union pass their thresholds; Poland and Romania are events (`sov_malenkov.13`, `.14`).
- `sov_malenkov.20` (14 Jan 1988) starts the Union presidential election `sov_malenkov.30`, which repeats every 1,825 days; candidates are the leaders of the annexed republics plus a Russian candidate.
- The old `SOV_Beria_Malenkov.txt` stays on disk, no longer reached.
