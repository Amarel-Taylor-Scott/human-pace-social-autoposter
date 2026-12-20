"""CLI entrypoint for human-pace-social-autoposter."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from autoposter.engine import DurablePostQueue


def main() -> int:
    parser = argparse.ArgumentParser(description="Approval-gated, human-paced social auto-posting queue.")
    parser.add_argument("--db", default="/tmp/autoposter_demo.sqlite")
    parser.add_argument("--grid", default="config/autoposter_grid.json")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()

    grid = json.loads(Path(args.grid).read_text(encoding="utf-8"))
    q = DurablePostQueue(Path(args.db), grid)
    if args.demo:
        enq = q.enqueue(
            account_id="acct_01",
            channel="facebook_group",
            body="Is your AI agent workflow saving real hours or creating more cleanup work?",
            first_comment_cta="Reply PLAYBOOK if you want the free link-free checklist.",
        )
        if enq.get("accepted"):
            q.approve(enq["job_key"])
        res = q.dispatch_next("acct_01", dry_run=True)
        print(json.dumps({"enqueued": enq, "dispatch": res}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
