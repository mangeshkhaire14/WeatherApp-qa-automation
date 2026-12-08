"""Phase 4 automation checks: coverage, untestable-case exclusion, manifest hashes, forbidden patterns."""

from qa_pipeline.automation import check_automation, file_entry

TICKET = "T-1"


def _cases():
    def case(n, status="planned"):
        return {
            "id": f"{TICKET}-TC-{n:03d}", "title": "t", "preconditions": [], "steps": [{"n": 1, "action": "a", "data": ""}],
            "expected": "e", "priority": "P1", "tags": ["api"], "traceability": ["AC1"], "reuse_decision": "new",
            "status": status,
        }
    cases = [case(1), case(2), case(3, "not_tested_demo_mode")]
    return {"ticket": TICKET, "generated_at": "x", "decisions_needed": [], "cases": cases}


def _run(code_text, case_ids=("T-1-TC-001",), extra_manifest=None):
    data = code_text.encode()
    manifest = {"ticket": TICKET, "generated_at": "x", "framework": "pytest", "decisions_needed": [],
                "files": [file_entry("tests/generated/a.py", data, list(case_ids))]}
    if extra_manifest:
        manifest["files"].extend(extra_manifest)
    code = {"tests/generated/a.py": data}
    for item in extra_manifest or []:
        code[item["path"]] = b""
    return check_automation(_cases(), manifest, code)


def test_all_planned_cases_covered_is_valid():
    data = b"def test_a():  # T-1-TC-001\n    pass\n\ndef test_b():  # T-1-TC-002\n    pass\n"
    manifest = {"ticket": TICKET, "generated_at": "x", "framework": "pytest", "decisions_needed": [],
                "files": [file_entry("tests/generated/a.py", data, ["T-1-TC-001", "T-1-TC-002"])]}
    result = check_automation(_cases(), manifest, {"tests/generated/a.py": data})
    assert result["valid"], result["errors"]
    assert result["covered_case_ids"] == ["T-1-TC-001", "T-1-TC-002"]


def test_uncovered_planned_case_fails():
    result = _run('def test_x():  # T-1-TC-001\n    pass\n')
    assert not result["valid"]
    assert "T-1-TC-002" in result["uncovered_case_ids"]


def test_untestable_case_in_code_fails():
    result = _run('# T-1-TC-003\n', case_ids=("T-1-TC-003",))
    assert any("not_tested_demo_mode" in e for e in result["errors"])


def test_hash_mismatch_fails():
    data = b"# T-1-TC-001\n"
    manifest = {"ticket": TICKET, "generated_at": "x", "framework": "pytest", "decisions_needed": [],
                "files": [{"path": "a.py", "sha256": "0" * 64, "case_ids": ["T-1-TC-001"]}]}
    result = check_automation(_cases(), manifest, {"a.py": data})
    assert any("sha256" in e for e in result["errors"])


def test_hard_wait_fails():
    result = _run('import time\ntime.sleep(2)  # T-1-TC-001\n')
    assert any("hard wait" in e for e in result["errors"])


def _ui_run(path, data):
    cases = _cases()
    cases["cases"][0]["tags"] = ["ui"]
    manifest = {"ticket": TICKET, "generated_at": "x", "framework": "playwright-ts", "decisions_needed": [],
                "files": [file_entry(path, data, ["T-1-TC-001"])]}
    return check_automation(cases, manifest, {path: data})


def test_ui_case_in_python_file_fails():
    data = b"from playwright.sync_api import expect  # T-1-TC-001\n"
    result = _ui_run("automation/ui/tests/T-1/tests/a.py", data)
    assert any("not a .spec.ts under" in e for e in result["errors"])


def test_ui_case_in_playwright_ts_spec_passes_rule():
    data = b"import { test, expect } from '@playwright/test';\ntest('T-1-TC-001 title', async () => {});\n"
    result = _ui_run("automation/ui/tests/T-1/tests/a.spec.ts", data)
    assert not any("Playwright" in e for e in result["errors"])


def test_ui_case_in_ts_outside_ui_folder_fails():
    data = b"import { test } from '@playwright/test';  // T-1-TC-001\n"
    result = _ui_run("automation/ui/a.spec.ts", data)
    assert any("not a .spec.ts under" in e for e in result["errors"])


def test_live_host_fails():
    result = _run('URL = "https://api.openweathermap.org/data"  # T-1-TC-001\n')
    assert any("live OpenWeatherMap" in e for e in result["errors"])


def test_unknown_case_in_code_fails():
    result = _run('# T-1-TC-001 and T-1-TC-099\n')
    assert any("unknown case T-1-TC-099" in e for e in result["errors"])


def test_shared_page_object_inside_ticket_folder_fails():
    data = b"import { test } from '@playwright/test';  // T-1-TC-001\n"
    result = _ui_run("automation/ui/tests/T-1/pages/login.page.ts", data)
    assert any("shared component inside the ticket folder" in e for e in result["errors"])


def test_spec_in_ticket_ui_folder_passes_location_rule():
    data = b"import { test } from '@playwright/test';  // T-1-TC-001\n"
    result = _ui_run("automation/ui/tests/T-1/forecast.spec.ts", data)
    assert not any("ui/" in e for e in result["errors"])


def _deferred_run(text):
    cases = _cases()
    data = text.encode()
    manifest = {"ticket": TICKET, "generated_at": "x", "framework": "pytest", "decisions_needed": [],
                "deferred": [{"case_id": "T-1-TC-002", "reason": "pending decision"}],
                "files": [file_entry("tests/generated/a.py", data, ["T-1-TC-001", "T-1-TC-002"])]}
    return check_automation(cases, manifest, {"tests/generated/a.py": data})


def test_deferred_case_with_commented_code_is_accepted():
    text = "def test_a():  # T-1-TC-001\n    assert True\n# def test_b():  # T-1-TC-002\n#     assert True\n"
    result = _deferred_run(text)
    assert not any("T-1-TC-002" in e for e in result["errors"]), result["errors"]
    assert "T-1-TC-002" not in result["uncovered_case_ids"]


def test_deferred_case_with_live_code_fails():
    text = "def test_a():  # T-1-TC-001\n    assert True\ndef test_b():  # T-1-TC-002\n    assert True\n"
    result = _deferred_run(text)
    assert any("has live code" in e for e in result["errors"])
