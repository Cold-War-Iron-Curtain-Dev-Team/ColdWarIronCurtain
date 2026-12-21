# Private Military Affairs

The entry point is **Decisions → Private Military Affairs → Open the military contracting office**. The menu opens from either bookmark. The default rule enables the international market. Historical mode keeps dated outfits and the explicit Kahle Brigade route. Disabled leaves existing national formations alone.

## First contract

1. A government can hire without founding a company. Open **World market**, choose an assignment and press **Hire independent**, **Post tender** or **Invite sponsor**. An independent must be free and eligible. Invitations reserve the job for one sponsor.
2. To manage a company, choose a name, charter, director, emblem and headquarters state. The national cost is 25 political power and $25M. The company receives $20M. Its initial roster includes six specialists and two squads. The selected director adds two points to the corresponding department in roster order.
3. Open **Contracts**. Select a squad, officer and serviceable lot. For a second specialist, select their file, press **Attach specialist**, then select a different officer to lead. **Find eligible job** checks availability with the current selection. Signing checks the employer and offer number again. Outstanding employer orders can be canceled under **Deployments**.
4. After a tour, check **Archives** and **Personnel**. Wounded staff recover over time. Missing or captured staff can be returned for a fee. Locked assignments survive automatic placement. A specialist in the field stops contributing at headquarters.
5. For domestic work, select your own sponsored company in **World market**, invite it and sign the offer under **Contracts**. The sponsor pays the normal fee. Domestic victories earn experience but do not advance foreign wins or standing.

The state must own and control the headquarters. Occupation suspends development and new deployments. Relocation takes 30 days and costs $5M. The evacuation event can move the compound to the capital on credit. Both construction lanes unlock through the command building. Level III command opens the second lane. Promotion also needs standing, foreign successes, combat staff and $10M on hand.

### Accounts and risk

Company balances and offers use millions. National cash uses billions and passes through `cwic_change_money`. With the economy disabled, national transfers use one political power per million. Subsidies cost $10M. A $5M dividend requires a $10M balance and costs six loyalty. Monthly arrears, resignations and exposure are distinct. At less than 40 loyalty the sponsor gets a warning. Below 20 after the grace period, available veterans may leave and register a rival. The registry admits up to 48 such rivals.

The client holds one pending or active order. Each sponsor has one to four concurrent slots. An open offer expires after 30 days. A quarter of the quoted fee, rounded to whole millions, is due at mobilization. Field tours pay additional installments at 120 and 60 days remaining. Completion transfers all remaining money, partial success pays half of the outstanding amount, failure and recall return the unearned balance. Renewal prepays a new term and settles the previous one. Closing is idempotent.

The company roster models individuals and readiness. Ordinary arms are pooled. Vehicle lots have individual callsigns, service records, repairs and write-offs. **Transfer rifles** consumes 100 units of `infantry_equipment_1`. A contract formation is a separate locked client template. Its supply and reinforcement use normal engine behavior. The reported battalion count uses the company's dedicated subunit type. Individual injury, equipment damage and squad-strength changes are estimates.

Discreet orders pay $3M more and require 20 standing. Covert assignments require 30 standing, Black Operations services and a 40% sponsor network in the client. Network access is read through the existing espionage API. A public assignment remains possible without espionage. An international volunteer charter checks ideology or alliance. Level III is required to supply a field formation.

### Development

Five standard programs grant internal improvements. Six prototypes require level V, a development lab, ten engineering points and a relevant technology. Each has one qualifying assignment. A failed trial creates rework, partial success leaves the trial open and success unlocks disposition. Retention gives the company benefit. Licensing spends the design on one national 25% research bonus. Commercialization pays $50M. No path grants national technology or bypasses the national special-project system.

## Content author API

Use country scope. Inputs are temporary variables set immediately before the call. Roster, fleet, squad and report offsets start at zero. Catalog IDs start at one. Never remove a row from the personnel or equipment history. Never change a client's selected job, fee, grade or escrow once posted.

| Interface | Scope and inputs |
|---|---|
| `cwic_merc_setup` | Initialize a country once. It does not purchase a charter. |
| `cwic_merc_establish_company` | Sponsor. Uses the selected founding papers or defaults and charges the normal cost if eligible. |
| `cwic_merc_unlock_company` | Set `cm_unlock` to 4–8. This explicitly overrides the availability date. Client restrictions still apply. |
| `cwic_merc_add_specialist` | Sponsor. Set `cm_expert` to 1–6 for combat, engineering, intelligence, medicine, logistics or administration. The ordinary hiring interface separately enforces payment and recruitment source. |
| `cwic_merc_add_experience` | Set `cm_delta` to the signed amount. Applies to the selected squad. |
| `cwic_merc_change_loyalty`, `cwic_merc_change_reputation` | Set `cm_delta` to the signed point change. Values are clamped to 0–100. |
| `cwic_merc_change_funds` | Set `cm_delta` in millions. A company award does not implicitly deduct from a government. |
| `cwic_merc_add_equipment` | Set `cm_type` to 1–11 and `cm_delta` to a positive integer quantity. This is an award. Charge a separate source before making a transfer. |
| `cwic_merc_offer_contract` | Client. Set `cm_order` to 1–12 and `cm_package` to 1–4. Omit both to use the current selection. National funds are reserved on success. |
| `cwic_merc_start_contract` | Sponsor. Sign the current board selection with the current squad, officer, optional specialist and equipment. The preview must have been populated by `cwic_merc_read_offer`. |
| `cwic_merc_end_contract` | Client. Cancel its pending or active order. Returns reserved assets and unearned funds. |
| `cwic_merc_has_company`, `cwic_merc_has_active_contract` | Country checks. The latter includes either side of an active contract. |
| `cwic_merc_company_available`, `cwic_merc_can_afford_contract` | Client checks for the selected independent firm and current quote. |

Example focus reward for a workshop specialist and an armored car

```text
if = {
    limit = { cwic_merc_has_company = yes }
    set_temp_variable = { cm_expert = 2 }
    cwic_merc_add_specialist = yes
    set_temp_variable = { cm_type = 5 }
    set_temp_variable = { cm_delta = 1 }
    cwic_merc_add_equipment = yes
}
```

Example decision or event option posting a funded evacuation request

```text
set_temp_variable = { cm_order = 5 }
set_temp_variable = { cm_package = 1 }
cwic_merc_offer_contract = yes
```

The order IDs in sequence are training, infrastructure, convoy protection, recovery, evacuation, reconnaissance, advisers, counterinsurgency, humanitarian logistics, foreign combat, emergency defense and covert sponsorship. Packages are militia, light, mobile and professional. Independent IDs 1–3 are original firms, followed by Les Affreux, 5 Commando, WatchGuard, Vinnell and Executive Outcomes. Stable ID tables live in `_tools/mercenaries/catalogue.py`.

Malaya uses the existing emergency control effect. Katanga and the Simba conflict have distinct country gates and contract sequences. The Saudi training campaign can start in 1975 or from the 1980 bookmark. These are authored gameplay scenarios. The East German military decision follows a separate authorization and leaves the existing civilian event intact.

## Maintenance and acceptance

Run from the checkout root with Python 3.12 and Pillow. The build generates the tables, unit packages, menu, GUI sprites, localization, events and decisions. The lifecycle, triggers, finance, personnel, AI and market scripts are maintained directly. The game requires only the checked-in mod files.

```powershell
python -B _tools/mercenaries/build.py --check
python -B _tools/mercenaries/test_mercenaries.py
python -B _tools/intelligence/check_merge.py
python -I -B _tools/gui_preview/lint_fit.py CWIC_Mercenaries.gui
python -B _tools/mercenaries/preview.py "$env:TEMP\cwic-merc-desk"
```

Use `build.py` without `--check` after editing the generator. The preview uses CWIC's offline renderer with sample data. Set `HOI4_DIR` to the game installation if the previewer's default path differs. The script interpreter exercises the actual effects with controlled random draws, game rules, country scopes and battalion counts. Its in-memory copies cannot validate HOI4 serialization, event scheduling, unit behavior, multiplayer or frame time.

### Native acceptance still required

Use a separately authorized isolated profile and disposable saves. Preserve the normal playset, settings and saves. Confirm the loaded mod path and bookmark before testing. Record the tested revision, dates, options, relevant log lines, screenshots and before/after treasury, roster, battalion and inventory counts.

1. Launch 1949 with a sponsor and a minor employer. Open each page at 1366×768 and 1920×1080. Check the decision reappears after closing, eligibility tooltips, moving the window, and navigation after accepting the first order.
2. Repeat with historical only, disabled, economy off and espionage off. Confirm no duplicate startup funding on an older save. Save and reload during construction, screening, an open tender, simultaneous contracts, wound recovery and a prototype field trial.
3. For each field grade, check deployment at the client capital, template lock, engine reinforcement costs, destruction, renewal, peace, civil war, annexation, and sponsor withdrawal. Verify legacy Simba, Malayan and Dominican units survive. Watch for manpower or stockpile gains from removal. Inspect the Indochina cap.
4. Exercise each regional sequence and its early termination. Confirm 1980 availability without retroactive Katanga offers. Occupy and recapture a headquarters, run down payroll, resolve a split, return a vehicle and compare all ledger entries.
5. Run a long observer comparison with the system enabled and disabled. Record AI sponsor count, postings, insolvency, active slots, save size and timing. In multiplayer submit simultaneous bids and verify exactly one winner, one charge and identical host/client records after reload.
