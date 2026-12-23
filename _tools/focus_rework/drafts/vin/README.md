# VIN draft (VIN, `VIN_1950s` in `VIN_50s.txt`)

The political half of the Viet Minh tree, built from `VIN_Political_Rework_1949.drawio` (87 nodes). Open `vin_tree_draft.html`. This HTML replaces the drawio as the working copy; the drawio's defects are fixed here, not in the drawio. No game files are changed. Rebuild from `drafts/`: `python sched.py vin && python shape.py vin && python build.py vin`.

## Sources

`common/national_focus/VIN_50s.txt` (238 focuses), `VIN_FORPOL.txt` (shared focus `VIN_Our_Position_in_the_New_Order`), `agent_docs/vin_stalinist_path.md`, the drawio and its annotations ("retain same effects", historical and alt-history notes).

## The design

- **1949 to 1950:** resistance, Diem's manifesto, then Tran Ngoc Danh's letters open six two-way questions: religion (Ho cult or Buddhism), the Left Viet Quoc, the Stalinist coup (support or sideline), Tran Du Chau, the Vua Meo. They merge into the Ho Chi Minh Youth, the Trade Union fork and the intelligentsia, which together open the Second Congress. Tang Tuyet Minh is an event chain from Take the People as Our Foundation, not a focus.
- **1951 to 1953:** as in the drawio, the Second Congress (Lien Viet or multi-partyism, and the Indochinese Union fork) and the Fate of Stalin sit mirrored under the Trade Union; both feed Maintain the Front or Re-found the Party, then the Viet Cach.
- **1953 to 1957:** land reform (Mao's advice or a flexible path) and Nhan Van-Giai Pham side by side, each a 2x2 that merges.
- **1957 to 1960:** both feed The Succession Question (Truong Chinh resigned in 1956; Ho held the post until Le Duan became First Secretary in 1960): a leader from one of three lines (Le Duan historically), whose closing focuses lead to the Third Congress or the Right Path to Democratization.
- **Status of the Dang Ta:** a new dynamic party spirit moved by the forks; proposed values are in the panel under the Stalinist path.
- **Stalinist path:** the 21 political `VIN_STL_` focuses are drawn as they are. The 12 military `VIN_STL_` focuses stay in the military branch. Only one link changes: `VIN_STL_Enforce_Orthodoxy` now opens The Fate of Stalin instead of Reign/Death of Stalin directly.
- **Moved to VIN_FORPOL:** Bamboo Diplomacy, Establish International Ties, Support the Lao Issara and Khmer Issarak; the China fork (VIN_FORPOL's Giant in the North and Red/White Sun own it, the journeys, the General Political Department and the Kuomintang model sit under them); the America branch (Status of Vietnamese-American "Friendship", Deer Team or Wary, Truman or the Socialist Bloc), under Eyes Upon the World.
- **Availability checks instead of long lines:** a node's `av` lists completed focuses it needs; `sched.py` enforces them, the HTML lists them in the tooltip and draws no line. Used for the Second Congress, Multi-Partyism (Truman), Stalin, land reform, the Union, Nhan Van, the Third Congress and the Right Path, and `VIN_STL_Reestablish_VCP`.

## Checks

`sched.py vin`: 51 focuses on the historical path, every dated focus within 35 days, ending 30 Sep 1960 (92 days of slack). `shape.py vin`: Party and State and Foreign Policy pass; the Stalinist path is exempt because it is unchanged.

## Open

- Dang Ta values, all new events and the costs (25 days by default) are proposals.
- The drawio gives Hoang Quoc Viet no partner; this draft adds "Empower the Trade Union Cadres" so the class line is a choice.
