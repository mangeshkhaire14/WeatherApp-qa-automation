"""Normalize token usage events and produce auditable cost summaries."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

TOKEN_FIELDS = ("input_tokens", "output_tokens", "cache_read_input_tokens")


def summarize_usage(
    events: list[dict[str, Any]],
    prices: dict[str, dict[str, float]],
    *,
    opus_model: str = "opus",
) -> dict[str, Any]:
    """Summarize usage; prices are USD per million tokens by model and token type."""
    totals: dict[str, dict[str, int]] = defaultdict(lambda: {field: 0 for field in TOKEN_FIELDS})
    for event in events:
        model = str(event.get("model", "unknown"))
        for field in TOKEN_FIELDS:
            value = event.get(field, 0)
            if not isinstance(value, int) or isinstance(value, bool) or value < 0:
                raise ValueError(f"{field} must be a non-negative integer")
            totals[model][field] += value

    model_reports = {}
    overall_tokens = {field: 0 for field in TOKEN_FIELDS}
    actual_cost = 0.0
    all_costs_available = True
    for model, usage in sorted(totals.items()):
        for field, value in usage.items():
            overall_tokens[field] += value
        model_price = prices.get(model)
        model_cost = _calculate_cost(usage, model_price)
        if model_cost is None:
            all_costs_available = False
        else:
            actual_cost += model_cost
        model_reports[model] = {**usage, "estimated_cost_usd": model_cost}

    opus_price = prices.get(opus_model)
    all_opus_cost = _calculate_cost(overall_tokens, opus_price)
    actual_cost_value = round(actual_cost, 8) if all_costs_available else None
    cost_delta = None if actual_cost_value is None or all_opus_cost is None else round(all_opus_cost - actual_cost, 8)
    return {
        "models": model_reports,
        "totals": overall_tokens,
        "estimated_cost_usd": actual_cost_value,
        "all_opus_cost_usd": all_opus_cost,
        "all_opus_delta_usd": cost_delta,
        "prices_supplied": sorted(prices),
    }


def _calculate_cost(usage: dict[str, int], model_price: dict[str, float] | None) -> float | None:
    if model_price is None or any(field not in model_price for field in TOKEN_FIELDS):
        return None
    value = sum(usage[field] * model_price[field] for field in TOKEN_FIELDS) / 1_000_000
    return round(value, 8)
