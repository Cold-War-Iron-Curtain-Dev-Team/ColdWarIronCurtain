# Democratic Republic of Burma, part 2 draft (`BCP_DRB2`)

Follows `BCP_DRB` (12 focuses moved out of `BCP_60s`, revealed as shared focuses by `BCP_open_drb` on any BCP victory or when an NUF Burma founds the Democratic Republic). Open `bcpdrb2_tree_draft.html`. No game files are changed. Rebuild from `drafts/`: `python sched.py bcpdrb2 && python shape.py bcpdrb2 && python build.py bcpdrb2`.

## Entry

Loaded when `BCP_60s_Commence_Industrial_Rehabilitation` (BCP_DRB's last focus) completes. The hook goes on that focus when the tree is built, not in this draft.

## The design

27 focuses, all off-history (`alt=1`). Date floors only where a focus answers an outside event the mod does not fire.

- **The Party-State** (8): the Second Party Congress, a Party Constitution, purge or rehabilitate the Red Flag remnant, a Central Planning Commission, mass organisations, the succession (Ba Thein Tin or a collective leadership).
- **The Economy** (6): the Second Plan (needs the Planning Commission), teak and rice for export, the Irrawaddy dams, communes or cooperatives, Tenasserim tin.
- **The Nationalities** (5): the Shan and Kachin question and Karen integration, then autonomous regions or a unitary state; the Arakan frontier.
- **Abroad** (8): the Sino-Soviet choice (Beijing needs `beijing_pact`; Moscow; a neutral line), the Indochina war (VIN, LAO), Thailand's insurgency (TTM), India and Bangladesh (after Dec 1971), a seat at the United Nations (after Resolution 2758, Oct 1971).

Rewards name only existing levers: political power, stability, policy steps, opinion, the sphere and autonomy effects used in `BCP_DRB`.

## Checks

`sched.py bcpdrb2`: no historical path (every focus off-history). `shape.py bcpdrb2`: all four branches pass.

## Open

- Approve the HTML before the tree is built.
