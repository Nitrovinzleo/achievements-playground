# GitHub Achievements Evaluation Engine & Architecture

This document provides a technical specification of how GitHub evaluates, calculates, and assigns Profile Achievements.

---

## 1. Event Ingestion Pipeline

GitHub achievements are not awarded instantaneously upon user interactions in high-load scenarios. They flow through an asynchronous event bus:

```mermaid
flowchart LR
    A[User Action: PR / Discussion / Star] --> B[Internal GitHub Event Bus]
    B --> C[Asynchronous Worker Queue]
    C --> D[Achievement Evaluation Rules]
    D --> E[User Profile Cache Invalidation]
    E --> F[Public Profile Badge Display]
```

### Invalidation Latency
- **Direct REST/GraphQL triggers** (Quickdraw, YOLO, Galaxy Brain): Typically updated within 1 to 5 minutes.
- **Git commit trailer scans** (Pair Extraordinaire): Scans the commit tree on merge into the default branch. May take 12 to 48 hours depending on background queue depth.
- **Star counts & Sponsorships** (Starstruck, Public Sponsor): Periodic hourly synchronization with anti-fraud/Sybil detection passes.

---

## 2. Badge Rules & Edge Cases

### 🧠 Galaxy Brain
- **Trigger**: Answer marked as accepted on GitHub Discussions in a repository with Discussions enabled.
- **Constraint**: Self-accepted answers (`author == question_author`) are ignored by the evaluation worker.
- **Tiers**: Base (2), Bronze (8), Silver (16), Gold (32).

### 🦈 Pull Shark
- **Trigger**: Pull request merged into the default branch (`main` or `master`).
- **Constraint**: Closing a PR without merging does NOT count. Merge method (`merge`, `squash`, or `rebase`) does not affect eligibility.
- **Tiers**: Base (2), Bronze (16), Silver (128), Gold (1024).

### 🤝 Pair Extraordinaire
- **Trigger**: Merged PR containing a commit with the Git `Co-authored-by:` trailer.
- **Format**:
  ```text
  Co-authored-by: Name <username@users.noreply.github.com>
  ```
- **Constraint**: The badge is awarded to the **credited co-author**, not the primary author of that specific commit.

### ⭐ Starstruck
- **Trigger**: Public repository reaches milestone star count from unique, non-flagged GitHub accounts.
- **Tiers**: Base (16), Bronze (128), Silver (512), Gold (4096).
- **Security**: Heavily guarded by GitHub's bot/Sybil heuristic detection. Rapid star spikes from throwaway accounts trigger spam filters.

---

## 3. Best Practices for Automated Sandboxes

When testing GitHub APIs and achievement triggers:
1. **Pacing**: Introduce a minimum delay of 1 to 2 seconds between API mutations to prevent secondary rate limits (`HTTP 429 / 403`).
2. **Conventional Commits**: Ensure commits reflect standard semantic structures (`feat`, `fix`, `docs`, `refactor`) with varied scopes.
3. **Atomic State Storage**: Persist progress locally in structured JSON with date-locking to ensure idempotent execution.
