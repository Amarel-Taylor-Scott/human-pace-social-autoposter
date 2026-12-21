---
name: human-pace-social-autoposter
description: Pure-stdlib durable SQLite social dispatch queue with human-in-the-loop operator sign-off, link-free channel enforcement, SHA-256 idempotency, daily account caps, and an instant rate-limit circuit breaker.
---

# human-pace-social-autoposter

Use this skill to stage, safety-check, operator-review, and pace outbound social posts across channels (`facebook_group`, `facebook_page`, `bluesky`, `pinterest`, `youtube_shorts`) inside an ACID SQLite durable queue with dry-run defaults and per-account circuit breakers.

## Guarantees and Scope

- Pure Python 3.10+ standard library (`sqlite3`, `hashlib`, `datetime`, `json`, `re`, `argparse`, `pathlib`): zero third-party dependencies and zero implicit network calls (`dispatch_next(..., dry_run=True)` defaults to dry-run).
- Grid-parameterized (`config/autoposter_grid.json`): operator queue sign-off default, link-free channel list, `max_posts_per_account_per_day`, `min_seconds_between_posts`, `max_retry_attempts`, `forbidden_terms`, and allowed `channels` live in declarative JSON.
- Fail-closed structural fences: rejects empty bodies, unsupported channels, external URLs in link-free channels, and disallowed spam phrases before SQLite insertion; blocks dispatch whenever an account's circuit breaker is open or daily quota is reached.

## Deterministic CLI Workflow

```bash
# 1. Execute an end-to-end dry-run enqueue -> operator sign-off -> dispatch cycle
python3 -m autoposter.cli --demo --db /tmp/autoposter_demo.sqlite --grid config/autoposter_grid.json

# 2. Inspect queue tables directly with stdlib sqlite3
python3 -c "import sqlite3; c = sqlite3.connect('/tmp/autoposter_demo.sqlite'); print([dict(r) for r in c.execute('SELECT job_key, channel, status FROM post_jobs').fetchall()])"

# 3. Run the deterministic unit test suite
python3 -m unittest discover -s tests -v
```

## Continuous `0-100` Analog Signal & Queue Priority Calibration

Separate **continuous `0-100` editorial prioritization** from **hard structural dispatch safety**:

| Layer | Scale / Mechanism | Operational Role |
| --- | --- | --- |
| Upstream Editorial Signal | `0 - 100` continuous score | Rank candidate hooks by audience pain-intent, topic freshness, and discussion quality before enqueueing top drafts |
| `evaluate_post_safety()` | Structural fail-closed check | Rejects URLs in `facebook_group` main posts, unsupported channels, and `forbidden_terms` |
| Operator Queue Fence | `draft_pending_approval` -> `approve(job_key)` | Holds staged drafts until explicit human operator review |
| `trip_circuit_breaker()` | Instant per-account halt | Freezes all dispatches (`circuit_breaker_open:<reason>`) on any rate-limit or warning signal |

## Reference Files

- Overview and quickstart: [README.md](README.md)
- Default safety and pacing grid: [config/autoposter_grid.json](config/autoposter_grid.json)
- LLM discovery manifest: [llms.txt](llms.txt)
- Prior art and originality notice: [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)
- License terms: [LICENSE](LICENSE)
