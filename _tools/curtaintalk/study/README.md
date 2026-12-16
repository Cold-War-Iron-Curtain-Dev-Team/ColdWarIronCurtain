# HyperCurtain card design study

**Open [HyperCurtain-Card-Study.html](HyperCurtain-Card-Study.html) locally in a desktop browser.** On GitHub, use **Download raw file** first. The single file includes the editor, the compiler and a four-card [Computer room](computer_room.ct) exhibit. It works offline with JavaScript enabled.

The question for this study is whether a museum writer can change a link while looking at the exhibit, then immediately try it. The same CurtainTalk source drives the card, the Script window, the saved file and the static CWIC export.

## Change one link

1. Open **HyperCard** and press **Follow the link**. You should land on the Macintosh Quadra 840AV. Return to **Hypercard** using the card list.
2. Switch to **Edit**. Select **Follow the link** on the card. Set **On click** to **Go to · windows** and press **Apply**.
3. Switch to **Browse** and press the same button. It should now lead to Windows 95. The **Quadra 840AV** button on the catalog should still lead to the Quadra.
4. Inspect **Script**. For this stack the entire edit should be one word. **Undo** and **Redo** let you compare the two versions.

```diff
-  BUTTON 160 152 136 24 "Follow the link" GO TO quadra
+  BUTTON 160 152 136 24 "Follow the link" GO TO windows
```

## Take a stack back to 0.1

From **Catalog**, choose **+ Linked card**. Change the new title and press **Apply**. Switch to **Browse** and try **Back**, then **New exhibit**. The incoming button has its own editable caption. Use **Save .ct** before closing. Only applied edits are saved.

Open [HyperCurtain.html](../HyperCurtain.html), choose **Open** and select the downloaded `.ct` file. Look for five cards. Follow the new exhibit link and return to the catalog. Check the Windows link again. This is the compatibility test for keeping visual edits in ordinary CurtainTalk.

## Where to work

| Question | Read or run |
| --- | --- |
| What is the intended experience? | [Design proposal](HyperCurtain-Design.md) and [Claude handoff](../CLAUDE.md) |
| How do the controls work? | [ui.html](ui.html) defines the work surface. [runtime.js](runtime.js) handles selection, drag, navigation, history and downloads. |
| What changes the text? | [editing.js](editing.js) patches commands and inserts linked cards in the stack. |
| Which code is shared? | [build.js](build.js) bundles those files and the sample with the [0.1 core](../src/). Edit the inputs and regenerate the HTML. |
| What should land in the main editor first? | [0.2A](../ROADMAP.md#02a-edit-a-link-in-place) covers a single link change in [studio/](../studio/). The study demonstrates the gesture. Its line-based patcher can rewrite the whole action, so use the parser to target just the destination in the main editor. |

Run these from `_tools/curtaintalk` with Node.js 18 or newer. No packages are required.

```sh
node study/build.js --check
node cli.js check study/computer_room.ct
node --test study/card-study.test.js
```

After editing the study, run `node study/build.js` to regenerate its HTML. Changes to shared modules also require `node build.js` for the main editor. Run `node --test` for both.

The [study tests](card-study.test.js) run the embedded scripts with simulated controls. Check the actual layout, pointer behavior and file downloads in a browser. **CWIC ZIP** produces a static, manually advanced package. See [CWIC testing](../CWIC_TESTING.md) for in-game checks. Sound playback, imported images, the timeline and campaign unlocks remain proposals.
