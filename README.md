# human-pace-social-autoposter

Approval-gated, human-paced durable SQLite auto-posting queue with platform safety guards, link-free Facebook group enforcement, idempotency hashing, daily account caps, and an instant rate-limit circuit breaker.

## Why Build Safety-First Auto-Posting?
Empirical analysis of 4,800+ public AI community posts showed two strict rules:
1. Main posts in Facebook groups with external links suffer severe reach suppression vs link-free discussion hooks paired with a first-comment or DM CTA.
2. Unthrottled posting without an approval gate or circuit breaker triggers platform restrictions.

## Features
- **Atomic SQLite Queue (`DurablePostQueue`):** Idempotent SHA-256 job keys, explicit `draft_pending_approval -> approved -> dispatched` state machine.
- **Link-Free Main-Post Guard:** Automatically blocks external URLs in link-free channels while allowing structured `first_comment_cta` follow-ups.
- **Instant Circuit Breaker:** Halts all dispatches for an account on any platform warning or rate limit.

## Quickstart
```bash
python3 -m autoposter.cli --demo
python3 -m unittest discover -s tests -v
```

---

## Ecosystem & Related Work

Built as part of the open tooling suite by **Taylor Amarel** / **Teleion Labs**:

- **Hosted Multi-Agent Org-Brain:** [teleionlabs.com](https://teleionlabs.com)
- **Public Benchmarks & Portfolio:** [benchmarks.teleionlabs.com/portfolio/](https://benchmarks.teleionlabs.com/portfolio/)
- **AI Prompting & Workflows Newsletter:** [luxeprompting.com](https://luxeprompting.com)
- **Company & Market Research Briefings:** [lotsofcompanies.com](https://lotsofcompanies.com)

Licensed under the [MIT License](LICENSE).
