---
name: mypage48-release
description: Tag and monitor a MyPage48 production deployment on Shiyinq/mypage48 after the dev-to-main PR is merged. Use for choosing a date-based tag, validating its target on main, and checking the tag-triggered deploy workflow for the website and Recorder48.
---

# MyPage48 production releases

Pushing a `v*` tag to `Shiyinq/mypage48` triggers **Production Deployment** (`.github/workflows/deploy.yml`). Treat it as a production change, not just a GitHub release. The workflow does not publish a GitHub Release, generate release notes, or attach binaries; do not create those unless separately requested.

## Verify before tagging

1. Confirm `origin` points to `Shiyinq/mypage48`. Inspect the intended PR with `gh pr view <number> --repo Shiyinq/mypage48 --json state,baseRefName,headRefName,headRepositoryOwner,mergedAt,mergeCommit`. Require `MERGED`, base `main`, and head `dev` from this repo. If not, stop. Never approve, merge, or enable auto-merge. PR work belongs to `mypage48-pr`.
2. Run `git fetch origin main --tags`. Verify the exact PR merge SHA with `git merge-base --is-ancestor <sha> origin/main`. If `origin/main` is already ahead, flag it and confirm the intended release target before deploying an older commit. Never tag `dev` HEAD.
3. Follow the existing date format: `vYYYY.M.D` without zero padding; for another release that day use the next unused suffix (`.1`, `.2`, …). Check existing local and remote tags (`git tag --list '<date-tag>*'` and `git ls-remote --tags origin 'refs/tags/<date-tag>*'`). Treat a failed lookup as an error, not proof the name is free.
4. Only when the user asks to deploy, create a lightweight tag with `git tag <tag> <sha>` and push just that tag with `git push origin refs/tags/<tag>`. Never force-push, move, or delete a published tag. If the push result is uncertain, verify the remote tag before retrying.

## Monitor and verify

- Find the exact run with `gh run list --repo Shiyinq/mypage48 --workflow deploy.yml --branch <tag> --event push`. Confirm the run matches the tag and target SHA, then inspect the jobs with `gh run view <id> --json status,conclusion,jobs` or monitor with `gh run watch <id> --exit-status` using a bounded timeout.
- The workflow compares against the previous reachable tag from the target's parent. Changes under `recorder/` trigger the recorder deployment (dependency install and restart/status checks for `mypage48-record`, `mypage48-upload`, and `mypage48-theater`); changes outside `recorder/` trigger the website deployment via Docker Compose. Both can run. With no previous tag, both are expected to run. Report skipped jobs separately from successful deployments.
- If the website deployed, check `https://mypage48.com` and follow `docs/DEPLOYMENT.md` for troubleshooting and health checks. If any job fails, inspect `gh run view <id> --log-failed` and report the affected component. Do not dispatch another production run, change server state, or cut another tag without user authorization.
