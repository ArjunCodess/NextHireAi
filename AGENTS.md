# NextHire AI Agent Instructions

Read [MERGING_RULES.md](MERGING_RULES.md) before triaging issues, reviewing PRs, or merging.

## Repository Settings
- **Repository:** `Kuldeeep18/NextHireAi`
- **Target branch:** `main`
- **Required CI checks:** `SWoC Pre-Merge Label Check` (plus project test/lint CI once added via `#2`)
- **Auto-merge:** **Disabled** — every PR requires maintainer/agent diff review, star verification, label check, and SWoC timeline verification (no blind auto-merge).

## Key Rules
- **Stargazer gate:** Always check live paginated stargazers (`gh api --paginate repos/Kuldeeep18/NextHireAi/stargazers --jq ".[].login"`), case-insensitively, before assigning issues or merging PRs.
- **Pre-merge SWoC labels:** Apply exact lowercase `swoc` + **exactly one** of `level 1`, `level 2`, or `level 3` **before** merging (never inflate difficulty or use variants like `SWoC` or `level1`).
- **SWoC merge holds:** Respect explicit hold requests (e.g., holding merge until **January 1, 2027** for **SWoC Season 7**). Never merge a held PR early unless the author explicitly asks to merge sooner.
- **Issue-first & holds:** One open assigned issue per contributor at a time; auto-switch if requesting another open unassigned issue without an open PR; release after 24h with no open linked PR.
- **Daily cap:** Maximum **2 merged PRs per contributor per UTC day** in this repository.
- **Code review checks:** Review full diffs for `@require_auth` / per-user ownership (`user_id` checks on CVs, analyses, interviews — no IDOR), OAuth `oauth_state` CSRF validation, CSRF tokens on state-changing routes, DOM XSS (`innerHTML`), SQLite connection leaks / path traversal (`UPLOAD_FOLDER`, `DATABASE_PATH`), JSON payload guards, and never printing OTPs/secrets/API keys.
- **Runtime files:** Reject commits adding `.env`, `flask_session/`, `uploads/`, `*.db`, or `*.backup*` files.
- **Post-merge & safety:** Verify linked issues close. Never commit, print, or post secrets, API keys, OTPs, tokens, or credentials.
