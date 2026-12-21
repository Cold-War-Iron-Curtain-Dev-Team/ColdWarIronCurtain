# Private Military Affairs

**Decisions → Private Military Affairs → Open the military contracting office** is the entry point for the 1949 and 1980 bookmarks. This guide describes the scripted design. In-game verification is pending. Contributors can find the [source map and test commands](../_tools/mercenaries/README.md) and the [roadmap and acceptance record](../_tools/mercenaries/ROADMAP.md) alongside the development tools.

You play a country. Use **World market** to buy services, **Contracts** to take work and **Deployments** to manage both sides. A government can do all three during the same campaign. A company has its own payroll, people and equipment. Its sponsor pays for start-up costs, can provide subsidies and bears political risk if a client relationship becomes public.

| Game rule | What is available |
|---|---|
| International market | Sponsored companies, original independent firms, dated historical outfits and breakaways |
| Historical companies only | Dated outfits and the explicitly authorized East German charter. An early start can have no firms available. |
| Disabled | The contracting desk is hidden. Existing national formations remain in play. |

## First contract

1. A government can hire without founding a company. Open **World market**, choose an assignment and press **Hire independent**, **Post tender** or **Invite sponsor**. An independent must be free and eligible. Invitations reserve the job for one sponsor.
2. To manage a company, choose a name, charter, director, emblem and headquarters state. The national cost is 25 political power and $25M. The company receives $20M. Its initial roster includes six specialists and two squads. The selected director adds two points to the corresponding department in roster order.
3. Open **Contracts**. Select a squad, officer and serviceable lot. For a second specialist, select their file, press **Attach specialist**, then select a different officer to lead. **Find eligible job** checks availability with the current selection. Signing checks the employer and offer number again. Outstanding employer orders can be canceled under **Deployments**.
4. After a tour, check **Archives** and **Personnel**. Wounded staff recover over time. Missing or captured staff can be returned for a fee. Locked assignments survive automatic placement. A specialist in the field stops contributing at headquarters.
5. For domestic work, select your own sponsored company in **World market**, invite it and sign the offer under **Contracts**. The sponsor pays the normal fee. Domestic victories earn experience but do not advance foreign wins or standing.

The sponsor must own and control the headquarters state. Occupation suspends development and new deployments. Relocation takes 30 days and costs $5M. The evacuation event can move the compound to the capital on credit. Level III command opens the second construction lane. Company promotion also needs standing, foreign successes, combat staff and $10M on hand.

### A first assignment without a foreign bidder

With the international market enabled, found a company and post a **Military training** invitation to your own sponsor. Select the adviser squad, a ready officer and rifle sets. Check the estimated cost and risks, sign, then review both entries under **Deployments**. The standard public job lasts 60 days. The client reserves $8M at posting, pays $2M from that reserve at mobilization and holds $6M. A success pays the remaining $6M. A partial success pays $3M and refunds $3M. A recall returns the full unearned $6M. Company expenses are separate. These figures assume no procurement discount.

### When a control is unavailable

| Symptom | What to check |
|---|---|
| Cannot sign the charter | Check the rule, ownership and control of the site, 25 political power and $25M. With the economy off, allow 50 political power in total. Capitulation, an embargo or a country restriction can also block founding. |
| Cannot post another job | An employer has one order at a time. Check **Deployments** for a tender or active tour. Release a regional brief to choose a different job. |
| Cannot select an independent | Check the date, client, job type and whether another employer has the firm under contract. Covert work requires a sponsor. |
| Cannot sign a tender | Refresh the board. Check the invitation, sponsor's available slots, headquarters, loyalty of at least 20, squad strength of at least 60%, fatigue below 70%, a free lead officer, a distinct free aide if attached, equipment and company funds. Opposing employers cannot share a sponsor. |
| Cannot deploy a formation | Jobs 10 and 11 need an employer at war with a controlled capital and room under the division limits. Sponsored companies need level III. Check for an existing contract template. |
| Research stalls | Check the lab, funding, prerequisite technology and engineers still at headquarters. A deployed engineer stops contributing. Once a prototype needs testing, complete the specified assignment. |

### Accounts and risk

Company balances and offers use millions. National cash uses billions and passes through `cwic_change_money`. With the economy disabled, national transfers use one political power per million. Subsidies cost $10M. A $5M dividend requires a $10M balance and costs six loyalty. Monthly arrears, resignations and exposure are distinct. At less than 40 loyalty the sponsor gets a warning. Below 20 after the grace period, available veterans may leave and register a rival. The registry admits up to 48 such rivals.

The client holds one pending or active order. Each sponsor has one to four concurrent slots. An open offer expires after 30 days. A quarter of the quoted fee, rounded to whole millions, is due at mobilization. Field tours pay additional installments at 120 and 60 days remaining. Completion transfers all remaining money, partial success pays half of the outstanding amount, failure and recall return the unearned balance. Renewal prepays a new term and settles the previous one. Closing is idempotent.

The company roster models individuals and readiness. Ordinary arms are pooled. Vehicle lots have individual callsigns, service records, repairs and write-offs. **Transfer rifles** consumes 100 units of `infantry_equipment_1`. A contract formation is a separate locked client template. Its supply and reinforcement use normal engine behavior. The reported battalion count uses the company's dedicated subunit type. Individual injury, equipment damage and squad-strength changes are estimates.

Discreet orders pay $3M more and require 20 standing. Covert assignments require 30 standing, Black Operations services and a 40% sponsor network in the client. Network access is read through the existing espionage API. A public assignment remains possible without espionage. An international volunteer charter checks ideology or alliance. Level III is required to supply a field formation.

### Development

Five standard programs grant internal improvements. Six prototypes require level V, a development lab, ten engineering points and a relevant technology. Each has one qualifying assignment. A failed trial creates rework, partial success leaves the trial open and success unlocks disposition. Retention gives the company benefit. Licensing spends the design on one national 25% research bonus. Commercialization pays $50M. No path grants national technology or bypasses the national special-project system.

**Known issue in the initial implementation.** Some licensed or sold prototypes still affect the company's mission estimates. In an offline convoy test, selling the support truck reduced deployment costs by $3M compared with $1M for retaining it. See [the reproduction and intended outcomes](../_tools/mercenaries/ROADMAP.md#reproducing-m11).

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

### Contract reference

These are base prices in millions from [the catalog](../_tools/mercenaries/catalogue.py). A field job adds $6M times the package ID. Packages 1–4 are militia, light, mobile and professional. Discreet service adds $3M except on covert orders. Procurement contacts reduce the quote by $1M while active.

| Order | Assignment | Days | Base fee | Preferred squad |
|---|---|---:|---:|---|
| 1 | Military training | 60 | $8M | Military advisers |
| 2 | Infrastructure security | 45 | $7M | Light infantry |
| 3 | Convoy protection | 45 | $8M | Mobile infantry |
| 4 | Equipment recovery | 30 | $9M | Engineering |
| 5 | Personnel evacuation | 21 | $8M | Medical |
| 6 | Reconnaissance | 14 | $6M | Reconnaissance |
| 7 | Military advisers | 90 | $14M | Military advisers |
| 8 | Counterinsurgency | 60 | $15M | Professional infantry |
| 9 | Humanitarian logistics | 28 | $6M | Medical |
| 10 | Foreign combat service | 180 | $36M | Professional infantry |
| 11 | Emergency defense | 90 | $24M | Armored detachment |
| 12 | Covert sponsorship | 42 | $20M | Special operations |

### Independent firms and campaign hooks

The dates below are gameplay conditions. Availability also depends on game rules, existing commitments and job eligibility. A scripted unlock for IDs 4–8 overrides the registry opening condition. The client and assignment restrictions still apply.

| ID | Firm | Registry condition | Additional restriction |
|---|---|---|---|
| 1–3 | Harbor Guard, Continental Field Services, Equator Transport | International market | Standard eligibility |
| 4 | Les Affreux | From 1960 while Katanga exists, has seceded and has yet to reintegrate | KAG only |
| 5 | 5 Commando | From 1964 during war between DOC and COG | DOC only |
| 6 | WatchGuard International | 1967–1972 | Excludes foreign combat service |
| 7 | Vinnell Corporation | From 1975 | Military training only |
| 8 | Executive Outcomes | 1989–1998 | Standard eligibility |
| 9+ | Breakaway companies | Created through a split in the international market | Standard eligibility |

The monthly regional check offers a brief to an idle employer. Each offer starts a 180-day wait before another brief. Success advances one stage. The following numbers are order IDs from the table above.

| Employer | Starting condition | Three assignments | Follow-up event |
|---|---|---|---|
| MAL | Malayan Emergency contest active | 3 → 6 → 5 | `cwic_merc.13` |
| KAG | Katanga seceded and still separate | 7 → 11 at war or 7 at peace → 5 | `cwic_merc.14` |
| DOC | From 1964, at war with COG | 10 → 5 → 4 | `cwic_merc.15` |
| SAU | From 1975, including the 1980 start | 1 → 1 → 1 | `cwic_merc.16` |

The human briefing is `cwic_merc.11`. The third success also triggers `cwic_merc.12`. Malaya uses the existing emergency momentum effect. East Germany has a separate route through `create_GDR_communist_mercenary_group` and the **Authorize the Kahle Brigade** decision. Its civilian solidarity event remains separate.

## Maintenance and acceptance

The game reads the checked-in mod files. See the [maintainer guide](../_tools/mercenaries/README.md) for regeneration, code-only checks, full asset checks and offline preview instructions. Record results against the [roadmap](../_tools/mercenaries/ROADMAP.md) so the next contributor can tell which scenarios still need an engine test.

### Native acceptance still required

Use a separately authorized isolated profile and disposable saves. Preserve the normal playset, settings and saves. Confirm the loaded mod path and bookmark before testing. Record the tested revision, dates, options, relevant log lines, screenshots and before/after treasury, roster, battalion and inventory counts.

1. Launch 1949 with a sponsor and a minor employer. Open each page at 1366×768 and 1920×1080. Check the decision reappears after closing, eligibility tooltips, moving the window, and navigation after accepting the first order.
2. Repeat with historical only, disabled, economy off and espionage off. Confirm no duplicate startup funding on an older save. Save and reload during construction, screening, an open tender, simultaneous contracts, wound recovery and a prototype field trial.
3. For each field grade, check deployment at the client capital, template lock, engine reinforcement costs, destruction, renewal, peace, civil war, annexation, and sponsor withdrawal. Verify legacy Simba, Malayan and Dominican units survive. Watch for manpower or stockpile gains from removal. Inspect the Indochina cap.
4. Exercise each regional sequence and its early termination. Confirm 1980 availability without retroactive Katanga offers. Occupy and recapture a headquarters, run down payroll, resolve a split, return a vehicle and compare all ledger entries.
5. Run a long observer comparison with the system enabled and disabled. Record AI sponsor count, postings, insolvency, active slots, save size and timing. In multiplayer submit simultaneous bids and verify exactly one winner, one charge and identical host/client records after reload.
