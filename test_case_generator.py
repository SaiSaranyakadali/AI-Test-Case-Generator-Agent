import json
import re

REQUIRED_ANALYSIS_FIELDS = ["feature", "testing_purpose", "scenario_categories", "assumptions", "clarification_needed"]
REQUIRED_CASE_FIELDS = [
    "test_case_id", "title", "scenario_type", "preconditions",
    "steps", "test_data", "expected_result", "priority"
]
ALLOWED_PRIORITIES = {"High", "Medium", "Low"}
ALLOWED_SCENARIOS = {"Positive", "Negative", "Edge"}

def parse_json_response(content):
    if isinstance(content, dict):
        return content
    text = str(content).strip()
    # Remove common markdown fences if a model adds them despite JSON mode.
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"The model returned malformed JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("The model response must be a JSON object.")
    return data

def validate_analysis(data):
    missing = [field for field in REQUIRED_ANALYSIS_FIELDS if field not in data]
    if missing:
        raise ValueError("Requirement analysis is missing fields: " + ", ".join(missing))
    for field in ["feature", "testing_purpose"]:
        if not isinstance(data[field], str):
            raise ValueError(f"Analysis field '{field}' must be text.")
    for field in ["scenario_categories", "assumptions", "clarification_needed"]:
        if not isinstance(data[field], list):
            raise ValueError(f"Analysis field '{field}' must be a list.")
    return data

def validate_test_cases(data):
    cases = data.get("test_cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("The model did not return any test cases.")
    validated = []
    seen_ids = set()
    for index, case in enumerate(cases, start=1):
        if not isinstance(case, dict):
            raise ValueError(f"Test case {index} is not a JSON object.")
        missing = [field for field in REQUIRED_CASE_FIELDS if field not in case]
        if missing:
            raise ValueError(f"Test case {index} is missing: {', '.join(missing)}")
        cleaned = {field: str(case[field]).strip() for field in REQUIRED_CASE_FIELDS}
        if any(not cleaned[field] for field in REQUIRED_CASE_FIELDS):
            raise ValueError(f"Test case {index} contains an empty required field.")
        if cleaned["priority"] not in ALLOWED_PRIORITIES:
            raise ValueError(f"Test case {index} has unsupported priority: {cleaned['priority']}")
        if cleaned["scenario_type"] not in ALLOWED_SCENARIOS:
            raise ValueError(f"Test case {index} has unsupported scenario type: {cleaned['scenario_type']}")
        if cleaned["test_case_id"] in seen_ids:
            raise ValueError(f"Duplicate test case ID: {cleaned['test_case_id']}")
        seen_ids.add(cleaned["test_case_id"])
        validated.append(cleaned)
    return validated
