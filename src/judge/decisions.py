"""Decision helpers on top of src.eval.calibration (shared with the calibration code).

The A/B mapping (make_mapping), verdict -> system name (to_system), judge decision
(judge_decisions) and council vote (council) live in src/eval/calibration.py so the
judge runs, the labelling sheets and the kappa report all use exactly the same logic.
"""

from __future__ import annotations

from src.eval.calibration import REVIEW, comparison_name, make_mapping, to_system  # noqa: F401

VERDICTS = ("A", "B", "tie", "review")


def consistent_decision(winner_r1: str, winner_r2: str) -> str:
    """Judge decision from rounds 1 and 2: the same winner (or tie) twice, else review."""
    if winner_r1 == winner_r2 and winner_r1 != REVIEW:
        return winner_r1
    return REVIEW


def is_conflict(winner_r1: str, winner_r2: str, winner_r3: str) -> bool:
    """Round 3 (reference visible) contradicts the consistent decision of rounds 1-2.

    Items where either side is 'review' are already flagged for human reading,
    so they are not counted as conflicts.
    """
    decision = consistent_decision(winner_r1, winner_r2)
    if decision == REVIEW or winner_r3 == REVIEW:
        return False
    return winner_r3 != decision
