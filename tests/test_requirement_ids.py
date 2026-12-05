"""Requirement IDs in review output: FR-1, AC1, and AC10 with a note must keep their label."""

from qa_pipeline.requirement_review import parse_requirements


def ids(text):
    return [item["requirement_id"] for item in parse_requirements(text, "story.md")]


def test_hyphenated_id_kept():
    assert ids("FR-1: The page shows X") == ["FR-1"]


def test_hyphenless_ac_label_kept():
    assert ids("AC1: New endpoint created") == ["AC1"]


def test_label_with_parenthetical_note_kept():
    assert ids("AC10 (Non-functional): Forecast loads within 2 seconds") == ["AC10"]


def test_plain_sentence_is_not_given_an_id_from_its_words():
    assert ids("The system shows 5 days.") == ["REQ-1"]


def test_text_after_label_is_the_requirement_text():
    items = parse_requirements("AC10 (Non-functional): Forecast loads within 2 seconds", "story.md")
    assert items[0]["text"] == "Forecast loads within 2 seconds"
