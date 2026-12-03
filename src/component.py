import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def calculate_module_result(
    coursework_mark: float,
    exam_mark: float,
    cw_weight: float = 0.5,
    days_late: int = 0,
    has_extenuating_circumstances: bool = False,
) -> dict:
    """
    Calculates a student's final module mark, classification, and progression status.
    Applies late-submission capping unless extenuating circumstances are approved.
    """
    for name, mark in [("coursework_mark", coursework_mark), ("exam_mark", exam_mark)]:
        if isinstance(mark, bool) or not isinstance(mark, (int, float)):
            logger.error("Invalid type for %s: %s", name, type(mark).__name__)
            raise TypeError(f"{name} must be a number.")
        if mark < 0 or mark > 100:
            logger.warning("Out-of-range %s rejected: %s", name, mark)
            raise ValueError(f"{name} must be between 0 and 100.")

    if not (0.0 <= cw_weight <= 1.0):
        raise ValueError("cw_weight must be between 0.0 and 1.0.")

    if isinstance(days_late, bool) or not isinstance(days_late, int) or days_late < 0:
        raise ValueError("days_late must be a non-negative integer.")

    effective_cw = float(coursework_mark)
    if days_late > 0 and not has_extenuating_circumstances:
        if days_late <= 7:
            if effective_cw > 40.0:
                logger.info(
                    "Capping late coursework (%.1f) at 40.0 (%d days late)",
                    effective_cw,
                    days_late,
                )
                effective_cw = 40.0
        else:
            logger.warning("Coursework submitted %d days late -> recorded as 0.0", days_late)
            effective_cw = 0.0

    exam_weight = round(1.0 - cw_weight, 4)
    final_mark = round((effective_cw * cw_weight) + (float(exam_mark) * exam_weight), 2)

    if final_mark < 40.0:
        classification = "Fail"
        progression = "Reassessment Required"
    elif final_mark < 50.0:
        classification = "Third Class (3rd)"
        progression = "Pass - Proceed"
    elif final_mark < 60.0:
        classification = "Lower Second (2:2)"
        progression = "Pass - Proceed"
    elif final_mark < 70.0:
        classification = "Upper Second (2:1)"
        progression = "Pass - Proceed"
    else:
        classification = "First Class (1st)"
        progression = "Pass - Proceed"

    logger.info("Calculated final_mark=%.2f (%s)", final_mark, classification)
    return {
        "effective_coursework": effective_cw,
        "exam_mark": float(exam_mark),
        "final_mark": final_mark,
        "classification": classification,
        "progression": progression,
    }


def evaluate_cohort_file(input_path: str, output_path: str) -> list[dict]:
    """Reads student records from JSON, evaluates grades, and writes results to disk."""
    src = Path(input_path)
    if not src.exists():
        raise FileNotFoundError(f"Cohort file not found: {input_path}")

    records = json.loads(src.read_text(encoding="utf-8"))
    results = []
    for record in records:
        outcome = calculate_module_result(
            coursework_mark=record["coursework_mark"],
            exam_mark=record["exam_mark"],
            cw_weight=record.get("cw_weight", 0.5),
            days_late=record.get("days_late", 0),
            has_extenuating_circumstances=record.get("has_extenuating_circumstances", False),
        )
        results.append({"student_id": record["student_id"], **outcome})

    Path(output_path).write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results