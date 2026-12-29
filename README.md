# Project template

Starting point for new projects. Click **Use this template** to create a new repo, then open a Claude Code session on it.

## How it works

1. **Design session.** Claude reads `CLAUDE.md`, sees `docs/DESIGN.md` is `DRAFT`, and runs a design session. No code until you set the status to `APPROVED`.
2. **Milestone 0.** Claude proposes the setup for the chosen stack: format hook, pre-commit, GitHub Actions CI, and one passing test.
3. **Milestones.** Each one goes plan, your approval, tests first, implement, verify, fresh-session review, PR.

## Two manual steps per project

- Run `pre-commit install` on each machine after Milestone 0.
- Add a branch protection rule on `main` that requires the CI check to pass.

## What's here

- `CLAUDE.md` - the rules every session follows
- `docs/DESIGN.md` - design doc skeleton, starts as `DRAFT`
- `docs/PROGRESS.md` - where things stand now
- `docs/log/` - what happened, one file per entry
- `docs/DECISIONS.md` - decision log
- `docs/BACKLOG.md` - things noticed but not in scope
- `.github/pull_request_template.md` - PR checklist with blockers and review notes

Replace this README during the design session.
