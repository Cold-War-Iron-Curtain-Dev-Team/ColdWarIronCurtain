# CWIC • Yugoslavia and its successors

This is a development build for a **new 1980 campaign**. The map changes apply to every bookmark. Use a separate save while testing. Loading saves made before the province split has not been verified.

## Play the political campaign

1. Select Yugoslavia at the existing 1980 start. Use the Yugoslavia rule for the historical Dayton path or the federal agreement path. The default rule follows the campaign's historical AI setting.
2. Play through the 1980s. Choices on transfers, debt, unrest and provincial authority affect trust, local defence, willingness to pay and federal cohesion.
3. In January 1990, keep the federal government, choose **Follow events in Sarajevo** or open **Decisions → Yugoslavia and its successors** to choose a republic. The opening transfer requires Belgrade and the six seat states under federal ownership, with no previously independent republic. The game checks again during the first 90 days if necessary.
4. For Karadžić, control Bosnia **before 12 July 1990**. Choose **Guide Karadžić and the SDS**. The party operates through Bosnia. Its chairman has no automatic right to a government office.
5. For a reproducible political route, organize in two cities and open talks in July. Repeat the talks in October. Accept the three-party cabinet on 18 November and write guarantees into the agreement. Challenge for the republican chair in December. Reopen talks in January and seek the federal seat. The nomination vacates a republican chair held by Karadžić.
6. In the Presidency, appeals cost 15 political power apiece. The March 1991 vote needs five votes in a 14-day window. With the original delegation, two successful support appeals to Bosnia can break the tie. A change in delegate can also affect the result. Retaining a federal seat requires continued membership. In an intact union the Bosnian turn comes in May 1996.
7. For the wartime route, allow the walkout in October 1991, authorize a separate administration in January 1992 and leave the union. In April, choose Sarajevo or the new government in Pale. The assembly, territorial transfer and decision on war happen separately. If an indictment and a Dayton settlement follow, the player can continue after the leadership changes.

The SDS needs at least 40 party support and more than 40 coalition support to propose its own cabinet. A domestic chair bid needs more than 55 coalition support. A federal nomination needs more than 60 plus 81 or more SDS seats, leadership of the cabinet, or the republican chair. Opposition, renewed negotiations and retries remain available.

## Governments and entry points

| Government | Entry and continuing choices |
| --- | --- |
| YUG | Start in 1980. Command the JNA, negotiate the union, use the Presidency and settle withdrawals. Remain federal if Serbia and Montenegro sign the 1992 charter. |
| SLV | In 1990, negotiate constitutional reform or pursue withdrawal. Resolve the border confrontation and recognition. |
| CRO | In 1990, negotiate the Knin petition and access to Split. Manage ceasefires and Eastern Slavonia. |
| BOS | In 1990, govern Sarajevo or play the SDS. Pursue a united republic, negotiate with rival governments and run the common institutions after Dayton. |
| SER | In 1990, manage provincial affairs and federal dues. Address Kosovo, elections and the disposition of Belgrade. |
| MNT | In 1990, bargain over the ports, the common budget, the charter and a referendum. |
| MAC | In 1990, negotiate membership or withdrawal, recognition and political reform through Ohrid. |
| RSK | Follow the Knin administration from Croatia after a breakdown of autonomy talks. Negotiate reintegration or a truce. |
| SRP | Follow the separate government from Bosnia in 1992. Manage the Assembly, the military, outside support, peace and postwar succession. |
| HRB | Follow the administration at Mostar from Bosnia. Cooperate with Sarajevo, contest command or sign the Washington agreement. |
| WBH | Follow the administration in Velika Kladuša. Seek local trade guarantees or reintegration while Sarajevo retains Bihać. |
| FBH | Enter via the Washington settlement or the Dayton handover. Represent the cantons, vote on appropriations and submit reconstruction claims. |
| KOS | Enter via the interim administration after escalation and withdrawal. Resolve local government and the 2008 status question. |

Switches are offered for a limited period or in an event. A human-controlled destination is excluded. When a government ends, an occupied roster can leave its player with only the explained ending. A switch preserves the state of the destination. Multiplayer synchronization still needs live testing.

## Simulation choices

- The federal district is Grad Beograd (107). Koper goes to Slovenia. Niš serves as Serbia's seat until Belgrade passes to Serbia. Kosovo and Vojvodina have their own representatives while still under Serbia.
- The 1990 division covers 39 republican states plus the district. The three new states are Bihać (2114), Velika Kladuša (2115) and Upper Drina (2116). The ten map pixels for province 18045 allow the two western administrations to coexist. Borders, formation sizes, flags and treasury fractions are gameplay approximations. Several leaders and delegates use CWIC's generic portrait.
- The JNA receives reciprocal access and docking agreements. Each exit divides what remains. CWIC's existing state debt calculation continues to handle transferred states. Federal force capacity includes the output of contributing members without crediting their GDP to the federal economy.
- On the historical route, AI commanders hold fronts at five Bosnian seats of government during the war. This preserves a chance for the governments to negotiate. The order ends at settlement or the start of 1996, if Bosnia or Srpska ceases to exist, or when a player takes any of the nine participating governments. Ownership and war outcomes still follow the game.
- After Dayton the central government keeps Sarajevo, foreign affairs and one aid account. The Federation speaks for two members in budget votes and Srpska for one. Particular settlements, wartime civilian harm, international oversight, retirement and custody have separate conditions.
- The ordinary campaign extends through 2001. The 2003 union, 2006 separation and 2008 status and custody events depend on the resulting governments and earlier decisions.

## Editing and verification

Run from the repository root with Python 3.10 or newer. The generated mod files are included. Players do not need Python.

```powershell
python _tools/yugoslavia/build.py
python _tools/yugoslavia/validate.py
python -m unittest discover -s _tools/yugoslavia -v
Set-Location "Cold War Iron Curtain"
python ../_tools/observer_1980/check_scripts.py
```

Edit the Python modules in this directory for decisions, events, trees, government setup, flags, scripted interfaces and English text. Rebuild with `build.py`. The generator reads the existing CWIC name pools and the 1980 naval roster. The source map, states, YUG history, bookmark bridge, division cap, US and UN checks and observer checkpoints are maintained directly in the repository.

`test_calendar.py` reads the generated scripts and follows the highest eligible historical AI weight or an explicit test choice. It models date checks, eligible choices, possessions, transfers, treaty replies, officer assignments and handovers. `test_routes.py` tests individual effects and repeated calls. These simulations omit combat, focus selection, the wider economy, actual save serialization and network play.

### Check the federal handover in HOI4

Use a fresh private profile. On Windows, choose an unused folder below the user's temporary directory with no spaces or hyphens in the generated name. Verify that HOI4 writes its startup log in the new folder before continuing. The private profile removes real-time speed limits, reduces rendering detail and requests yearly text saves. The compact scenario exercises the political transitions early in January 1980.

```powershell
$profilePath = Join-Path $env:TEMP ("cwic_yu_front_" + [guid]::NewGuid().ToString("N"))
python _tools/yugoslavia/scenario.py $profilePath --compact
```

Launch the installed game against the new directory with `-userdir=<absolute-path-with-forward-slashes> -hands_off -start_tag=USA -start_speed=5 -force_text_save -noaudio -skipintro -windowed -width=1280 -height=720`. After `YU_TEST|END` appears in `logs/game.log`, run the following check.

```powershell
python _tools/yugoslavia/results.py $profilePath --fronts
```

The native regression verifies that Montenegro has withdrawn and Serbia remains attached to the federal district until the last sitting. While the handover is pending, the capital and troops remain federal. Serbia takes over the district two days later and becomes independent as the federal government ends. The checker requires separate log dates, a surviving federal district in the interval, the expected final owners and no failed front build or SubUnitDef assertion. It prints province-pair warnings at the initial map load separately and fails on later occurrences. The campaign audit counts warnings across the entire run, including startup.

### Observe an uninterrupted campaign

Create another profile, run the game with the same launch options and collect the report while it runs or after it finishes. The full overlay is read-only. It carries no calls to political or military events. The speed settings remove real-time delays while every game tick and all AI choices remain in effect.

```powershell
$historyPath = Join-Path $env:TEMP ("cwic_yu_hist_" + [guid]::NewGuid().ToString("N"))
python _tools/yugoslavia/scenario.py $historyPath --historical
# Launch HOI4 against $historyPath before collecting a report.
python _tools/yugoslavia/results.py $historyPath "$historyPath/results"
```

Check `YU_HIST|1980-01-02|start|PASS` before trusting the run. This confirms the 1980 bookmark, Historical AI, the historical Yugoslavia rule, AI control of all countries and the initial federal government. The observer checks again each month and at the end of 2008. Its 639 assertions across 65 dates include individual world checks from the existing 1980 observer and regional checks through December 2008. A failed assertion does not end the run.

`checks.csv` includes the exact condition evaluated for every row. Missing results, duplicate dispatches and pending dates are separate from successes. `campaign.log` records the dispatches and `diagnostics.log` filters the native log for relevant warnings. Exit code 2 indicates incomplete coverage without a recorded failure. Code 1 indicates a failed or missing check, invalid observer conditions or a front warning. The tool also flags missing error logs, crash folders and SubUnitDef assertions. Review the original game and error logs for context.

#### Continue an interrupted historical run

Keep each original profile and its logs. Generate a new historical profile with the same checkout and checkpoint list. Copy the chosen text save to the new profile under `save games/autosave.hoi4` and copy the matching `continue_game.json` to the profile root. Confirm the saved date and file hash. Launch HOI4 with the same flags as the historical run, replacing `-start_tag=USA` with `-continuelastsave`. Keep `-hands_off` enabled. Specifying a start tag can restart the bookmark. Verify the start date in the new game log and check the monthly observer markers before accepting results.

```powershell
python _tools/yugoslavia/results.py $historyPath "$historyPath/resumed-results" --resume $reloadPath
```

Repeat `--resume` in chronological order for later reloads of the same campaign. Each loaded game replaces the old timeline from the save hour onward. Matching manifests and increasing start dates are checked. Verify save provenance separately. Run the reporter on each failed attempt by itself to preserve crash evidence. Keep experiments that modify game conditions in separate reports.

### Campaign regressions

- From a January 1992 save, check the governments in October 1993 and inspect the next January save. Bosnia should still hold Sarajevo and Bihać, Western Bosnia should hold Velika Kladuša, and the rival administrations should still exist. Require Washington in 1994 and all three Dayton governments in January 1996. The historical AI strategy does not assign territory or bypass any checks.
- For the November 1997 crash, use a pre-crash save with Britain about to complete `naval_uav_1`. Check the research date in the next text save and continue through February 1998. Check the error log for `:3461 (SubUnitDef)` and verify the observer is still active. The naval drone's default equipment role must match the naval bomber role of its wing. The validator checks both drone families.

### Release checks still needed

- Observe several full 1980 games through 2008, including the 1949 start as a separate regression check. Compare errors against an unchanged build.
- Verify access, naval repair and supply at Split and Kotor with both naval configurations. Check each withdrawal against the ledger before and after a save reload, with the economy enabled and disabled.
- Play the Presidency UI at multiple resolutions. Test a contested switch and a full roster over the network. Save before rotation, the charter, Washington, Dayton and separation, then compare the results after reload.
- Review the simplified flags, generic portraits, unit balance, civilian consequences and alt-history texts before release.

## Reference material

The two planning documents are the [campaign brief](https://chatgpt.com/space/page_88649aa7c3c08191be7ac6eab3874d6a) and [phased roadmap](https://chatgpt.com/space/page_d55ebc6a2e648191ad475642368a9e2b).

For historical review, the planning sources include the [IMF account of the economic crisis](https://www.elibrary.imf.org/view/book/9781557759719/ch013.xml), the [Krajišnik judgment on party politics](https://www.icty.org/x/cases/krajisnik/tjug/en/kra-jud060927e.pdf#page=18), the [ICTY conflict overview](https://www.icty.org/en/about/what-former-yugoslavia/conflicts), the [Karadžić case record](https://www.irmct.org/en/cases/mict-13-55), the [Dayton constitution](https://www.ohr.int/dayton-peace-agreement/annex-4/) and the [tribunal's custody notice](https://www.icty.org/en/press/radovan-karad%C5%BEi%C4%87-tribunal%E2%80%99s-custody).

The later election and defence events also draw on the [OSCE report on the 1997 Montenegrin election](https://odihr.osce.org/odihr/elections/montenegro/117877), the [Serbian government register](https://www.srbija.gov.rs/tekst/33613/period-od-2000-do-2005-godine.php), the [1999 decision on the Republika Srpska presidency](https://www.ohr.int/archive/1995-2000/docs/press/p990305a.htm), the [2000 count](https://www.ohr.int/ohr_archive/ohr-rtrs-news-summary-27-novembe-2000-3/) and the [Defence Reform Commission report](https://www.ohr.int/archive/drc-report/pdf/drc-report-2005-eng.pdf). For playability the two entity armies keep their own units after Dayton. Both entities can agree to shared access and training in 2005.
