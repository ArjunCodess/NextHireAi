# Merging & Review Rules — NextHire AI

1. **Star requirement (live API check):**
   Contributors must have a verified ⭐ star on **`Kuldeeep18/NextHireAi`** (checked case-insensitively against paginated `repos/Kuldeeep18/NextHireAi/stargazers`) before issue assignment, CI approval (when workflows exist), or PR merge.

2. **Issue-first & active-hold policy:**
   - Every feature/fix PR must reference an open issue assigned to the PR author (`Closes #<id>` or `Fixes #<id>` in the PR body).
   - **One open assigned issue at a time** per contributor. Requesting `/assign` on another open unassigned issue while holding one without an open PR switches assignment to the new issue.
   - Stale holds inactive for **>24 hours** with no open linked PR may be unassigned and reopened for other contributors.

3. **SWoC Pre-Merge Labels (MANDATORY BEFORE MERGE):**
   - Apply exact lowercase **`swoc`** AND **exactly one** difficulty label before merging:
     - `level 1` — small documentation updates, `.gitignore`/config fixes, single-file bug fixes
     - `level 2` — multi-file bug fixes, auth/OAuth/input hardening, unit test coverage
     - `level 3` — CSRF & security headers, persistent interview session store, rate limiting, architectural refactors
   - Never use capitalized/variant labels (`SWoC`, `SWOC`, `level1`) or stack multiple `level X` labels on a single PR/issue.
   - Never re-label a PR to a higher difficulty tier after review just to inflate points.

4. **SWoC Merge Holds & Daily Cap:**
   - If a contributor requests a **SWoC hold** (such as holding merge until **January 1, 2027**), leave the reviewed PR open (or Draft if preferred by the author) and **do not merge early** unless the contributor explicitly asks to merge now.
   - Maximum **2 merged PRs per contributor per UTC day** in this repository.

5. **PR Review & CI Hygiene:**
   - Target branch must be **`main`**.
   - Never approve `action_required` workflow runs on fork PRs without first inspecting `.github/` edits in the PR diff.
   - Verify all checks pass and confirm zero secrets, API keys, OTP prints, `.env`, `flask_session/`, `uploads/`, or SQLite DB binaries are introduced.
   - Confirm the linked issue transitions to **`closed`** after merge.
