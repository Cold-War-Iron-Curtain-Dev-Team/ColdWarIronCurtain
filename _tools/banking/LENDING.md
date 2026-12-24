# Domestic lending

Open **Finance → Banking → Lending** or **Decisions → Domestic Lending**. Each country has two proposals. Compare the Treasury stake, the bank's contribution, the fixed annual interest rate and the expected industrial benefit. Choosing one commits both lenders. The Banking screen then tracks the loan until maturity.

These are **fictional financing proposals** for CWIC. Real institutions and naming dates provide historical context. The projects, partners, sizes, terms, interest rates and bonuses are game design choices. A name in this table does not establish a historical transaction.

## Catalogue

The amounts below are millions of dollars. The benefits apply while the loan is performing.

| Country | Financial partner | Borrower or project | Treasury | Bank | Months | APR | Construction / factory output |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| USA | J.P. Morgan | Freight car orders | 24 | 96 | 24 | 4.5% | +1% / +2% |
| USA | Export-Import Bank | Turbine exports | 72 | 48 | 36 | 3% | 0 / +4% |
| UK | Barclays | Dockside stocks | 12 | 48 | 12 | 5% | 0 / +2% |
| UK | ICFC and successors | Workshop expansion | 36 | 36 | 36 | 3.5% | +3% / +1% |
| Japan | Chiyoda Bank and successors | Shipyard suppliers | 18 | 54 | 18 | 4% | +1% / +2% |
| Japan | Japan Development Bank | Power stations | 60 | 40 | 48 | 2.5% | +4% / 0 |
| France | Paribas | Rolling stock | 30 | 60 | 30 | 4% | +1% / +2% |
| France | Crédit Agricole | Village electrification | 24 | 36 | 36 | 3% | +3% / 0 |
| West Germany | Deutsche Bank | Machine tool exports | 24 | 72 | 24 | 4.5% | 0 / +3% |
| West Germany | Kreditanstalt für Wiederaufbau | Industrial sites | 48 | 48 | 48 | 2.5% | +3% / +1% |
| Switzerland | Credit Suisse | Alpine rail freight | 24 | 48 | 36 | 3% | +3% / 0 |
| Switzerland | Swiss Bank Corporation | Precision tools | 12 | 36 | 12 | 5% | 0 / +2% |
| Other countries | Domestic banks | Supplier credit | 3 | 9 | 12 | 4% | 0 / +1% |
| Other countries | National development bank | Local works | 6 | 6 | 24 | 3% | +2% / 0 |

### Example

Funding the American freight car order pays $24M out of the Treasury and reduces available domestic credit by $96M. In the first performing month the Treasury receives $1M principal and $90,000 interest. With 24 performing payments it recovers the entire $24M plus $1.125M interest before Treasury rounding. The industrial benefits expire with the final payment.

If the first payment instead falls during a credit crunch, the Treasury receives $800,000, loses $200,000 of principal and earns no interest that month. The bank writes off $800,000 of its own $4M scheduled principal. A return to normal restores benefits for the remaining term. It leaves previous losses in the ledger.

## Rules and integration

- A country can hold one domestic programme alongside an outgoing and an incoming overseas project. Active sovereign borrowing, overseas project slots and Japan's JRD missions remain separate.
- Funding requires the economy and banking simulation, cash strictly greater than the Treasury stake and available domestic credit at least equal to the bank stake. Credit crunch, systemic crisis, civil war and sovereign default block origination. The click and decision effects check eligibility again when executed.
- The Treasury is a lender. Its share passes through the existing funded spending check, with no automatic borrowing and no new sovereign debt row. The bank share draws on domestic liquidity. Outstanding private principal reduces the ceiling on new domestic credit. As the principal falls, the normal Finance pulse can replenish released room. Repricing alone never refills it.
- The existing financial close runs loan service after the banking simulation. Each payment divides remaining principal by remaining months. The final payment includes any fractional residue. The Treasury earns fixed annual interest on its opening monthly balance, divided by twelve. Changing policy does not change a booked rate.
- In a credit crunch both lenders lose 20% of that month's principal. Systemic crisis, civil war or default takes precedence and costs 50%. During impairment interest and the programme's industrial effects stop. Private losses reduce banking capital subject to its existing floor. The term still advances. No catch-up instalments or back interest accrue.
- The AI can open at most one loan per calendar year while healthy, with more than $500M in cash and $250M in available credit. It alternates proposals where available. This is a provisional balance rule. Players choose freely whenever the previous loan has matured.
- A saved game without lending fields starts idle. The country stores its programme ID, agreed terms, remaining principal, months, receipts and losses. Only the loan's display name follows the institution's history. Inputs in millions use the engine's fixed-point arithmetic. Amounts below a Treasury or bank capital tick carry forward separately, including between programmes.

## Historical naming

The name displayed on the Lending page generally changes in the first full calendar year after a merger or rename. The dates below govern availability. The names on the older sovereign borrowing screen keep its existing lender codes.

- **United States.** The [EXIM history](https://www.exim.gov/about-exim/history) records the 1968 name change. The label switches from Washington to the United States in 1969. J.P. Morgan is the commercial catalogue's short name across the [institution's history](https://www.jpmorganchase.com/about/our-history).
- **United Kingdom.** [3i's issuer history](https://www.3i.com/media/egbbdd23/400m-2040-bond_final-prospectus.pdf#page=50) informs the ICFC, Finance for Industry, Investors in Industry and 3i Group sequence. The programme follows that financing lineage. Barclays uses its commercial catalogue name.
- **Japan.** The [MUFG corporate record](https://www.mufg.jp/dam/ir/report/security_report/pdf/yu_bk19.pdf#page=9) gives the Chiyoda and Mitsubishi names and the 1996 merger. [DBJ's history](https://www.dbj.jp/en/company/history.html) dates the development bank to April 1951. The power station programme opens on the first of that month as a gameplay convention. The Development Bank of Japan label appears in 2000.
- **France.** The [Paribas archive](https://histoire.bnpparibas/en/banque-de-paris-et-des-pays-bas-paribas-1872-2000/) and [Crédit Agricole history](https://www.credit-agricole.com/en/our-group/history) inform the two partners. The monetary authority is the [Banque de France](https://www.banque-france.fr/fr/banque-de-france/institution-ancree-histoire/histoire-banque-de-france).
- **West Germany.** [KfW](https://www.kfw.de/About-KfW/F%C3%B6rderauftrag-und-Geschichte/Geschichte-der-KfW/) is available at the 1949 start. The Deutsche Bank loan opens on 2 May 1957 following [reconstitution](https://www.db.com/who-we-are/history/DB-CHRONIK-DEUTSCHE-BANK-1870-2020.pdf#page=117). The monetary authority changes from Bank deutscher Länder to Deutsche Bundesbank on 1 August 1957, following the [1957 annual report](https://www.bundesbank.de/resource/blob/702852/6031022c6cd0ff0c908aee5345c8cb38/mL/1957-annual-report-data.pdf#page=86).
- **Switzerland.** The [UBS institutional history](https://www.ubs.com/global/en/our-firm/our-history/roots-of-ubs.html) informs the 1999 switch from Swiss Bank Corporation to UBS. The monetary authority is the [Swiss National Bank](https://www.snb.ch/en/snb-explained/history).

## Contributor handoff

Edit the `lending.offers` section in [banking.json](data/banking.json). Keep programme IDs stable and append new ones. Every tag supplies two offers. The default pair serves all other tags. The optional `institution_slot` identifies an existing commercial partner and is checked against its host country. Programme IDs and sovereign loan statuses are independent. New named partners need no changes to sovereign borrowing codes.

[The compiler](lending.py) generates eligibility, terms, decisions and text selectors. [The loan engine](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Banking_Lending.txt) owns signature and settlement. Country content can check `cwic_bl_can_fund_a` or `cwic_bl_can_fund_b` and call the corresponding `cwic_bl_fund_a` or `cwic_bl_fund_b` effect. Each call spends real money if eligible. Only call these after a funding choice. The internal signature and service effects rely on their callers' checks.

Run the [banking verification commands](README.md#files-generation-and-verification). [Lending tests](test_lending.py) cover each contract to maturity, both funding routes, synthetic reloads, crisis recovery, rounding, eligibility, country names, AI and window geometry.

### Remaining acceptance and roadmap

1. Check both 1949 and 1980 starts in an authorised native run. Inspect the Banking and Decisions tooltips, disabled states and tab switching. Confirm clicking one route disables the other, including across a save and reload.
2. Follow principal, first payment, stressed months, bank capital and maturity across real financial closes. Recheck a sovereign loan and Japan's overseas investment in parallel. Verify actual notification volume and AI take-up before tuning sizes or returns.
3. Gather sources for further national partners, starting with development lenders outside Western Europe and North America. Keep independent commercial balance sheets and secondary loan sales as separate future design work.
