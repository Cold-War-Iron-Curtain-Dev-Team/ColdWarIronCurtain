# Testing CurtainTalk in CWIC

Use the [museum example](examples/museum.ct) first to check navigation and graphics independently. Then use the [market example](examples/market.ct) to test the Finance actions. Each package installs its own console events. Checking out the branch alone will not register them.

## 1. Build the packages

From the CWIC repository root, run these commands with Node.js 18 or newer. No dependency installation is needed.

```sh
cd _tools/curtaintalk
node build.js
node --test
node cli.js check examples/museum.ct
node cli.js check examples/market.ct
node cli.js cwic examples/museum.ct museum-cwic.zip
node cli.js cwic examples/market.ct market-cwic.zip
```

The museum starts on a clickable card at 0 ms. The market reaches its first menu at 2500 ms. The CLI refuses to overwrite an existing archive. Choose a fresh name on a second run.

You can also open [HyperCurtain.html](HyperCurtain.html) locally, use the filename menu to choose a stack, and choose **Export → CWIC package**. The editor and CLI share the same exporter.

## 2. Load the test files

1. Use a separate local checkout of `curtaintalk-dev` for game testing. Close HOI4 before copying files.
2. Extract the archive into a temporary directory. Copy the contents of its **Cold War Iron Curtain** folder into the checkout's **Cold War Iron Curtain** folder. Avoid a second nested mod folder. Leave the archive's source and README outside the mod.
3. Confirm that the market event file, for example, is at `Cold War Iron Curtain/events/ct_market_debug.txt`. Check the other paths in the cleanup table below.
4. Launch the test checkout through your local mod setup. Start a single-player campaign with access to the console. Close Finance before opening a card. Both panels occupy the same area at (5, 78).

There is no automatic launch on game start. The exported cards use a static final frame at twice the logical resolution. A **Continue** button advances cards that would move on automatically. The timing, stepped fades and progress bar play in HyperCurtain. The game export bakes text into the textures.

## 3. Exercise the two stacks

The following are expected results to check in HOI4. Automated tests cover the exported files and simulated editor controls. In-game behavior remains unverified.

| Action | Expected result |
| --- | --- |
| Run `event ct_museum_debug.1` | The amber **After Hours** card opens. |
| Enter the reading room, then return to the index | Six dither levels appear. Back returns to the first card without leaving an extra panel. |
| Run `event ct_museum_debug.2` | The museum panel closes. |
| Run `event ct_market_debug.1` | The **Market Wire** boot card opens. Choose **Continue** to reach the desk. |
| Choose **Archive >**, then **< Back** | The weekly record card appears and then the desk returns. |
| Try **Quotes**, **Portfolio** and **Archive > → Weekly record** separately | With the stock system ready, the card closes and the requested Finance view opens. Close Finance and reopen the stack between checks. |
| Try a campaign with the market disabled | Finance actions are disabled. Navigation and **Close** should still work. |
| Run `event ct_market_debug.2` twice | Both calls leave the market cards closed. This clears the test card flags only. |
| Save and reload with a card open, then reset and reopen | Check for duplicate panels, stale flags and broken buttons. Repeat at your usual UI scale. |

If a test fails, record the stack, card, country, game date, UI scale and the first matching entry in `logs/error.log`. Include the branch commit and the exact steps to reproduce it.

## How the game connects to a stack

The stack name sets the file and flag prefix. For `STACK market`, call `ct_market_start = yes` from a country-scoped effect to open the first card or `ct_market_stop = yes` to clear that stack's flags. A card uses one country flag, such as `ct_market_card_desk`. The exporter clears the previous flags before activating the next card.

The market chart uses sample data. Clicking an enabled OPEN button clears the stack, then calls the following game effects in order.

| CurtainTalk action | First effect | Second effect |
| --- | --- | --- |
| `OPEN quotes` | `cwic_stock_open_finance_screen` | None |
| `OPEN portfolio` | `cwic_stock_open_finance_screen` | `cwic_stock_click_portfolio` |
| `OPEN history` | `cwic_stock_open_finance_screen` | `cwic_stock_click_history` |

Each OPEN button requires the `cwic_stock_enabled` trigger and the global flag `cwic_stock_ready`. The definitions and Workbench origin were checked at [CWIC commit 8285709](https://github.com/Cold-War-Iron-Curtain-Dev-Team/ColdWarIronCurtain/tree/82857092c88b5f4748650758feb379661888fe03).

- [Stock screen effects](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Stock_Market_Screen.txt)
- [Stock screen triggers](../../Cold%20War%20Iron%20Curtain/common/scripted_triggers/CWIC_Stock_Market_Screen.txt)
- [Stock availability](../../Cold%20War%20Iron%20Curtain/common/scripted_triggers/CWIC_Stock_Market_Triggers.txt)
- [Workbench layout](../../Cold%20War%20Iron%20Curtain/interface/CWIC_Stock_Market_Workbench.gui)

## Troubleshooting and cleanup

| Symptom | Check |
| --- | --- |
| Unknown event | Confirm the debug file path, stack name, active local checkout and a full game restart after installation. |
| Blank panel or missing button | Check the texture paths in the generated .gfx file against the extracted PNGs. Check the game log for missing sprites. |
| Inactive market buttons | Verify both market conditions above. Test the museum to isolate a general GUI problem. |
| No motion in-game | Use HyperCurtain for playback. For individual timed PNGs run `node cli.js frames examples/market.ct market-frames.zip` from the tool directory and inspect `timeline.json`. |

Before cleanup, close the test panels and exit the game. Use the archive as the file list. Remove only files added by the test. Replace `<name>` with `market` or `museum` below. Paths are relative to the mod folder.

| Exported path | Purpose |
| --- | --- |
| `events/ct_<name>_debug.txt` | Manual test events |
| `common/scripted_effects/ct_<name>.txt` | Open and reset effects |
| `common/scripted_guis/ct_<name>.txt` | Visibility, guard conditions and button actions |
| `interface/ct_<name>.gui` and `interface/ct_<name>.gfx` | Window and sprite definitions |
| `gfx/interface/curtaintalk/<name>/` | Card and button textures |

Check `git status --short` from the repository root for leftover test files. The exporter leaves the existing Finance window, on-actions and stock scripts unchanged.
