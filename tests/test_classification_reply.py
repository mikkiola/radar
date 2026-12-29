"""A classification reply that breaks the tool schema must not stop the daily run.

A real daily run stopped with KeyError: 'if_right' and lost every assessment of
that run. The reply is checked before use, asked once more, and then the one
project is skipped.
"""

from types import SimpleNamespace

import pytest

import analyze
import check_frontmatter
import vault_write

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
    ("state_value", "Active"),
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


HACKER_NEWS = {"title": "hn", "description": "d", "url": "https://example.com/post"}
SHIFT = dict(GOOD, novelty_score=5, cross_validation_confirmed=True, novelty_checklist_passes=True)


def assessment_run(monkeypatch, tmp_path, *replies):
    serve(monkeypatch, *replies)
    monkeypatch.setattr(analyze, "ASSESSMENTS_PATH", str(tmp_path))
    monkeypatch.setattr(analyze, "get_existing_patterns", lambda: [])
    monkeypatch.setattr(analyze, "get_existing_assessments", lambda: [])
    monkeypatch.setattr(analyze, "get_assessed_urls", lambda: set())


def second_project():
    return {"title": "second", "description": "d", "url": "https://example.com/2"}


def names(tmp_path):
    return sorted(path.name.rsplit(" ", 1)[0] for path in tmp_path.iterdir())


def test_a_project_outside_github_gets_an_assessment(monkeypatch, tmp_path):
    assessment_run(monkeypatch, tmp_path, reply(SHIFT), reply(dict(SHIFT, name_en="Second Tool")))

    analyze.analyze_and_save([HACKER_NEWS, second_project()])

    assert names(tmp_path) == ["Agent_Trace_Tool", "Second_Tool"]
    assert check_frontmatter.validate_paths(str(path) for path in tmp_path.iterdir()) == {}


def test_an_error_in_one_project_does_not_stop_the_next(monkeypatch, tmp_path, capsys):
    assessment_run(monkeypatch, tmp_path, reply(SHIFT), reply(dict(SHIFT, name_en="Second Tool")))
    build = analyze.build_body_template

    def fail_first(**kwargs):
        if kwargs["name_en"] == "Agent Trace Tool":
            raise ValueError("boom")
        return build(**kwargs)

    monkeypatch.setattr(analyze, "build_body_template", fail_first)

    analyze.analyze_and_save([HACKER_NEWS, second_project()])

    assert names(tmp_path) == ["Second_Tool"]
    assert "boom" in capsys.readouterr().out


@pytest.mark.parametrize("broken", [
    "no frontmatter",
    "---\nstatus: WRONG\n---\n",
    "---\nstatus: CANDIDATE\n",
])
def test_a_new_file_that_would_block_the_vault_push_is_removed(monkeypatch, tmp_path, broken):
    assessment_run(monkeypatch, tmp_path, reply(SHIFT), reply(dict(SHIFT, name_en="Second Tool")))
    write = vault_write.write_verdict_entry

    def write_first_broken(filepath, *args, **kwargs):
        if "Agent_Trace_Tool" in filepath:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(broken)
            return True
        return write(filepath, *args, **kwargs)

    monkeypatch.setattr(vault_write, "write_verdict_entry", write_first_broken)

    analyze.analyze_and_save([HACKER_NEWS, second_project()])

    assert names(tmp_path) == ["Second_Tool"]


def test_text_that_cannot_be_encoded_leaves_no_partial_file(monkeypatch, tmp_path):
    bad = dict(SHIFT, reasoning="x\ud800")
    assessment_run(monkeypatch, tmp_path, reply(bad), reply(dict(SHIFT, name_en="Second Tool")))

    analyze.analyze_and_save([HACKER_NEWS, second_project()])

    assert names(tmp_path) == ["Second_Tool"]


def test_a_run_where_every_project_fails_is_not_reported_as_success(monkeypatch, tmp_path):
    bad = reply(without("if_right"))
    assessment_run(monkeypatch, tmp_path, bad, bad, bad, bad)

    with pytest.raises(RuntimeError, match="2"):
        analyze.analyze_and_save([HACKER_NEWS, second_project()])


def test_two_projects_with_the_same_name_both_get_a_file(monkeypatch, tmp_path):
    assessment_run(monkeypatch, tmp_path, reply(SHIFT), reply(SHIFT))

    analyze.analyze_and_save([HACKER_NEWS, second_project()])

    urls = {line.split("**Репозиторий:**", 1)[1].strip()
            for path in tmp_path.iterdir()
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.startswith("**Репозиторий:**")}
    assert urls == {HACKER_NEWS["url"], second_project()["url"]}


def test_a_url_listed_twice_is_assessed_once(monkeypatch, tmp_path):
    assessment_run(monkeypatch, tmp_path, reply(SHIFT), reply(SHIFT))

    analyze.analyze_and_save([HACKER_NEWS, dict(HACKER_NEWS)])

    assert names(tmp_path) == ["Agent_Trace_Tool"]
