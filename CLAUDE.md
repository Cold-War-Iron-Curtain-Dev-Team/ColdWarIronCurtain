# Instructions for Claude

## Mercenaries / Private Military Affairs

For this feature, read the [maintainer guide](_tools/mercenaries/README.md) and [roadmap](_tools/mercenaries/ROADMAP.md) before applying the general workflow below. The implementation first landed on `mercenaries-dev`. Check which revision contains the feature and follow the user's branch instructions. The guide includes a test command for code-only checkouts and explains which files the generator replaces. See the [player guide and scripting API](docs/mercenaries.md) for gameplay and content examples.

## Claude Code slash commands

Open Claude Code in the repository and type `/cwic-` to see the project skills in `.claude/skills/`.

| Example | What it does |
|---|---|
| `/cwic-validate` | Run offline checks for the working tree, or supply files, a feature or a Git range. |
| `/cwic-focus-tree audit PRC_80s` | Audit a national focus tree. Use `draft` or `rework` for design or changes. |
| `/cwic-events-loc fix missing tooltips in PRC_80s` | Write or fix events, decisions, news and English text. |
| `/cwic-logs error.log` | Trace playtest errors. With no argument, find the latest error log. |
| `/cwic-gui-preview CWIC_Stock_Market_Screen.gui` | Check text fit and preview a window offline. |

The next four commands run the matching agent in `.claude/agents/`. Include the assignment in the command because the agent cannot see earlier chat messages.

| Command | What it does |
|---|---|
| `/cwic-script-reviewer HEAD` | Review a commit for logic bugs. Omit the target to review `git diff HEAD`. |
| `/cwic-bug-verifier <file:line> <suspected bug>` | Try to disprove each report and return a verdict with evidence. |
| `/cwic-history-researcher When did the Warsaw Pact take effect?` | Check a historical claim and cite sources. |
| `/cwic-focus-worker <family> <owned files> <report folder> <approval status>` | Edit one focus family and write a report and ledger. Restructuring needs explicit approval. |

Keep agent rules in the agent files and shared procedures in the existing tools and guides.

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
