import pytest

from qa_pipeline.budgets import advance_budget
from qa_pipeline.costs import summarize_usage


def test_loop_iteration_cap_stops_after_three_iterations():
    state = {}
    for _ in range(3):
        state, errors = advance_budget(
            state, "ph3", max_turns=10, max_iterations=3, phase_token_budget=1000
        )
        assert errors == []

    unchanged, errors = advance_budget(
        state, "ph3", max_turns=10, max_iterations=3, phase_token_budget=1000
    )

    assert "iteration cap exceeded (3) for ph3" in errors
    assert unchanged == state


def test_turn_and_phase_token_budgets_block_without_changing_state():
    state = {"turn_count": 2, "phase_tokens": {"ph1": 90}}

    unchanged, errors = advance_budget(
        state,
        "ph1",
        max_turns=2,
        max_iterations=3,
        phase_token_budget=100,
        tokens_added=11,
    )

    assert len(errors) == 2
    assert unchanged == state


def test_cost_report_includes_cache_tokens_and_all_opus_delta():
    events = [
        {"model": "haiku", "input_tokens": 100, "output_tokens": 20, "cache_read_input_tokens": 10}
    ]
    prices = {
        "haiku": {"input_tokens": 1.0, "output_tokens": 2.0, "cache_read_input_tokens": 0.1},
        "opus": {"input_tokens": 10.0, "output_tokens": 20.0, "cache_read_input_tokens": 1.0},
    }

    report = summarize_usage(events, prices, opus_model="opus")

    assert report["totals"]["cache_read_input_tokens"] == 10
    assert report["estimated_cost_usd"] == 0.000141
    assert report["all_opus_cost_usd"] == 0.00141
    assert report["all_opus_delta_usd"] == 0.001269


def test_cost_report_omits_estimate_without_complete_price_table():
    report = summarize_usage(
        [{"model": "unknown", "input_tokens": 5}], {}, opus_model="opus"
    )

    assert report["estimated_cost_usd"] is None
    assert report["all_opus_cost_usd"] is None


def test_cost_report_rejects_negative_token_counts():
    with pytest.raises(ValueError, match="non-negative integer"):
        summarize_usage([{"model": "haiku", "input_tokens": -1}], {})
