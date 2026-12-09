# January 1980 historical campaign

Select the **1 January 1980** bookmark, enable **Historical AI Focuses**, and leave **1980 Campaign — Historical Outcomes** at its defaults. Enter observer mode to let all countries run under AI control. The dated scripts use the campaign’s original start date, including after loading a save.

The master rule can also select **Historical outcomes** or **Open outcomes** independently of the Historical AI checkbox. Individual rules cover Soviet reform, the Union Treaty, the August coup, Chernobyl disclosure, Russia’s constitutional settlement, the 1996 Russian election, Yeltsin’s successor, Germany, Yugoslavia, Kuwait and the three U.S. elections from 1980 to 1988. The existing U.S. rules also cover 1992 and 1996. A rule selects an AI choice when its political and territorial prerequisites hold. Human players choose their own event options. The [historical preset](1980%20historical.txt) uses the same rule IDs as the game.

## Playing the Soviet transition

Sovereignty declarations create republican governments over time. **Republics and the Union Treaty** lets the Soviet player take over an available republic. The Russian republic initially governs from Sverdlovsk, while Moscow remains the union capital. The treaty negotiations and the August coup determine whether the centre survives. Republics can support a renewed union, reject it or respond to a successful hardline government. On the historical route the Baltic states gain recognition in September, Ukraine votes in December, and the settlement gives Russia Moscow and distributes the remaining Soviet assets.

The all-union referendum on 17 March 1991 precedes the April talks. Moscow can use the returns to open negotiations or invite drafts from the republics. Requesting drafts costs political power and reduces the later cost of offering a new treaty. The vote on preserving a renewed federation and Ukraine’s December vote on independence remain distinct. [CSCE account of the referendum](https://www.csce.gov/publications/referendum-soviet-union/)

Russia holds its first presidential ballot in June 1991. Yeltsin’s later choices include economic reform, the 1993 contest with parliament, Chechnya, the 1996 runoff and the response to the 1998 financial crisis. The succession tracks selection of the FSB director, the premiership, Duma confirmation and the acting presidency. The 2000 and 2004 ballots and inaugurations are separate events. The successor’s focus tree covers wage arrears, credit, regional government, taxation, broadcasting and foreign relations.

Chernobyl follows the accident on 26 April 1986, the evacuation of Pripyat on 27 April and the public bulletin on 28 April. Immediate disclosure changes when the world hears about the accident. Affected governments can fund relocation, keep medical records and decide whether to honour Soviet benefit certificates. Ukraine can carry the shelter and closure programmes forward after independence. The accident timeline and Shelter Fund have contemporary and institutional documentation. [Chornobyl Nuclear Power Plant](https://www.chnpp.gov.ua/en/86-about/2011-06-22-12-00-04/493-2011-06-22-12-08-46493) · [European Bank for Reconstruction and Development](https://www.ebrd.com/home/what-we-do/focus-areas/nuclear-safety/chernobyl-shelter-fund.html)

## Coverage and evidence

| Record | What it measures |
| --- | --- |
| [Country coverage](country_coverage.csv) | All 476 named country tags. A zero records the absence of a matched leadership reference for that tag. |
| [Leadership references](leadership.csv) | 873 terms across 187 tags. Each row identifies a dated transition, existing leader, country-specific system or reference-only term. A country’s effective ruler and the office CWIC displays can differ. |
| [Save checkpoints](checkpoints.csv) | Dated assertions about the displayed leader, focus tree, existence, flags, ownership and control. Each assertion applies within its stated date range. |
| [1980s focus-writing audit](../focus_rework/audits/1980s-focus-writing/README.md) | English titles and descriptions for 3,714 existing country/focus pairs across 137 files, with a separate inventory for tags using shared content. |

The leadership reference uses [Archigos](https://ksgleditsch.com/archigos.html), [REIGN](https://oefdatascience.github.io/REIGN.github.io/menu/reign_current.html), [Global Leader Ideologies](https://github.com/bastianherre/global-leader-ideologies) and the [Heads of Government dataset](https://heads-of-government.github.io/download.html). Office-specific records help resolve differences in title, spelling and accession date. [Icelandic cabinet history](https://www.stjornarradid.is/raduneyti/forsaetisraduneytid/fyrri-forsaetisradherrar/) · [Japanese cabinet history](https://japan.kantei.go.jp/past_cabinet/index.html) · [Republic of Korea Presidential Archives](https://pa.go.kr/en/recordsOfFormerPresidents.html)

### Checks for the implementation

Run the following from the repository root with Python 3. The first check reads the mod’s scripts and English localisation. The second evaluates the scripted event options under defaults, explicit overrides and incompatible prior outcomes.

```powershell
py -3 _tools/observer_1980/check_scripts.py
py -3 _tools/observer_1980/check_choices.py
py -3 _tools/observer_1980/check_save.py "path/to/campaign.hoi4" --report "path/to/checkpoint-report.csv"
```

The save inspector accepts an uncompressed text save or a zip containing a text `gamestate`. Launch an isolated test profile with `-force_text_save`. A hard mismatch produces `FAIL` and a nonzero exit status. A leadership reference marked `review` needs a person to compare the offices and the names. A calendar log entry ending in `dispatched` identifies the script that ran. The save records the resulting owner, government or flag.

For an uninterrupted native run, use an isolated test overlay with CWIC as its dependency, the January 1980 bookmark as its only bookmark, the `1980.1.1.12` start define, `USA` as the hands-off start tag and Historical AI on. Copy [the observer probe](observer_probe.txt) into the overlay’s `common/on_actions`. Give the overlay a `replace_path="tests"` descriptor entry, create its `tests` directory and generate the native assertions there. Launch with `-hands_off -start_tag=USA -start_speed=5 -force_text_save`. Each fresh profile produces its own game and test logs.

```powershell
py -3 _tools/observer_1980/native_tests.py "path/to/overlay/tests/test_AI.txt" --through 2004-05-09
py -3 _tools/observer_1980/native_tests.py "path/to/second-overlay/tests/test_AI.txt" --through 2000-01-02
```

For the separate accelerated integration test, generate an on-action in a third test overlay. It calls the production events and settlement effects during January 1980 and emits 38 assertions with the prefix `CWIC80_SCENARIO`. Keep that on-action out of the two uninterrupted campaigns.

```powershell
py -3 _tools/observer_1980/native_scenario.py "path/to/third-overlay/common/on_actions/accelerated.txt"
```

### Native results recorded during implementation

- A direct January 1980 run logged Historical AI on and every country under AI control. The native opening-office test passed. A September 1981 save passed all eight applicable hard checks, including Reagan, Brezhnev, Chun Doo-hwan, Soeharto and Yugoslav ownership of Kosovo. The earlier April save exposed West Papua’s incorrect ownership of Central Java. The state history and West Papuan war trigger were then repaired.
- In a deliberately accelerated diagnostic, all 15 republics held territory and had Soviet SSR autonomy. The saved map placed Moscow under the USSR, Sverdlovsk under Russia, and Crimea, Sevastopol and the Chornobyl district under Ukraine. A separately triggered accident produced the exclusion-district modifier and the flag consumed by U.S. aid.
- The uninterrupted end-of-1999 and May 2004 runs, the full December settlement, the human tag handoff and save/reload across succession are pending native verification. The later isolated retry at 1280 × 720 stopped during startup when available system memory reached 857 MB. The September save and the accelerated diagnostics came from earlier builds.

