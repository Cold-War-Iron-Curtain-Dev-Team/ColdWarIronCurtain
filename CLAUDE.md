# Instructions for Claude

## Git branches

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
