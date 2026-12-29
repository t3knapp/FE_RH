# 2026-12-29: Tests skip document changes

- Changed `.github/workflows/ci.yml` so the fight simulator tests no longer run when only documents change. They still run when the class stats in `docs/arena/classes/data/` change.
- GitHub refused to start the tests on PR 32 because of billing on the account. This change uses fewer minutes but doesn't unblock them.
- Next: Tyler checks the GitHub billing page, then the tests on PR 32 are run again.
