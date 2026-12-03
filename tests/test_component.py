import json
import logging
import pytest
from src.component import calculate_module_result, evaluate_cohort_file


def test_normal_first_class_result():
    res = calculate_module_result(coursework_mark=76, exam_mark=72, cw_weight=0.5)
    assert res["final_mark"] == 74.0
    assert res["classification"] == "First Class (1st)"
    assert res["progression"] == "Pass - Proceed"


@pytest.mark.parametrize(
    "cw, exam, expected_class, expected_prog",
    [
        (39.0, 40.0, "Fail", "Reassessment Required"),
        (40.0, 40.0, "Third Class (3rd)", "Pass - Proceed"),
        (49.0, 50.0, "Third Class (3rd)", "Pass - Proceed"),
        (50.0, 50.0, "Lower Second (2:2)", "Pass - Proceed"),
        (60.0, 60.0, "Upper Second (2:1)", "Pass - Proceed"),
        (70.0, 70.0, "First Class (1st)", "Pass - Proceed"),
        (0.0, 0.0, "Fail", "Reassessment Required"),
        (100.0, 100.0, "First Class (1st)", "Pass - Proceed"),
    ],
)
def test_grade_boundaries(cw, exam, expected_class, expected_prog):
    res = calculate_module_result(coursework_mark=cw, exam_mark=exam)
    assert res["classification"] == expected_class
    assert res["progression"] == expected_prog


@pytest.mark.parametrize("bad_mark", [-0.1, 100.1, -50, 150])
def test_invalid_mark_ranges_raise_value_error(bad_mark):
    with pytest.raises(ValueError):
        calculate_module_result(coursework_mark=bad_mark, exam_mark=60)


@pytest.mark.parametrize("bad_type", ["75", None, True, [60]])
def test_invalid_mark_types_raise_type_error(bad_type):
    with pytest.raises(TypeError):
        calculate_module_result(coursework_mark=bad_type, exam_mark=60)



@pytest.mark.parametrize(
    "cw, days_late, ec, expected_effective_cw",
    [
        (75.0, 3, False, 40.0),
        (35.0, 3, False, 35.0),
        (80.0, 7, False, 40.0),
        (80.0, 8, False, 0.0),
        (80.0, 10, True, 80.0),
    ],
)
def test_late_submission_regression_rules(cw, days_late, ec, expected_effective_cw):
    res = calculate_module_result(
        coursework_mark=cw,
        exam_mark=60.0,
        days_late=days_late,
        has_extenuating_circumstances=ec,
    )
    assert res["effective_coursework"] == expected_effective_cw



def test_cohort_file_integration_and_logging(tmp_path, caplog):
    caplog.set_level(logging.INFO)
    in_file = tmp_path / "cohort.json"
    out_file = tmp_path / "results.json"

    sample_cohort = [
        {"student_id": "S1001", "coursework_mark": 72, "exam_mark": 68},
        {"student_id": "S1002", "coursework_mark": 85, "exam_mark": 50, "days_late": 2},
    ]
    in_file.write_text(json.dumps(sample_cohort), encoding="utf-8")

    evaluate_cohort_file(str(in_file), str(out_file))

    assert out_file.exists()
    saved_data = json.loads(out_file.read_text(encoding="utf-8"))
    assert len(saved_data) == 2
    assert saved_data[0]["classification"] == "First Class (1st)"
    assert saved_data[1]["effective_coursework"] == 40.0
    assert "Capping late coursework" in caplog.text