"""Tests for the requirement extractor. It must copy verbatim, skip details, and work with or without IDs."""

from qa_pipeline.extract_requirements import extract
from qa_pipeline.grounding import lines_missing_from_source


def test_heading_id_takes_first_modal_sentence_and_skips_details():
    story = (
        "### FR-1: Display Forecast\n"
        "The system shall display a 5-day forecast.\n"
        "**Details:**\n"
        "- Each day must display:\n"
        "  - Date\n"
    )
    assert extract(story) == ["FR-1: The system shall display a 5-day forecast."]


def test_bullet_id_line_is_recognised():
    story = "- NFR-2: The page must load within 2 seconds.\n"
    assert extract(story) == ["NFR-2: The page must load within 2 seconds."]


def test_story_without_ids_yields_bare_modal_sentences():
    story = (
        "## Notes\n"
        "- The app must reject empty city names.\n"
        "Users see a message. The app shall keep the last result.\n"
        "No requirement here.\n"
    )
    assert extract(story) == [
        "The app must reject empty city names.",
        "Users see a message. The app shall keep the last result.",
    ]


def test_intro_line_ending_with_colon_is_skipped():
    story = "### AC-1: Flow\nTHEN the following must be true:\n1. Shows a card.\n"
    assert extract(story) == []


def test_output_is_verbatim_in_source():
    story = (
        "### FR-1: Title\n"
        "The system shall show   the forecast.\n"
        "- The app must cache results.\n"
    )
    lines = extract(story)
    assert lines_missing_from_source("\n".join(lines), story) == []


def test_duplicates_are_removed():
    story = "- The app must log errors.\n- The app must log errors.\n"
    assert extract(story) == ["The app must log errors."]
