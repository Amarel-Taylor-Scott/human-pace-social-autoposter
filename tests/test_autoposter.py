import json
import tempfile
import unittest
from pathlib import Path

from autoposter.engine import DurablePostQueue, evaluate_post_safety


class AutoposterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.grid = json.loads(Path("config/autoposter_grid.json").read_text(encoding="utf-8"))
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.queue = DurablePostQueue(Path(self.tmp.name) / "q.sqlite", self.grid)

    def test_blocks_links_in_facebook_group_main_post(self) -> None:
        ok, reasons = evaluate_post_safety(
            {"channel": "facebook_group", "body": "Check out https://example.com right now"}, self.grid
        )
        self.assertFalse(ok)
        self.assertIn("link_in_link_free_channel_main_post", reasons)

    def test_approval_gate_and_circuit_breaker(self) -> None:
        res = self.queue.enqueue("acct_a", "facebook_group", "What single automation saved you 5+ hours this week?")
        self.assertTrue(res["accepted"])
        # Cannot dispatch before explicit approval
        d0 = self.queue.dispatch_next("acct_a", dry_run=True)
        self.assertFalse(d0["dispatched"])
        # Approve and dispatch cleanly
        self.assertTrue(self.queue.approve(res["job_key"]))
        d1 = self.queue.dispatch_next("acct_a", dry_run=True)
        self.assertTrue(d1["dispatched"])
        # Circuit breaker halts immediately on rate limit warning
        res2 = self.queue.enqueue("acct_a", "bluesky", "Shipping a clean durable SQLite queue today.")
        self.queue.approve(res2["job_key"])
        self.queue.trip_circuit_breaker("acct_a", "platform_rate_limit_warning")
        d2 = self.queue.dispatch_next("acct_a", dry_run=True)
        self.assertFalse(d2["dispatched"])
        self.assertIn("circuit_breaker_open", d2["reason"])


if __name__ == "__main__":
    unittest.main()
