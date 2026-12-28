"""A classification reply that breaks the tool schema must not stop the daily run.

A real daily run stopped with KeyError: 'if_right' and lost every assessment of
that run. The reply is checked before use, asked once more, and then the one
project is skipped.
"""

from types import SimpleNamespace

import pytest

import analyze

GOOD = {
    "name_en": "Agent Trace Tool",
    "maturity_score": 2,
    "novelty_score": 1,
    "state_value": "Prototype",
    "cross_validation_answer": "yes",
    "cross_validation_confirmed": False,
    "novelty_checklist_answer": "no",
    "novelty_checklist_passes": False,
    "what_changes": "Nothing.",
    "reasoning": "Small tool.",
    "if_right": "a",
    "if_wrong": "b",
    "assertion_vector": "v",
    "connections": [],
    "source_file": "",
    "source_location": "",
    "source_quote": "",
}


def reply(tool_input, stop_reason="tool_use"):
    body = {"stop_reason": stop_reason, "content": [
        {"type": "tool_use", "name": "submit_classification", "input": tool_input},
    ]}
    return SimpleNamespace(status_code=200, json=lambda: body, text="")


def without(key):
    return {k: v for k, v in GOOD.items() if k != key}


def serve(monkeypatch, *replies):
    queue = list(replies)
    calls = []

    def post(url, **kwargs):
        calls.append(kwargs["json"])
        return queue.pop(0)

    monkeypatch.setattr(analyze, "ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setattr(analyze.requests, "post", post)
    return calls


def test_an_incomplete_reply_is_asked_once_more(monkeypatch):
    calls = serve(monkeypatch, reply(without("if_right")), reply(GOOD))

    assert analyze.call_haiku_classification("prompt") == GOOD
    assert len(calls) == 2


@pytest.mark.parametrize("key, value", [
    ("if_right", None),
    ("novelty_score", "4"),
    ("maturity_score", 9),
    ("novelty_score", True),
    ("cross_validation_confirmed", "false"),
    ("what_changes", 3),
])
def test_a_field_of_the_wrong_type_is_refused(monkeypatch, key, value):
    bad = dict(GOOD, **{key: value})
    serve(monkeypatch, reply(bad), reply(bad))

    with pytest.raises(RuntimeError, match=key):
        analyze.call_haiku_classification("prompt")


def test_the_error_names_the_stop_reason_and_the_missing_field(monkeypatch):
    calls = serve(monkeypatch, reply(without("if_wrong"), "max_tokens"), reply(without("if_wrong"), "max_tokens"))

    with pytest.raises(RuntimeError, match="stop_reason=max_tokens.*if_wrong"):
        analyze.call_haiku_classification("prompt")
    assert len(calls) == 2


@pytest.mark.parametrize("key, value", [
    ("connections", "one, two"),
    ("connections", [1]),
    ("source_quote", None),
    ("assertion_vector", 5),
])
def test_an_unusable_optional_field_is_dropped(monkeypatch, key, value):
    calls = serve(monkeypatch, reply(dict(GOOD, **{key: value})))

    assert analyze.call_haiku_classification("prompt") == without(key)
    assert len(calls) == 1


def test_the_run_goes_on_after_a_project_with_an_unusable_reply(monkeypatch, tmp_path, capsys):
    bad = reply(without("if_right"))
    serve(monkeypatch, bad, bad, reply(GOOD))
    monkeypatch.setattr(analyze, "ASSESSMENTS_PATH", str(tmp_path))
    monkeypatch.setattr(analyze, "get_existing_patterns", lambda: [])
    monkeypatch.setattr(analyze, "get_existing_assessments", lambda: [])
    monkeypatch.setattr(analyze, "get_assessed_urls", lambda: set())

    analyze.analyze_and_save([
        {"title": "first", "description": "d", "url": "https://example.com/1"},
        {"title": "second", "description": "d", "url": "https://example.com/2"},
    ])

    out = capsys.readouterr().out
    assert "first" in out and "if_right" in out
    assert "ШУМ (novelty=1) - Agent Trace Tool" in out
