# Instructions for Claude

## Mercenaries / Private Military Affairs

For this feature, read the [maintainer guide](_tools/mercenaries/README.md) and [roadmap](_tools/mercenaries/ROADMAP.md) before applying the general workflow below. The implementation first landed on `mercenaries-dev`. Check which revision contains the feature and follow the user's branch instructions. The guide includes a test command for code-only checkouts and explains which files the generator replaces. See the [player guide and scripting API](docs/mercenaries.md) for gameplay and content examples.

## Agents and skills

Shared skills are in `.claude/skills/` and agents in `.claude/agents/`. They point to the existing tools and rules, so update those sources first and keep these files short.

Skills:

- `cwic-validate`: choose and run the offline checks for a change.
- `cwic-focus-tree`: draft, rework or audit a focus tree.
- `cwic-events-loc`: write events, decisions, news and English text.
- `cwic-logs`: sort through `error.log` after a playtest.
- `cwic-gui-preview`: check text fit and render windows without the game.

Agents:

- `cwic-script-reviewer`: read-only review of a diff for logic bugs.
- `cwic-bug-verifier`: read-only; tries to disprove reported bugs before anyone fixes them.
- `cwic-focus-worker`: reworks one focus-tree family within the files it owns.
- `cwic-history-researcher`: checks historical claims and returns sources.

## Remote / cloud sessions: code only

The repo is very large (~7.6 GB, mostly `.dds`/`.png`/`.tga`/audio/mesh assets). When working remotely, pull only the code — do **not** clone or check out the binary assets.

- New clone: use a blobless, sparse clone.
  ```bash
  git clone --filter=blob:none --no-checkout https://github.com/Cold-War-Iron-Curtain-Dev-Team/ColdWarIronCurtain
  ```
- Existing (full) clone: switch it to code only before checking out.
  ```bash
  git config remote.origin.promisor true
  git config remote.origin.partialclonefilter blob:none
  git sparse-checkout set --no-cone '/*' '!*.dds' '!*.png' '!*.tga' '!*.mesh' '!*.wav' '!*.ogg' '!*.jpg' '!*.pdn' '!*.psd' '!*.cur' '!*.DDS' '!*.PNG' '!*.TGA' '!*.JPG'
  ```
- Fetch with `--filter=blob:none` (e.g. `git fetch --filter=blob:none origin development-branch`).
- Don't run commands that read every blob (`git sparse-checkout disable`, `git grep` over history, `git log -p` on asset paths) unless asked.
- Asset edits aren't possible in this mode; tell the user if a task needs them.

## Git branches

### CurtainTalk experiments on `curtaintalk-dev`

For CurtainTalk (CT) or HyperCurtain tasks on the dedicated `curtaintalk-dev` branch, read [the CT handoff](_tools/curtaintalk/CLAUDE.md) before switching branches. Keep that work on `curtaintalk-dev` unless the user selects another target. Skip the development-branch commands below for this experiment. The code-only checkout guidance above still applies.

### Default for other CWIC work

- Work directly on `development-branch`. Do **not** create new branches — including per-session `claude/...` branches — unless the user explicitly asks for one.
- At the start of a session, get onto the latest development branch:
  ```bash
  git fetch origin development-branch
  git checkout -B development-branch origin/development-branch
  ```
- Commit to `development-branch` and push with `git push origin development-branch`.
- If the push is rejected because the remote moved on, run `git fetch origin development-branch && git merge --no-edit origin/development-branch`, then push again. Never force-push `development-branch`.
- If the session environment assigns a different branch name, still use `development-branch`. Only if pushing to it is refused, push the work to the assigned branch, tell the user, and ask before doing anything else.
- Don't open pull requests unless the user asks.
