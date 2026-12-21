# human-pace-social-autoposter

Approval-gated, human-paced durable SQLite auto-posting queue with platform safety guards, link-free Facebook group enforcement, SHA-256 idempotency hashing, daily account caps, and an instant rate-limit circuit breaker.

## Why Build Safety-First Auto-Posting?

Empirical analysis of 4,800+ public AI community posts highlighted two key operational invariants:
1. Main posts in Facebook groups with external links suffer severe reach suppression compared to link-free discussion hooks paired with a `first_comment_cta` follow-up.
2. Unthrottled posting without an operator queue sign-off fence or circuit breaker triggers platform rate-limit restrictions.

## Features

- **Atomic SQLite Queue (`DurablePostQueue`):** Idempotent SHA-256 job keys (`account_id|channel|body`) and an explicit `draft_pending_approval -> approved -> dispatched` operator queue state machine.
- **Link-Free Main-Post Guard (`evaluate_post_safety`):** Blocks external URLs and disallowed spam phrases in link-free channels while preserving structured `first_comment_cta` text.
- **Instant Circuit Breaker (`trip_circuit_breaker`):** Halts all dispatches for an account immediately upon any platform warning or rate-limit signal.

## Quickstart

```bash
python3 -m autoposter.cli --demo
python3 -m unittest discover -s tests -v
```

## Continuous `0-100` Analog Priority & Hard Safety Fences

Upstream content-scoring pipelines should rank candidate drafts on continuous `0-100` Analog Signal Strength and Audience Fit scales before enqueueing them into `DurablePostQueue`, while `evaluate_post_safety()`, operator sign-off (`approve(job_key)`), daily caps (`max_posts_per_account_per_day`), and `circuit_breakers` act as non-bypassable structural dispatch fences.

## Reference Artifacts

- Agent Skill specification: [SKILL.md](SKILL.md)
- LLM context index: [llms.txt](llms.txt)
- Prior art & clean-room attribution: [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)

## Ecosystem, Live Browser Playgrounds & Hosted Org Brain

- **Open-Core Analog Org Brain Generator:** [Amarel-Taylor-Scott/org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator)
- **Zero-Upload Browser Playgrounds:** [amarel-taylor-scott.github.io/playgrounds](https://amarel-taylor-scott.github.io/playgrounds/)
- **Free Zero-Login Policy Contradiction Shield:** [teleionlabs.com/grader](https://teleionlabs.com/grader)
- **Managed Multi-Workspace Analog `0-100` Org Brain:** [teleionlabs.com/pricing](https://teleionlabs.com/pricing)

## License

Licensed under the [MIT License](LICENSE).
