# Pull Shark Gold & Pair Extraordinaire Automation Guide

This guide explains how the long-running daily scheduler and cross-platform batch runner work so you can reach **Pull Shark Gold (1,024 PRs)** and **Pair Extraordinaire Gold (48 co-authored PRs)** safely without hitting GitHub secondary rate limits.

---

## 1. How It Works Under the Hood

Instead of cloning and pushing branches via local `git` commands (which is slow and noisy), both scripts use the **GitHub Git Data REST API** directly:

1. Read the current `HEAD` commit SHA of `main` (`GET /git/ref/heads/main`).
2. Create a lightweight blob (`POST /git/blobs`) and tree (`POST /git/trees`) using varied conventional-commit paths (`cli/`, `src/`, `docs/`, `tests/`, `configs/`).
3. Create a commit (`POST /git/commits`), optionally appending a `Co-authored-by:` trailer so each merged PR counts toward **both** Pull Shark and Pair Extraordinaire.
4. Create a temporary branch (`POST /git/refs`), open a Pull Request (`POST /pulls`), merge it (`PUT /pulls/{number}/merge`), and immediately delete the temporary branch (`DELETE /git/refs/heads/{branch}`) to keep the repository clean.

---

## 2. Option A — Cross-Platform Batch Runner (Python 3)

Script: [`scripts/pull-shark-batch.py`](../scripts/pull-shark-batch.py)

Ideal for running controlled batches on Windows, macOS, or Linux (no external dependencies required — Python 3 standard library only).

### Basic Usage
```bash
# Authenticate via GITHUB_TOKEN or Git Credential Manager
export GITHUB_TOKEN="ghp_xxx"

python scripts/pull-shark-batch.py \
  --owner YOUR_USER \
  --repo YOUR_SANDBOX_REPO \
  --count 80
```

### Combined Pull Shark + Pair Extraordinaire + Auto-Stop on Gold
```bash
python scripts/pull-shark-batch.py \
  --owner YOUR_USER \
  --repo YOUR_SANDBOX_REPO \
  --count 100 \
  --coauthor-name FriendHandle \
  --coauthor-email "12345678+FriendHandle@users.noreply.github.com" \
  --stop-on-gold
```

> **Tip:** Always use GitHub's noreply email format (`<user_id>+<username>@users.noreply.github.com`) for `Co-authored-by:` trailers so personal email addresses are never exposed in public git history.

---

## 3. Option B — Automated Daily Scheduler (Windows PowerShell)

Script: [`scripts/pull-shark-daily.ps1`](../scripts/pull-shark-daily.ps1)

Spreads the 1,024 PRs automatically across ~12–13 days (e.g., 80 PRs/day at Windows logon):
- Tracks progress in `state.json` (`LastRunDate`, `TotalMergedPRs`) so it runs **at most once per calendar day**.
- Resolves your GitHub token automatically from **Git Credential Manager** (or `GITHUB_TOKEN`).
- Pauses cleanly if GitHub returns HTTP `403` / `429`.
- **Automatically disables its own Windows Scheduled Task** once `TargetPRs` (1,025) is reached.

### Register the Windows Scheduled Task
```powershell
$scriptPath = (Resolve-Path ".\scripts\pull-shark-daily.ps1").Path
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument `
  "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$scriptPath`" -RepoOwner YOUR_USER -RepoName YOUR_SANDBOX_REPO -DailyBatch 80 -TargetPRs 1025 -StartupDelaySeconds 30"

$trigger = New-ScheduledTaskTrigger -AtLogOn
Register-ScheduledTask -TaskName "PullSharkDailyGold" -Action $action -Trigger $trigger -Description "Daily paced PR automation for Pull Shark Gold"
```

### Clean Up & Uninstall After Reaching Gold
Once your badges unlock, unregister the task completely:
```powershell
Unregister-ScheduledTask -TaskName "PullSharkDailyGold" -Confirm:$false
```

---

## 4. Important Notes & Best Practices

- **Active PR Count vs. Deleted Repos:** GitHub's Pull Shark evaluator counts active merged PRs. If old repositories were deleted, you may need to base your target count on your live GitHub search count (`is:pr is:merged author:YOUR_USER`).
- **Async Badge Latency:** Pull Shark Gold typically updates within seconds to minutes once the 1,024th active PR is merged. **Pair Extraordinaire** tiers (Bronze/Silver/Gold) are processed in background batches and commonly take **24 to 72 hours** to appear.
- **Security:** Always revoke any temporary Personal Access Tokens in [github.com/settings/tokens](https://github.com/settings/tokens) after finishing your sandbox runs.
