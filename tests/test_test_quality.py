from scripts.check_test_quality import inspect_test_file


def test_test_quality_requires_asserts_and_rejects_sleep(tmp_path):
    test_file = tmp_path / "test_example.py"
    test_file.write_text(
        "def test_without_assert():\n    result = 1\n\n"
        "def test_with_sleep():\n    import time\n    time.sleep(1)\n    assert True\n",
        encoding="utf-8",
    )

    findings = inspect_test_file(test_file)

    assert any("test_without_assert has no assert" in finding for finding in findings)
    assert any("test_with_sleep calls sleep()" in finding for finding in findings)


def test_test_quality_accepts_assertion_based_test(tmp_path):
    test_file = tmp_path / "test_example.py"
    test_file.write_text("def test_ok():\n    assert 1 == 1\n", encoding="utf-8")

    assert inspect_test_file(test_file) == []
