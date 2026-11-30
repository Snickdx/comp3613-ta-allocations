"""Auto-select a TA for a course under a named policy mode."""

from __future__ import annotations

from typing import Any

from app.services.constants import WEEKLY_HOUR_CAP

MODES = ("experience_first", "least_loaded", "round_robin")


def auto_select_ta(
    *,
    mode: str,
    course: dict[str, Any],
    tas: list[dict[str, Any]],
    experience: set[tuple[int, int]],
    load_by_ta: dict[int, int],
    budget_remaining: int,
    hours: int,
    round_robin_cursor: int = 0,
) -> dict[str, Any]:
    """Pick one TA id for the course."""
    if hours <= 0:
        return {"ok": False, "error": "hours must be positive"}

    if mode == "least_loaded" and hours > budget_remaining:
        return {"ok": False, "error": "exceeds department budget"}

    candidates = list(tas)
    if not candidates:
        return {"ok": False, "error": "no TAs"}

    if mode == "experience_first":
        experienced = [
            t
            for t in candidates
            if (t["id"], course["id"]) in experience
        ]
        pool = experienced if experienced else []
        if not pool:
            return {"ok": False, "error": "no experienced TA"}
        pool.sort(key=lambda t: load_by_ta.get(t["id"], 0), reverse=True)
        chosen = pool[0]
        return {
            "ok": True,
            "ta_id": chosen["id"],
            "mode": mode,
            "reason": "experienced",
        }

    if mode == "least_loaded":
        ordered = sorted(candidates, key=lambda t: load_by_ta.get(t["id"], 0))
        chosen = ordered[0]
        return {
            "ok": True,
            "ta_id": chosen["id"],
            "mode": mode,
            "reason": "lowest current load",
            "projected_load": load_by_ta.get(chosen["id"], 0) + hours,
            "cap": WEEKLY_HOUR_CAP,
        }

    if mode == "round_robin":
        idx = round_robin_cursor % len(candidates)
        chosen = candidates[idx]
        return {
            "ok": True,
            "ta_id": chosen["id"],
            "mode": mode,
            "reason": "round robin index",
            "next_cursor": idx + 1,
        }

    return {
        "ok": True,
        "ta_id": candidates[0]["id"],
        "mode": mode or "unknown",
        "reason": "fallback first TA",
    }
