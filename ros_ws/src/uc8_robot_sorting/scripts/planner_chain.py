"""Ordered planner chain: try each planner id until one succeeds.

Pure Python, no ROS imports, so it can be unit tested without ROS.
"""
from dataclasses import dataclass
from typing import Any, Callable, List, Optional, Tuple

# Ids as used by experiments/week08/planner_benchmark.py (set_planner_id).
PLANNER_CHAIN = ["RRTConnect", "BiTRRT"]

# A different planner cannot fix an invalid start or goal.
STOP_OUTCOMES = ("start_invalid", "goal_invalid")


@dataclass
class AttemptResult:
    outcome: str
    plan: Optional[Any]
    seconds: float


@dataclass
class ChainResult:
    success: bool
    plan: Optional[Any]
    planner_used: str
    outcome: str
    attempts: List[Tuple[str, str, float]]


def run_chain(plan_once: Callable[[str], AttemptResult],
              planner_ids: List[str]) -> ChainResult:
    attempts = []
    last_outcome = "other"
    for pid in planner_ids:
        r = plan_once(pid)
        attempts.append((pid, r.outcome, r.seconds))
        if r.outcome == "success":
            return ChainResult(True, r.plan, pid, "success", attempts)
        last_outcome = r.outcome
        if r.outcome in STOP_OUTCOMES:
            break
    return ChainResult(False, None, "", last_outcome, attempts)
