# The Union Treaty and its aftermath

[Phase 1](01-world-order.md) · [Republics](republics.md) · [Observer guide](../../_tools/observer_1980/README.md)

Use **Republics and the Union Treaty** to take control of a republican government. Open **The Union Treaty and its aftermath** to follow the draft, missing signatures, time remaining and council votes. A republic can challenge the centre, recognize emergency orders and still refuse the charter.

## From a sovereignty declaration to a signed treaty

The 1980 campaign seats governments on their existing declaration dates. The 1949 campaign opens talks when its Solidarity and reform sequence reaches Russian sovereignty. It can therefore arrive late or stop earlier. The Russian presidency and Union leadership are separate offices. A new Union chairman cannot replace the elected Russian president.

In August, preparations and the position of the incumbent affect which officials will carry out emergency orders. The Russian president can rally opposition, seek a standstill or recognize the committee. Republican answers, the ministries and the army shape the final confrontation. A compromise permits separate recognition of Baltic departures. A committee victory leads to a contest between Yanayev, Kryuchkov and Pavlov. Backing from Yazov commits the cabinet to a common command until it gives up emergency powers.

The 1980 rules guide AI choices in that campaign. In the long campaign, the historical AI setting supplies the historical preference. A player still chooses whether to sign.

| Charter | Government and command | Assessment before concessions | Admission | Departure |
| --- | --- | --- | --- | --- |
| Centralized | Soviet republic, central appointments and command | 4% of available cash per month | Presidium | Moscow authorizes departure or faces a political dispute |
| Federal | Elected government and joint defence under federal autonomy | 2% per month | At least two thirds of all members | A binding referendum after 30 days. A tie keeps the republic in the federation |
| Confederal | Independent diplomacy and national command | Voluntary one-year projects at 1% per month | Unanimous | Formal notice |

The monthly payment is capped at five treasury units and cannot be negative. A local exemption halves that republic’s contribution. The financial rates, political costs and AI weights are balance settings. The member count is independent of faction leadership, diplomatic independence and the number of Soviet subjects.

## Two different ninety-day periods

**Founding negotiations.** Russia, Belarus and Kazakhstan can renew the Union without Ukraine. If Russia and Belarus sign alone, Moscow has ninety days to find another partner. A grant from the central treasury costs three units on acceptance. It keeps both votes intact. Rewriting the revenue article or replacing the charter voids every signature, including Russia’s. The original deadline stands. A final Russian refusal closes the survival route, even if every other republic signs.

**A later loss of membership.** If Kazakhstan subsequently leaves, Russia and Belarus must complete an admission in ninety days. A federal ballot needs both votes. The applicant has no vote. A rejected application, abstention or a new applicant cannot restart the rescue. A rescue that opens in December 1999 can run into 2000. The continuing work covers the handover and earlier obligations. Full domestic campaigns belong to Phase 2.

## What passes to the successors

On dissolution the remaining members receive their recorded shares, and Russia receives the remainder, the residual command and Moscow when held by the Union. Early recognized republics participate in the original breakup. A later breakup excludes countries already outside the renewed Union. Leave the monthly transfer of loan balances to the GDP system. The accounts commission negotiates compensation, pensions, currency terms or equipment separately.

If Russia already has a human player, the Soviet player is offered AI-controlled successor governments. If every eligible seat is held by a person, the final handover leaves no free successor for the Soviet player. Check this situation in multiplayer.

Ukraine can negotiate recognition of Crimea’s frontier and local autonomy. A territorial counteroffer requires Kyiv’s consent and excludes Sevastopol. The port agreement is separately negotiated with the current fleet holder. An earlier agreement or refusal controls the 1997 conference. A surviving Union can pass an existing lease to Russia once.

## Integration and verification

- Use `cwic_ut_open`, `cwic_ut_live` and `cwic_ut_member_now` for active negotiations, a renewed Union and a voting member. The latter includes independent confederates. Use `Soviet_Dissolution` for the completed handover.
- The [initial talks](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Union_Treaty.txt) and [settlement](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Union_Settlement.txt) feed the same [events](../../Cold%20War%20Iron%20Curtain/events/CWIC_Union_Treaty.txt) from both calendars.
- Run `python _tools/observer_1980/check_union.py -v` from the repository root. It interprets selected production effects and options. A copied fixture tests persistence of counters in the model. It cannot establish how HOI4 serializes a save.
- Generate an isolated test overlay with `python _tools/observer_1980/native_union.py PATH --start 1980` or `--start 1949`. Supply a new file in the overlay’s `common/on_actions` directory. Start with USA under AI control, the matching bookmark, and historical AI enabled. Look for `CWIC_UT_TEST` in the game log. Keep the accelerated actions out of normal play.
- In uninterrupted runs, save before the final Russian decision, during each clock, just before the second federal vote and before the fleet transfer. Compare the same decisions after a reload. Record the country controlled by each player, ownership of states 219, 137 and 1037, membership, alliances, remaining time, treasury receipts and debt after the next GDP pass.
