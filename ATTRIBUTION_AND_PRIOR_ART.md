# Attribution, Prior Art, and Originality Notice

This repository contains **original, clean-room Python standard library implementations** released under the MIT License ([LICENSE](LICENSE)). No third-party source code, browser-automation wrappers, or proprietary social-platform SDKs are copied or vendored into `autoposter/` or `config/`.

| Concept Used | Foundational Author(s) / Standard | Reference | Our Implementation |
| --- | --- | --- | --- |
| Circuit Breaker Fault-Isolation Pattern | M. T. Nygard (2007) | *Release It!: Design and Deploy Production-Ready Software* | Persistent per-account pause latch (`circuit_breakers` table and `trip_circuit_breaker()`) in `autoposter/engine.py`. |
| Content-Addressed Idempotency Keys | NIST | FIPS 180-4 (SHA-256) | Deterministic 16-hex-char SHA-256 `job_key` over `account_id|channel|body` with SQLite `INSERT OR IGNORE` deduplication in `DurablePostQueue.enqueue()`. |
| ACID Relational Queue State Machine | R. Hipp (SQLite) | Public-domain SQLite transactional storage engine | Atomic `draft_pending_approval -> approved -> dispatched` transitions and daily quota queries in `autoposter/engine.py`. |

Please report any missing attribution or license notice issue via the repository issue tracker.
