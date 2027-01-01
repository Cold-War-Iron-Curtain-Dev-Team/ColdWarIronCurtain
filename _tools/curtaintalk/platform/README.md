# HyperCurtain Application Studio

Open [Application Studio](index.html) from this checkout in Edge or Chrome. Keep the platform and factbook directories together. No server is needed. The browser desktop runs in unrestricted mode. Use the Card Studio link to work on existing stacks and publications.

## Try the desktop

1. Calculate 12 + 30. Choose System 7, Mac OS 8, Mac OS 9 or Windows 95 in the upper toolbar.
2. Open the Text Editor. Enter an absolute path such as `/Notes/Berlin.txt`, enter text and save. The on-screen keyboard targets the last focused input. After switching desktops, open Finder or Explorer, double-click Notes and open the document.
3. Select a file or folder with one click. Enter a new name or an absolute path below the list before choosing Copy, Move or Rename. Double-click to open. Use Up to return to the parent. Deleting a folder deletes its contents after confirmation.
4. Open the World Factbook. Search for a country, choose a profile and open the Atlas. Choose a year and a territory, then return through Country profile. Media Player uses the three local clips included with the Factbook.
5. Change the desktop color in Control Panel. A different desktop has its own settings. Documents share a browser storage area. Browser policies for local files vary. Moving the checkout, clearing storage or using a private session may remove access to those documents.

## Author a project

Use Design to select and drag a control. Change a field in the inspector. Shared edits apply to all systems. Click Shared to enter override mode for the displayed system. An asterisk identifies an override and Reset restores inheritance. Undo and Redo operate on that project's source.

Source changes compile as you type. Correct an error before interacting with the affected app. Compatible edits preserve variables and fields. Structural edits prompt for a restart. Save .ct downloads your current project. Edits stay in memory until saved. Open .ct imports a project or replaces the matching source in this session. Only open trusted projects, since scripts can use the virtual drive.

In Debug, click an executable source line and choose Breakpoint. Trigger the event, then use Into, Over, Out and Resume. The panel shows event history, command frames, locals, selected globals and modified object properties. Enter comma-separated global names to filter the watch display.

## Application language

```text
APPLICATION counter "Counter" 240 110
GLOBAL count = 0
LABEL value 12 10 216 30 "0"
BUTTON increment 12 50 216 38 "Add one"
ON increment
  PUT add(count, 1) INTO count
  PUT count INTO value.text
END
OVERRIDE win95 increment x 14
```

The application header takes an ID, quoted title, width and height. Control lines take an ID, x, y, width, height and quoted text. Supported controls are BUTTON, LABEL, INPUT, EDITOR, LIST, MAP and MEDIA. Controls raise named events. IDs are case-sensitive. Comments begin with a hash outside quoted strings.

Declare a reusable module with MODULE and import it with USE. See [files.ct](apps/files.ct) and [editor.ct](apps/editor.ct). COMMAND takes positional parameter names. CALL invokes a command and RETURN yields a value. PUT writes a local, a declared global or a control property. IF, optional ELSE, FOR item IN collection and handlers each close with END. Calls are bounded to 32 frames and an event to 10,000 statements.

Use list, append, length, record and get for collections and records. For example, `get(record("name","Berlin"),"name")` returns Berlin. Compare values with equal, less and not. Arithmetic uses add, sub, mul and div. concat joins text. The runtime exposes named services for documents, directories, desktop settings, application launch, the Factbook, the Atlas and playback. The seven [projects](apps) demonstrate those services.

## Build and verify

From `_tools/curtaintalk` run the following commands.

```sh
node build.js
node cli.js check platform/apps/calculator.ct
node cli.js check factbook/world.ct
node factbook/verify.js
node --test test/platform.test.js
python platform/check_browser.py
```

The browser test requires Python Playwright and Edge. Set HC_BROWSER to a Playwright Chromium channel to change it. The full Node suite also uses FFmpeg and FFprobe. HC_AUDIO_FFMPEG optionally selects a separate local ADPCM encoder. Do not republish museum assets to resolve version-dependent differences.

## Native HOI4 desktop

Use the matching CWIC encyclopedia checkout. The native desktop uses the Factbook's existing pages, film sprites and sound cues. The release files are generated from this directory. Run these commands from `_tools/curtaintalk`.

```sh
node platform/package.js --install
node platform/package.js --check
node platform/package.js --zip
node --test test/platform*.test.js
```

Install updates the generated files in this worktree's mod directory. Zip produces an overlay at `_local/HyperCurtain-Native.zip` in the repository root. Extract it over the matching mod directory if deploying separately. Neither command changes the launcher playset. Keep the generated files together.

### Using the seven applications

Open **HC** on the top bar. Choose **Explore** for unrestricted access at any date. In **Campaign** the machine buttons require both the date and technology below.

| Computer | Earliest date | Required technology |
| --- | --- | --- |
| System 7 | 13 May 1991 | hardware_IX |
| Windows 95 | 24 August 1995 | hardware_XI |
| Mac OS 8 | 26 July 1997 | hardware_XI |
| Mac OS 9 | 23 October 1999 | hardware_XI |

Each application has a separate window. Drag the title bar, click a window to raise it, or use its X to close it. HC hides and restores the desktop. Save edits before opening another file or switching modes. Campaign and Explore each have a separate drive per country. Within a mode the computers share files, and each remembers its own Control Panel accent and mute settings.

* **File Manager** — Choose Folder, type a name in the editor and Save. Use Open on its row to enter it. Up returns to the parent. Pick selects a row for Rename, Copy, Move or Delete. Navigate to the destination before Paste. Delete twice removes a folder and its descendants. The drive holds eight entries including folders. A folder copy needs room for the entire tree. Names can repeat, so check the row ID.
* **Text Editor** — Choose New for a fresh note. Type a name, choose Text and enter the body, then Save. Name and Text move the cursor to the beginning of each field. Typing overwrites characters. Erase removes the preceding character. Clear empties both fields. The native keyboard offers uppercase letters, digits, space (underscore key), period and hyphen. Names hold ten characters and notes hold 48 body characters.
* **Calculator** — Enter up to five digits at a time. Try 12 +, work in another window, then enter 30 =. C resets the calculation and the error indicator. Arithmetic uses HOI4 variable precision.
* **World Factbook** — Use Index, Countries, USA and Back to navigate. Atlas opens its own window.
* **World Atlas** — Select one of six years and open Map directory to browse that year's entries in the Factbook.
* **Control Panel** — Select the desktop accent or toggle audio for subsequent clips.
* **Media Player** — Pick one of three films and start either three-second chapter. Stop clears the picture. Started sound cues run to the end. The saved chapter is a selection, with no frame-accurate resume.

The native adapter handles the seven bundled projects. Calculator handlers translate to scripted arithmetic. The other apps use purpose-built effects and controls. Arbitrary CurtainTalk scripts still require native implementation. The profiles share HOI4's window manager and event processing. They do not emulate OS-specific process scheduling.

### Repeat the campaign test

Use a new directory with space for two isolated user profiles and full text saves. Run from PowerShell with Node and Python on PATH.

```powershell
./platform/replay.ps1 -GameDirectory 'D:\SteamLibrary\steamapps\common\Hearts of Iron IV' -OutputDirectory "$env:TEMP/hc-qa-$(Get-Date -Format yyyyMMddHHmmss)"
```

The first USA daily action checks the 1949 lock and seeds only the selected machine for campaign tests. The test runs the generated application actions and their visibility conditions in country scope. HOI4 writes a June autosave. The audit reads USA variables and flags from the save. The second process loads a byte-for-byte copy, checks restored state before any edits, and continues using the applications. Both profiles retain logs and audit.json. This hands-off test bypasses human input and the player-only GUI context. Check rendering, mouse input, focus and audio separately in an interactive game.

For interactive tracing run `node platform/native.js <empty-directory> --debug` and load the overlay after CWIC in a separate profile. Look for HC_EVENT in game.log. The optional --smoke flag adds the automated fresh campaign actions. Keep test overlays out of normal campaigns.
