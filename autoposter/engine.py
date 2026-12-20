"""Durable SQLite social auto-posting queue with human-paced safety guards and circuit breaker."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

URL_RE = re.compile(r"https?://[^\s]+", re.IGNORECASE)


def utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def evaluate_post_safety(post: dict[str, Any], grid: dict[str, Any]) -> tuple[bool, list[str]]:
    """Fail-closed content and platform-safety checker."""
    cfg = grid["safety"]
    reasons: list[str] = []
    channel = str(post.get("channel", "")).strip()
    body = str(post.get("body", "")).strip()
    if not body:
        reasons.append("empty_body")
    if channel not in set(grid.get("channels", [])):
        reasons.append(f"unsupported_channel:{channel}")
    if channel in set(cfg.get("require_link_free_main_post_channels", [])) and URL_RE.search(body):
        reasons.append("link_in_link_free_channel_main_post")
    low = body.lower()
    for term in cfg.get("forbidden_terms", []):
        if str(term).lower() in low:
            reasons.append(f"forbidden_term:{term}")
    return len(reasons) == 0, reasons


class DurablePostQueue:
    """Atomic SQLite durable queue supporting approval gates, idempotency, and circuit-breaker pause."""

    def __init__(self, db_path: Path, grid: dict[str, Any]) -> None:
        self.db_path = db_path
        self.grid = grid
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS post_jobs (
                    job_key TEXT PRIMARY KEY,
                    account_id TEXT NOT NULL,
                    channel TEXT NOT NULL,
                    body TEXT NOT NULL,
                    first_comment_cta TEXT NOT NULL,
                    status TEXT NOT NULL,
                    approved INTEGER NOT NULL,
                    attempts INTEGER NOT NULL,
                    last_error TEXT NOT NULL,
                    created_utc TEXT NOT NULL,
                    updated_utc TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS circuit_breakers (
                    account_id TEXT PRIMARY KEY,
                    paused INTEGER NOT NULL,
                    reason TEXT NOT NULL,
                    updated_utc TEXT NOT NULL
                )
                """
            )

    def enqueue(self, account_id: str, channel: str, body: str, first_comment_cta: str = "") -> dict[str, Any]:
        ok, reasons = evaluate_post_safety({"channel": channel, "body": body}, self.grid)
        if not ok:
            return {"accepted": False, "reasons": reasons}
        now = utc_now_iso()
        job_key = hashlib.sha256(f"{account_id}|{channel}|{body}".encode("utf-8")).hexdigest()[:16]
        require_approval = bool(self.grid["safety"]["approval_required_default"])
        status = "draft_pending_approval" if require_approval else "approved"
        approved = 0 if require_approval else 1
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO post_jobs
                (job_key, account_id, channel, body, first_comment_cta, status, approved, attempts, last_error, created_utc, updated_utc)
                VALUES (?, ?, ?, ?, ?, ?, ?, 0, '', ?, ?)
                """,
                (job_key, account_id, channel, body, first_comment_cta, status, approved, now, now),
            )
        return {"accepted": True, "job_key": job_key, "status": status}

    def approve(self, job_key: str) -> bool:
        now = utc_now_iso()
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE post_jobs SET approved = 1, status = 'approved', updated_utc = ? WHERE job_key = ? AND status = 'draft_pending_approval'",
                (now, job_key),
            )
            return cur.rowcount > 0

    def trip_circuit_breaker(self, account_id: str, reason: str) -> None:
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO circuit_breakers VALUES (?, 1, ?, ?)",
                (account_id, reason, now),
            )

    def dispatch_next(self, account_id: str, dry_run: bool = True) -> dict[str, Any]:
        with self._connect() as conn:
            cb = conn.execute(
                "SELECT paused, reason FROM circuit_breakers WHERE account_id = ?", (account_id,)
            ).fetchone()
            if cb and int(cb["paused"]) == 1:
                return {"dispatched": False, "reason": f"circuit_breaker_open:{cb['reason']}"}

            today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
            sent_today = conn.execute(
                "SELECT COUNT(*) AS c FROM post_jobs WHERE account_id = ? AND status = 'dispatched' AND updated_utc LIKE ?",
                (account_id, f"{today}%"),
            ).fetchone()["c"]
            cap = int(self.grid["safety"]["max_posts_per_account_per_day"])
            if int(sent_today) >= cap:
                return {"dispatched": False, "reason": "daily_account_cap_reached"}

            row = conn.execute(
                "SELECT * FROM post_jobs WHERE account_id = ? AND status = 'approved' AND approved = 1 ORDER BY created_utc ASC LIMIT 1",
                (account_id,),
            ).fetchone()
            if row is None:
                return {"dispatched": False, "reason": "no_approved_jobs"}

            now = utc_now_iso()
            new_status = "dispatched_dry_run" if dry_run else "dispatched"
            conn.execute(
                "UPDATE post_jobs SET status = ?, attempts = attempts + 1, updated_utc = ? WHERE job_key = ?",
                (new_status, now, row["job_key"]),
            )
            return {
                "dispatched": True,
                "dry_run": dry_run,
                "job_key": row["job_key"],
                "channel": row["channel"],
                "body": row["body"],
                "first_comment_cta": row["first_comment_cta"],
                "status": new_status,
            }
