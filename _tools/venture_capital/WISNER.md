# Wisner's network in the U.S. Covert Book

Open **Decisions → The Covert Book** as the United States. The President's 1950 decision governs the four companies. A player who declines can still fund students, publishers, cultural organisations and the radio services. Grants use Treasury cash and the Covert Book's annual settlement. They give no shares, sale proceeds or venture returns.

## Choosing recipients

A year in the cost column is the year being settled. The Treasury pays the bill in the following January if the agreement is still open. Late entries pay the current rate from the first applicable settlement. They incur no arrears. Unpaid accounts stay open and lose their effects until a successful settlement. Exposure is the annual contribution before the book's shared decay. Ordinary withdrawal is final.

| Slot and recipient | First offer | Treasury cost in US dollars | Benefit while supported | Annual exposure / relief on withdrawal |
| --- | --- | --- | --- | --- |
| 16 · Committee for Free Asia | 12 March 1951 | $150,000 to open. Annual estimates for 1952–57 are $1.4m, $3.9m, $3.1m, $5.1m, $5.6m and $6.5m. From 1958 the rate is $6.8m. | +5% intelligence network gain and +3% opinion gain when improving relations | +0.75 / −1.5 |
| 17 · American Friends of the Middle East | 1 May 1951 | $500,000 from 1952, $750,000 from 1958 and $1m from 1960 | +5% opinion gain when improving relations | +0.5 / −1 |
| 18 · United States National Student Association | 1 January 1952 | $250,000 a year from 1953. Fourteen payments through 1966 total $3.5m. | +5% boost ideology missions | +0.75 / −1.5 |
| 19 · Encounter | 1 October 1953 | $40,000 a year for 1954–63 | +3% propaganda missions | +0.25 / −0.5 |

**The Asia Foundation** is the new name for slot 16 from 1954. Its start year, subsidy and radio decision carry over. The opening cost applies even if the player signs late.

**Encounter** depends on the Congress for Cultural Freedom (slot 5). Its share comes from the existing $500,000 estimate. During 1954–63 the Congress alone costs $460,000, and together they cost $500,000. Dropping the journal leaves the Congress in place. Withdrawing from the Congress also ends the journal. On 1 January 1964 the game settles 1963 before closing any remaining journal grant. The Congress returns to $500,000 for 1964. Its offer ends in September 1966.

## Decisions and consequences

- **1952 · The Mighty Wurlitzer** uses an active grant to illustrate Wisner's proposal. Putting the offices in touch gives 40 political power and a one-use 35% decryption bonus at the cost of 15 exposure. Keeping separate files gives 15 political power and adds 5 exposure. Neither option signs another agreement.
- **15–30 April 1953 · Can Anyone Hear Radio Free Asia?** opens once with the Committee in service. The historical answer ends direct broadcasts and keeps the regional grant. The alternative costs $500,000 once. A successful purchase adds 3 exposure and +5% propaganda missions while the Committee or Foundation receives support. A failed payment earns no bonus and incurs no extra exposure. Withdrawal, expiry on 1 May and the AI default leave the transmitters unpurchased.
- **14 February 1967 · Disclosure** stops new Asian, Middle Eastern and student offers. Paid student grants lead to the Ramparts story even after withdrawal. Other grant records produce a story about the relevant accounts. A book containing only companies and radio networks skips this event. Publication freezes the exposure reading. Above 39 the consequences are −65 political power, −3% stability and −15 exposure, plus a year of scandal. Otherwise the cost is 15 political power.
- **29 March 1967 · The Katzenbach Report** offers two policies if covered commitments remain. Compliance costs 25 political power, takes 15 exposure off once and schedules closure for 31 December. Active rows show the deadline. Continuing brings 20 political power and 15 exposure, together with future bills and benefits. If all agreements have already ended, certification is free. The European radio services keep their separate timetable.
- **1973 and 1975** recall the review in the Family Jewels and Church Committee events. A full accounting costs 35 political power and cuts exposure by 22. Keeping the file inside the Agency gives 25 political power and adds 12 exposure. The Senate checks current exposure against 29. Either outcome closes outstanding covered grants without further exposure relief. The existing rules for companies and technical programmes still apply.

The annual model replays individual historical withdrawals, including the student agreement after settling 1966 and before the press story. Its baseline includes company authorisation and the press penalty. It leaves the elective Wurlitzer, Katzenbach and Family Jewels choices to scenario tests. A campaign's exposure can therefore differ from the replay.

## Evidence and assumptions

The [data file](data/covert_book.json) stores the sources, short extracts, date precision and payment basis. When only a month or year is known, the first day is a game convention. The exact cutoffs, bonuses, exposure, policy payoffs and alternate history are design choices.

- The [DTPILLAR record](https://www.cia.gov/readingroom/docs/DTPILLAR%20%20%20VOL.%201_0001.pdf#page=2) dates incorporation. [The Asia Foundation's history](https://asiafoundation.org/wp-content/uploads/2017/06/A-Partner-for-Change.pdf#page=19) covers the name change. [Christina Klein's budget series](https://webfiles.ucpress.edu/oa/9780520968981_WEB.pdf#page=48) supplies organisational figures used to estimate subsidy costs. The game carries the last estimate forward. [The State Department record](https://history.state.gov/historicaldocuments/frus1964-68v10/d176) covers the later funding transition.
- The [Wilson Center account of Radio Free Asia](https://www.wilsoncenter.org/blog-post/cia-and-committee-free-asia-under-project-dtpillar) places the public announcement on 15 April and the end of broadcasts on 30 April. The transmitter purchase is a fictional alternative.
- [Warner, part 8](https://www.archives.gov/files/declassification/iscap/pdf/2014-090-doc-1-part-8.pdf) gives the approximate student total and the beginnings of AFME. The game divides the total evenly and treats any payments after 1966 as an extension. [Part 9](https://www.archives.gov/files/declassification/iscap/pdf/2014-090-doc-1-part-9.pdf#page=10) informs the AFME budget estimates. [Part 10](https://www.archives.gov/files/declassification/iscap/pdf/2014-090-doc-1-part-10.pdf) covers Encounter. Its estimated grant reflects the magazine's deficit.
- The [Ramparts chronology](https://history.state.gov/historicaldocuments/frus1964-68v33/d260) and [Katzenbach report](https://history.state.gov/historicaldocuments/frus1917-72PubDipv07/d144) anchor the 1967 sequence. The game turns the committee's target for completion into a firm deadline.

## Contributor handoff

1. Edit [covert_book.json](data/covert_book.json) and [build_covert.py](build_covert.py) for tables, decision gates, questions, the ledger and generated English. Keep slots 0–15 and Itek question 1 stable. Append future slots and questions. Use display order to move rows.
2. Slot 6 is reserved for saves with the former foundations account. It still pays its old $2m estimate and retains its effects until closed. The withdrawal decision is available to its holder. New grants cannot stack with it. Closing it never buys recipients or fabricates their receipts. The original Congress remains separate. The daily step extends arrays in place and honours existing milestone flags.
3. Keep [covert_reference.py](covert_reference.py) in step with the handwritten book effects and triggers. The U.S. calendar runs after January settlement. The venture engine owns the 1952 and 1973 milestones. The book owns the two 1967 dates. Check the grant history triggers and scripted text in `CWIC_Covert_Book_Grants.txt` when adding recipients. A zero-cost signature alone does not prove a payment.
4. From the repository root, rebuild and run the offline checks.

```powershell
py -3.9 -B _tools/venture_capital/build_covert.py
py -3.9 -B _tools/venture_capital/build_covert.py --check
py -3.9 -B _tools/venture_capital/covert_reference.py
py -3.9 -B -m unittest discover -s _tools/venture_capital -p 'test_*.py'
py -3.9 -I -B _tools/gui_preview/lint_fit.py CWIC_Covert_Book.gui
```

The font check uses the local game installation set in `HOI4_DIR`. The [fixture instructions](README.md#the-covert-book-sample-united-states) describe the isolated test mod. Its lifted offer dates are for exercising scripts. Use the original dates for campaign timing checks.

### Remaining checks and roadmap

1. In an authorised isolated HOI4 run, inspect the expanded ledger and decision scroll area in each interface style. Check the 1954 rename, pending withdrawal text and actual event layout. Confirm the 1980 bookmark does not replay past offers or press events.
2. Save and reload before the April answer and December deadline. Test a legacy foundations save, verify the 1966 student payment precedes withdrawal, and compare a compliance run with continuation through the 1975 inquiry. Compare the fixture log with [covert_fixture.py](covert_fixture.py) and inspect the game error log.
3. Replace budget estimates when dated disbursements are available. Research Farfield's individual transfers before splitting any further publications from the Congress budget. Prioritise international student bodies and organised labour next, checking each recipient for overlap with the existing grants.
