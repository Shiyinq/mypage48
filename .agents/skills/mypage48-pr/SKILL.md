---
name: mypage48-pr
description: Prepare, create, or update the dev-to-main pull request for Shiyinq/mypage48. Use for English PR titles and descriptions, reviewing the full GitHub diff, and reporting validation. Never merge; production tagging is handled by mypage48-release.
---

# MyPage48 pull requests

1. Confirm `origin` points to `Shiyinq/mypage48`. Fetch both remote branches (`git fetch origin main dev`). Use the published refs to match what GitHub will review, not unpushed local work:
   ```bash
   git rev-list --left-right --count origin/main...origin/dev
   git --no-pager log --oneline origin/main..origin/dev
   git --no-pager diff --stat origin/main...origin/dev
   ```
   If local `dev` differs from `origin/dev`, flag it. Do not push without authorization. If `main` has commits absent from `dev`, flag the divergence without rebasing or merging automatically.
2. Read the relevant diff and `AGENTS.md`. Write an English, sentence-case title covering the actual scope, without a conventional-commit prefix. Use [the PR body template](templates/pr-body.md). Summarize only affected areas: FastAPI (`src/`), SvelteKit (`frontend/`), scraper (`scraper/`), recorder and GDrive uploads (`recorder/`), deployment, or docs. Include relevant environment, migration, and rollout steps; never expose secrets.
3. Validate what changed. For backend tests, follow the `mypage48-be-test` skill and note if MongoDB or MinIO are unavailable. For frontend changes, follow the `mypage48-fe-check` skill. For scraper or recorder changes, inspect the component's docs and run relevant local checks without touching production. `make check` covers backend and frontend; only report checks actually run, and distinguish local results from GitHub CI.
4. Check for an existing open PR with `gh pr list --repo Shiyinq/mypage48 --state open --base main --head dev`. Only when asked, create it with `gh pr create --repo Shiyinq/mypage48 --base main --head dev --title '<title>' --body-file '<temp-file>'`, or update the verified open PR with `gh pr edit`. Keep the temporary body outside the worktree and remove it when done. Verify the PR URL, title, state, base, head, and body with `gh pr view`; check CI with `gh pr checks`.

Never approve, merge, or enable auto-merge. Do not delete branches as part of PR work. The maintainer merges manually; only use `mypage48-release` when asked to release after the merge.
