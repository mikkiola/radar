"""Haiku 5.5 answers can start with a thinking block or hold no text (refusal).

The callers must read text blocks by type, and must turn thinking off so that
the whole max_tokens limit stays available for the answer.
"""

import json
from types import SimpleNamespace

import pytest

import fetch_analysts
import update_assessments
import vault_write


def test_claims_are_read_from_text_blocks_by_type(monkeypatch):
    sent = {}

    def create(**kwargs):
        sent.update(kwargs)
        return SimpleNamespace(content=[
            SimpleNamespace(type="thinking", thinking=""),
            SimpleNamespace(type="text", text=json.dumps([{"thesis": "t"}])),
        ])

    monkeypatch.setattr(fetch_analysts.client.messages, "create", create)

    assert fetch_analysts.extract_claims_via_haiku("report", "2026-12-01") == [{"thesis": "t"}]
    assert sent["thinking"] == {"type": "disabled"}


def test_claims_are_empty_when_the_answer_has_no_text(monkeypatch):
    monkeypatch.setattr(
        fetch_analysts.client.messages, "create",
        lambda **kwargs: SimpleNamespace(content=[]),
    )

    assert fetch_analysts.extract_claims_via_haiku("report", "2026-12-01") == []


def test_recheck_reads_the_text_block_after_a_thinking_block(monkeypatch, tmp_path):
    path = tmp_path / "project.md"
    path.write_text("---\nstatus: CANDIDATE\n---\nbody\n", encoding="utf-8")
    sent, written = {}, []
    answer = "ОЦЕНКА: ШУМ\nИЗМЕНЕНИЕ: без изменений\nSTATE: Mature\nОБНОВЛЕНИЕ: x"

    def post(url, **kwargs):
        sent.update(kwargs["json"])
        return SimpleNamespace(status_code=200, json=lambda: {"content": [
            {"type": "thinking", "thinking": ""},
            {"type": "text", "text": answer},
        ]})

    monkeypatch.setattr(update_assessments.requests, "post", post)
    monkeypatch.setattr(vault_write, "write_verdict_entry", lambda *a, **k: written.append(a))

    update_assessments.update_assessment(str(path), "project.md", 40)

    assert written
    assert sent["thinking"] == {"type": "disabled"}


def test_claims_that_are_not_objects_are_dropped():
    valid, dropped = fetch_analysts.filter_valid_claims(["a claim as text", None], "2026-12-01")

    assert valid == []
    assert len(dropped) == 2


@pytest.mark.parametrize("evidence", [42, True, {"a": 1}])
def test_a_claim_with_unusable_evidence_does_not_stop_the_others(evidence):
    good = {
        "thesis": "Agent use grows", "confidence": "high",
        "evidence": ["Gartner 2026: 40%"], "verification_horizon": "2027-06-01",
    }

    valid, dropped = fetch_analysts.filter_valid_claims([dict(good, evidence=evidence), good], "2026-12-01")

    assert len(valid) == 1
    assert len(dropped) == 1
