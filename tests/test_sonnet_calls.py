"""Sonnet 5.6 rejects disabled thinking and can start a reply with a thinking block.

The callers must leave thinking unset, set the effort, leave room for thinking in
max_tokens and read text blocks by type.
"""

import json
from types import SimpleNamespace

import pytest

import check_model_updates
import patterns
import telegram_post


def reply(*texts, stop_reason="end_turn"):
    blocks = [SimpleNamespace(type="thinking", thinking="")]
    blocks += [SimpleNamespace(type="text", text=text) for text in texts]
    return SimpleNamespace(content=blocks, stop_reason=stop_reason)


def assert_sonnet_request(sent):
    assert sent["model"] == "claude-sonnet-5-6"
    assert "thinking" not in sent
    assert sent["output_config"] == {"effort": "low"}
    assert not {"temperature", "top_p", "top_k"} & set(sent)


def test_clustering_reads_the_text_after_a_thinking_block(monkeypatch):
    sent = {}
    answer = {"clusters": [], "orphans": []}

    def create(**kwargs):
        sent.update(kwargs)
        return reply(json.dumps(answer))

    monkeypatch.setattr(patterns.client.messages, "create", create)

    assert patterns.cluster_with_sonnet([], []) == answer
    assert_sonnet_request(sent)
    assert sent["max_tokens"] >= 16000


def test_falsification_reads_the_text_after_a_thinking_block(monkeypatch, tmp_path):
    sent = {}
    path = tmp_path / "Pattern.md"
    content = "# Pattern\n**Создан:** 2026-01-01\n"
    path.write_text(content, encoding="utf-8")

    def create(**kwargs):
        sent.update(kwargs)
        return reply(json.dumps({"verdict": "РАНО_СУДИТЬ", "reasoning": ""}))

    monkeypatch.setattr(patterns.client.messages, "create", create)
    monkeypatch.setattr(patterns, "extract_pattern_hypotheses", lambda text: ("right", "wrong"))

    patterns.falsify_pattern(str(path), content, [
        {"filename": "a.md", "title": "a", "content": "c", "date": "2999-01-01"},
    ])

    assert_sonnet_request(sent)
    assert sent["max_tokens"] >= 4000


def telegram_client(monkeypatch, response, sent):
    def create(**kwargs):
        sent.update(kwargs)
        return response

    client = SimpleNamespace(messages=SimpleNamespace(create=create))
    monkeypatch.setattr(telegram_post, "ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setattr(telegram_post, "Anthropic", lambda api_key: client)


def test_a_post_is_the_text_after_a_thinking_block(monkeypatch):
    sent = {}
    telegram_client(monkeypatch, reply("  пост  "), sent)

    assert telegram_post.generate_post("assessment") == "пост"
    assert_sonnet_request(sent)
    assert sent["max_tokens"] >= 4000


@pytest.mark.parametrize("response", [
    reply(stop_reason="refusal"),
    reply("обрывок", stop_reason="max_tokens"),
    reply("   "),
])
def test_a_refused_cut_off_or_empty_post_is_not_published(monkeypatch, response):
    telegram_client(monkeypatch, response, {})

    with pytest.raises(RuntimeError):
        telegram_post.generate_post("assessment")


def test_the_current_model_is_not_reported_as_an_update(monkeypatch):
    page = "claude-sonnet-5-6 claude-sonnet-5 claude-sonnet-4-6 claude-sonnet-4-20250514"
    monkeypatch.setattr(check_model_updates, "load_config", lambda: {"sonnet": "claude-sonnet-5-6"})
    monkeypatch.setattr(check_model_updates.requests, "get", lambda *a, **k: SimpleNamespace(text=page))

    assert check_model_updates.check_for_update() is None


def test_a_newer_model_is_reported(monkeypatch):
    page = "claude-sonnet-5-6 claude-sonnet-5-7 claude-sonnet-6"
    monkeypatch.setattr(check_model_updates, "load_config", lambda: {"sonnet": "claude-sonnet-5-6"})
    monkeypatch.setattr(check_model_updates.requests, "get", lambda *a, **k: SimpleNamespace(text=page))

    assert check_model_updates.check_for_update() == {
        "current": "claude-sonnet-5-6", "latest": "claude-sonnet-6",
    }
