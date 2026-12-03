# University Module Grade & Progression Calculator (CSY3056 AS1)

A thin-slice Python component demonstrating automated testing (`pytest`), continuous integration (`Jenkins`), and containerised continuous delivery (`Docker`).

## Overview & Business Rules
The module (`src/component.py`) evaluates undergraduate module marks (`0–100`) and outputs a final weighted score, degree classification, and progression status:
- **Pass Threshold:** `40.0` or higher (`Pass - Proceed`); below `40.0` (`Reassessment Required`).
- **Classifications:** `<40` Fail, `40–49.99` 3rd, `50–59.99` 2:2, `60–69.99` 2:1, `70–100` 1st.
- **Late Submission Policy:** Coursework submitted `1–7` days late is capped at `40.0` (unless already lower). Submissions `>7` days late receive `0.0`, unless approved extenuating circumstances apply.

## Local Setup & Execution
1. Install pinned dependencies:
   ```bash
   pip install -r requirements.txt