#!/usr/bin/env python3
"""
fetch_analysts.py - загрузка и структурирование данных внешних аналитиков (Layer 4)

Что делает:
1. Перебирает EXTERNAL_ANALYSTS
2. Для каждого вызывает соответствующий парсер
3. Извлекает структурированные claims через Claude Haiku
4. Сохраняет файл в 04_Analysts/
"""

import os
import re
import json
import requests
import anthropic
from datetime import datetime, timedelta

MODEL_CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "99_System", "model_config.json")

def load_model_config():
    with open(MODEL_CONFIG_PATH) as f:
        return json.load(f)

MODEL_CONFIG = load_model_config()

EXTERNAL_ANALYSTS = [
    {
        "name": "Builder Radar",
        "url": "https://buttondown.com/Builder-Radar/archive",
        "parser": "parse_buttondown",
        "weight": 0.8,
        "cadence": "weekly",
    },
    # Future:
    # {"name": "Simon Willison", ..., "weight": 1.0, "cadence": "daily"},
    # {"name": "Latent Space",   ..., "weight": 0.9, "cadence": "weekly"},
    # {"name": "Ben Evans",      ..., "weight": 0.9, "cadence": "weekly"},
]

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))


def parse_buttondown(analyst):
    """Найти последний выпуск Builder Radar на Buttondown, вернуть dict с date/url/text."""
    archive_url = analyst["url"]
    headers = {"User-Agent": "Mozilla/5.0 (compatible; radar-bot/1.0)"}

    try:
        r = requests.get(archive_url, headers=headers, timeout=15)
        r.raise_for_status()
    except Exception as e:
        print(f"[fetch_analysts] ошибка загрузки архива {archive_url}: {e}")
        return None

    html = r.text

    # Ищем ссылки на выпуски
    links = re.findall(
        r'href="(https://buttondown\.com/Builder-Radar/archive/[^"/]+/?)"', html
    )
    if not links:
        print(f"[fetch_analysts] ссылки на выпуски не найдены в {archive_url}")
        return None

    # Дедупликация, берём первую (самую свежую)
    seen = set()
    unique_links = []
    for link in links:
        link = link.rstrip("/")
        if link not in seen:
            seen.add(link)
            unique_links.append(link)

    issue_url = unique_links[0]

    try:
        r2 = requests.get(issue_url, headers=headers, timeout=15)
        r2.raise_for_status()
    except Exception as e:
        print(f"[fetch_analysts] ошибка загрузки выпуска {issue_url}: {e}")
        return None

    issue_html = r2.text

    # Ищем дату в формате YYYY-MM-DD
    date_match = re.search(r'(\d{4}-\d{2}-\d{2})', issue_html)
    if date_match:
        issue_date = date_match.group(1)
    else:
        month_match = re.search(
            r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}',
            issue_html,
        )
        if month_match:
            try:
                issue_date = datetime.strptime(month_match.group(0), "%B %d, %Y").strftime("%Y-%m-%d")
            except Exception:
                issue_date = datetime.now().strftime("%Y-%m-%d")
        else:
            issue_date = datetime.now().strftime("%Y-%m-%d")

    # Очищаем HTML от тегов и скриптов
    text = re.sub(r'<style[^>]*>.*?</style>', ' ', issue_html, flags=re.DOTALL)
    text = re.sub(r'<script[^>]*>.*?</script>', ' ', text, flags=re.DOTALL)
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'&nbsp;', ' ', text)
    text = re.sub(r'&amp;', '&', text)
    text = re.sub(r'&lt;', '<', text)
    text = re.sub(r'&gt;', '>', text)
    text = re.sub(r'&#\d+;', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    text = text[:8000]

    return {"date": issue_date, "url": issue_url, "text": text}


def extract_claims_via_haiku(text, issue_date):
    """Извлечь структурированные claims из текста аналитика через Claude Haiku."""
    verification_horizon = (
        datetime.strptime(issue_date, "%Y-%m-%d") + timedelta(days=180)
    ).strftime("%Y-%m-%d")

    prompt = f"""Extract claims from this analyst report.
For each claim return JSON:
{{
  "thesis": "one sentence",
  "confidence": "высокая/средняя/низкая",
  "evidence": ["evidence 1", "evidence 2"],
  "verification_horizon": "{verification_horizon}"
}}
Respond in English. thesis and evidence values must be in English. confidence must use one of these Russian literals: высокая, средняя, низкая.
Return only JSON array, no markdown.

Report text:
{text}"""

    response = client.messages.create(
        model=MODEL_CONFIG["haiku"],
        thinking={"type": "disabled"},
        max_tokens=2600,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = "".join(b.text for b in response.content if b.type == "text").strip()
    if raw.startswith("```"):
        raw = re.sub(r'^```\w*\n?', '', raw)
        raw = re.sub(r'\n?```$', '', raw)

    try:
        claims = json.loads(raw.strip())
        if not isinstance(claims, list):
            claims = []
    except json.JSONDecodeError:
        print(f"[fetch_analysts] не удалось разобрать JSON claims: {raw[:200]}")
        claims = []

    return claims


def normalize_confidence(value):
    """Нормализовать уверенность к высокая/средняя/низкая. Вернуть None если не удалось."""
    if not isinstance(value, str) or not value.strip():
        return None
    mapping = {
        "high": "высокая", "medium": "средняя", "low": "низкая",
        "высокая": "высокая", "средняя": "средняя", "низкая": "низкая",
    }
    return mapping.get(value.strip().lower())


def has_specific_evidence(evidence_list):
    """Простая эвристика: хотя бы одно доказательство должно содержать число, ссылку
    или конкретное название (два слова подряд с заглавной буквы), не только общие слова.
    """
    for ev in evidence_list:
        if not isinstance(ev, str):
            continue
        if re.search(r'\d', ev):
            return True
        if re.search(r'https?://', ev, re.IGNORECASE):
            return True
        if re.search(r'[A-ZА-Я][\w-]*(?:\s+[A-ZА-Я][\w-]*)+', ev):
            return True
    return False


def validate_claim(claim, issue_date):
    """Проверить claim перед записью в vault.
    Вернуть (нормализованный claim, None) если валиден, иначе (None, причина отказа).
    """
    if not isinstance(claim, dict):
        return None, "claim не является объектом"

    thesis = claim.get("thesis")
    thesis = thesis.strip() if isinstance(thesis, str) else ""
    if not thesis:
        return None, "пустой тезис"

    evidence = claim.get("evidence") or []
    if isinstance(evidence, str):
        evidence = [evidence]
    if not isinstance(evidence, list):
        return None, "доказательства не являются списком"
    evidence = [e for e in evidence if isinstance(e, str) and e.strip()]
    if not evidence:
        return None, "нет доказательств"

    confidence = normalize_confidence(claim.get("confidence"))
    if confidence is None:
        return None, f"нераспознанная уверенность: {claim.get('confidence')!r}"

    horizon = claim.get("verification_horizon")
    horizon = horizon.strip() if isinstance(horizon, str) else ""
    if not horizon:
        return None, "нет горизонта проверки"
    try:
        horizon_date = datetime.strptime(horizon, "%Y-%m-%d")
    except ValueError:
        return None, f"невалидная дата горизонта: {horizon!r}"

    issue_dt = datetime.strptime(issue_date, "%Y-%m-%d")
    if horizon_date <= issue_dt:
        return None, f"горизонт проверки не в будущем относительно выпуска: {horizon}"

    if not has_specific_evidence(evidence):
        return None, "доказательства слишком общие, нет чисел/ссылок/названий"

    validated = dict(claim)
    validated["thesis"] = thesis
    validated["confidence"] = confidence
    validated["evidence"] = evidence
    validated["verification_horizon"] = horizon
    return validated, None


def filter_valid_claims(claims, issue_date):
    """Отфильтровать claims не прошедшие validate_claim. Вернуть (valid_claims, dropped_reasons)."""
    valid = []
    dropped = []
    for claim in claims:
        validated, reason = validate_claim(claim, issue_date)
        if validated:
            valid.append(validated)
        else:
            dropped.append(reason)
    return valid, dropped


def build_analyst_file(analyst, issue_date, issue_url, claims):
    """Сформировать markdown-файл аналитика."""
    name = analyst["name"]
    weight = analyst["weight"]

    lines = [
        f"# {name} | {issue_date}",
        "",
        f"**Источник:** {issue_url}",
        f"**Дата выпуска:** {issue_date}",
        f"**Аналитик:** {name}",
        f"**Вес доверия:** {weight}",
        "",
        "## Claims",
        "",
    ]

    for i, claim in enumerate(claims, 1):
        thesis = claim.get("thesis", "")
        confidence = claim.get("confidence", "")
        evidence = claim.get("evidence", [])
        horizon = claim.get("verification_horizon", "")

        lines.append(f"### Claim {i}")
        lines.append(f"**Тезис:** {thesis}")
        lines.append(f"**Уверенность:** {confidence}")
        lines.append("**Доказательства:**")
        for ev in evidence:
            lines.append(f"- {ev}")
        lines.append(f"**Горизонт проверки:** {horizon}")
        lines.append("**Статус:** не проверен")
        lines.append("")

    lines.append("## External-only signals")
    lines.append("[паттерны которые видит аналитик но которых нет в нашем vault на эту дату]")
    lines.append("")
    lines.append("## Совпадения с нашими паттернами")
    lines.append("[заполняется автоматически в patterns.py]")
    lines.append("")

    return "\n".join(lines)


def main():
    vault_root = os.environ.get("VAULT_ROOT", os.path.expanduser("~/radar/radar"))
    analysts_path = os.path.join(vault_root, "04_Analysts")
    os.makedirs(analysts_path, exist_ok=True)

    print(f"[fetch_analysts] vault: {vault_root}")

    parsers = {
        "parse_buttondown": parse_buttondown,
    }

    for analyst in EXTERNAL_ANALYSTS:
        name = analyst["name"]
        parser_name = analyst["parser"]
        print(f"[fetch_analysts] обрабатываю: {name}")

        parse_fn = parsers.get(parser_name)
        if not parse_fn:
            print(f"[fetch_analysts] неизвестный парсер: {parser_name}")
            continue

        result = parse_fn(analyst)
        if not result:
            print(f"[fetch_analysts] выпуск не найден для {name}, пропускаю")
            continue

        issue_date = result["date"]
        issue_url = result["url"]
        text = result["text"]

        safe_name = re.sub(r'[/\\:*?"<>| ]', "_", name)
        filename = f"{safe_name}_{issue_date}.md"
        filepath = os.path.join(analysts_path, filename)

        if os.path.exists(filepath):
            print(f"[fetch_analysts] уже существует: {filename}")
            continue

        print(f"[fetch_analysts] извлекаю claims через Haiku...")
        claims = extract_claims_via_haiku(text, issue_date)
        print(f"[fetch_analysts] claims получено: {len(claims)}")

        valid_claims, dropped_reasons = filter_valid_claims(claims, issue_date)
        if dropped_reasons:
            print(f"[fetch_analysts] claims отброшено валидацией: {len(dropped_reasons)}")
            for reason in dropped_reasons:
                print(f"[fetch_analysts]   - {reason}")

        if not valid_claims:
            print(f"[fetch_analysts] нет валидных claims для {name}, файл не создаю")
            continue

        content = build_analyst_file(analyst, issue_date, issue_url, valid_claims)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        print(f"[fetch_analysts] сохранён: {filename}")

    print("[fetch_analysts] готово")


if __name__ == "__main__":
    main()
