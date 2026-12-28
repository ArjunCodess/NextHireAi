# Contributing to NextHire AI

Thanks for contributing to **NextHire AI** (`Kuldeeep18/NextHireAi`)! Please follow these steps so your **SWoC** pull request can be reviewed and merged smoothly:

## Quick Rules
1. **Star the repository:** Click ⭐ **Star** on `Kuldeeep18/NextHireAi` before requesting issue assignment or opening a PR.
2. **Claim one issue at a time:** Comment `/assign` (optionally with a brief plan) on an open unassigned issue. Only **one open assigned issue** per contributor is allowed at once. Issues with no linked open PR after **24 hours** may be released to other contributors.
3. **Branch from `main`:** Create a focused branch off the latest **`main`** branch (`git checkout -b fix/your-issue-slug`) and target **`main`** in your pull request.
4. **Link the issue:** Include `Closes #<issue_number>` or `Fixes #<issue_number>` in the PR description.
5. **SWoC Labels & Timelines:**
   - Maintainers apply `swoc` and one difficulty label (`level 1`, `level 2`, or `level 3`) before merging.
   - If you need your PR **held until January 1, 2027 (SWoC Season 7)**, state **`Hold merge until Jan 1, 2027 (SWoC)`** in the PR title or top of your PR description so it is not merged early.
6. **Keep commits clean:**
   - Never commit `.env`, API keys (`OPENROUTER_API_KEY`, `GEMINI_API_KEY`, etc.), `flask_session/`, `uploads/`, `*.db`, or debug OTP logs.
   - Run local checks / tests before pushing.

See [MERGING_RULES.md](MERGING_RULES.md) for maintainer review and merge criteria.
