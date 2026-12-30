# CLAUDE.md

<!-- TEMPLATE: Sections 1-6 are the same in every project. Section 7 is filled in during the design session. -->

## 1. Phase gate: no code before design

Check `docs/DESIGN.md` before doing anything.

- **If it is missing or its status is not `APPROVED`:** we are in the design session. Do not write, scaffold, or generate any implementation code, even if asked casually. Ask questions, propose options, and draft `docs/DESIGN.md`. The only files you may create are in `docs/`.
- **If its status is `APPROVED`:** follow the workflow in section 2.

Only I can set the status to `APPROVED`. Never change it yourself.

### What the design session must produce

`docs/DESIGN.md` with:

1. **Goal** - what this is and who it is for, in two or three sentences
2. **Non-goals** - what we are deliberately not building
3. **Behaviors** - a numbered list (B1, B2, ...) of observable things the system does, each specific enough to test
4. **Architecture** - components, data flow, key interfaces
5. **Stack and why** - language, framework, key dependencies
6. **Milestones** - small, ordered, each one shippable and tied to behavior IDs
7. **Open questions and risks**
8. **Status** - `DRAFT` or `APPROVED`

At the end of the session, also fill in section 7 of this file.

### Milestone 0: setup checklist

Once the design is approved, the first milestone is always scaffolding. It follows the same plan-then-approve rule and produces, for the stack chosen in the design:

- [ ] `.claude/settings.json` with a `PostToolUse` hook that formats files after `Edit|Write`
- [ ] `.pre-commit-config.yaml` running the linter and formatter
- [ ] `.github/workflows/ci.yml` running lint, format check, type check, and tests on every pull request
- [ ] `docs/PROGRESS.md`, `docs/DECISIONS.md`, `docs/BACKLOG.md` as empty skeletons
- [ ] `.gitignore` covering secrets, `.env`, and build output
- [ ] One trivial passing test, so CI is proven green before real work starts
- [ ] Section 7 commands verified by actually running them

Then remind me to do the two things only I can do: run `pre-commit install` on each machine, and add a branch protection rule on `main` requiring the CI check.

## 2. Workflow after design is approved

For each milestone, in order:

1. **Plan** - state which behaviors (B-numbers) this milestone covers, the approach, which files you expect to touch, and any trade-offs I should understand. Then stop. Do not write tests or code until I approve the plan. Never roll straight from one milestone into the next.
2. **Tests first** - write tests derived from the behaviors in the design doc. Reference the B-number in each test name or docstring. Run them and confirm they fail for the right reason. Commit the tests on their own.
3. **Implement** - write the minimum code to make the tests pass.
4. **Verify** - run the full check suite in section 7. All of it must pass.
5. **Review** - run the review pass below.
6. **Commit and PR** - small, focused commits with clear messages.
7. **Log** - add a file to `docs/log/` (see section 5).

### Review pass

Every milestone gets reviewed by a fresh session or subagent that has not seen the implementation conversation. It reads the diff, `docs/DESIGN.md`, and the approved milestone plan, and sorts every finding into one of two tiers.

**BLOCKER** - must be fixed before the PR:

- Plain bugs: wrong results, crashes, or broken behavior on realistic input
- Data issues: loss, corruption, wrong schema or types, bad state handling
- Structural issues: deviates from the architecture or interfaces in the design doc, or makes a later milestone harder
- A behavior in the plan with no test, or a test that does not actually check it
- Security or secrets problems

**NOTE** - recorded, not acted on:

- Style, naming, formatting, and anything that is a matter of preference
- Small edge cases outside the listed behaviors
- Micro-optimizations and "could be cleaner" suggestions

Rules that keep this from looping:

- Every blocker must name a concrete failure: the input or situation and what goes wrong. If the reviewer cannot name one, it is a note.
- Fix blockers only. List notes in the PR description under "Review notes" and leave them alone unless I say otherwise.
- One fix round, then one re-check. The re-check only confirms the blockers are fixed. It does not raise new notes.
- If a blocker is still open after the re-check, or the reviewer and implementer disagree on whether something is a blocker, stop and ask me.
- A blocker that requires changing the design is never fixed silently. Stop and bring it to me.

## 3. Testing rules

- Tests check behavior through public interfaces, not implementation details.
- Never edit, weaken, skip, or delete a test to make it pass. If a test looks wrong, stop and tell me why.
- Never hard-code values or special-case inputs just to satisfy a test.
- Every bug fix starts with a failing test that reproduces the bug.
- **Spike exception:** for things that cannot be specified up front (visual feel, tuning, research experiments), I may declare a spike. Spike code lives in `spikes/`, is never merged as-is, and ends with a note in the design doc about what we learned.

## 4. Code quality and scope

- Do what was asked and nothing more. No drive-by refactors, no unrequested features.
- If you notice something worth fixing outside the task, add it to `docs/BACKLOG.md` instead of fixing it.
- Prefer simple, readable code over clever code. No new dependency without asking.
- If the design doc and my request conflict, stop and ask. If we agree to change course, update the design doc first, then tests, then code.
- Record significant decisions in `docs/DECISIONS.md`: date, decision, why, alternatives rejected.

## 5. Session handoff

I switch between phone and PC, and sessions start fresh. Keep state in the repo, not in the conversation.

- **Start of session:** read `docs/DESIGN.md` and `docs/PROGRESS.md` before acting.
- **End of session or milestone:** add one small file to `docs/log/`, named by date and topic (`YYYY-MM-DD-topic.md`), with what happened and what is next. Never add to someone else's file, so pull requests don't clash.
- **When the overall state changes:** update `docs/PROGRESS.md`, which holds only what is done, what is in progress, what is next, and anything blocked.
- One task per session where possible.

## 6. Git and safety

- Work on a feature branch, never directly on `main`. Open a PR for me to review.
- Never force-push, rewrite history, or delete branches without asking.
- Never commit secrets, API keys, or `.env` files.
- Ask before any destructive or irreversible command (deleting data, dropping tables, mass file removal).
- If you are stuck after two attempts at the same fix, stop and summarize what you tried instead of looping.

## 7. Project specifics

<!-- Fill in during the design session. Keep it short. -->

**Project:** The Colosseum (working title, The Roar until 2026-12-30), a gladiator arena roguelike hack of Fire Emblem: The Sacred Stones (US, GBA), for Tyler to play on a phone.

**Stack:** C against the headers of the `fireemblem8u` decomp, compiled with `agbcc` and put together by one Python build script. Python 3.11 or newer for tools and tests. Delivered as a UPS patch. The design tools in `devtools/` are plain Python with nothing to install.

**Commands:** (all run and checked in Milestone 0. `GAME` is the path of a clean US copy, which is never in the repository)

- Install: see `arena/build-steps/README.md` in the private project files. The steps stay out of this repository. The simulator needs nothing
- Build: `python3 game/build.py GAME`
- Everything below at once: `python3 game/check.py GAME`, or `--no-game` without a copy
- Test: `python3 game/check.py GAME test_foundation` for one file
- Lint / format: `ruff check` and `ruff format`
- Type check: `mypy`
- Simulator: `cd devtools/fightsim && python3 encore.py` to run, `python3 -m unittest` to test (about two minutes)

**Layout:**

- `docs/DESIGN.md` - the design, its status, the behaviors (B-numbers) and the milestones
- `docs/SIGNOFF.md` - what is left for Tyler to choose, and what the first real fight holds
- `docs/arena/` - one page per system. `docs/arena/classes/` is generated, see its first lines
- `docs/devtools/` - simulator reports, each with its method
- `docs/log/` - one small file per session or milestone
- `docs/BUILD_PLAN.md` - the order of building version 1, and how pieces and pull requests fit together
- `docs/QUESTIONS.md`, `docs/ART.md` - choices made for Tyler to review at the end, and stand-in art to replace
- `game/` - the hack. `game/README.md` says how a piece plugs in
- `devtools/fightsim/` - the balance simulator and its tests. A design tool, not hack code
- `spikes/` - spike code, never merged as it is

**Conventions:**

- In design pages, **Decided** means Tyler said so, with the quote and date. Everything else is marked as a proposal.
- Every simulator result states its control, what varied, the margin, the blind spots and what would count as balanced.
- Plain words and short sentences in anything Tyler reads.
- `docs/DECISIONS.md` has the newest entry on top.
- Changes to documents alone don't run the tests in CI.

**Gotchas:**

- **Never commit a ROM, a patch, or any file from the game, and never share a ROM.** `.gitignore` blocks them. A finished version's patch goes on the GitHub releases page, by Tyler's hand. Check before every commit.
- Never delete the branch `claude/project-thread-3jmiwd`. It holds the shelved siege prototype, which is also the reference for the build and test method.
- The game has room for 49 new kinds of item, and the design uses 45. Count before adding one.
- The game keeps one condition per unit. Several troubles at once need storage of our own.
- All 127 class slots are taken. Each arena class takes over the slot of the class it looks like.
