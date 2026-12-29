#!/usr/bin/env python3
import os
import json
import sys
import glob
import argparse
import requests
from anthropic import Anthropic

import vault_write

MODEL_CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "99_System", "model_config.json")

def load_model_config():
    with open(MODEL_CONFIG_PATH) as f:
        return json.load(f)

MODEL_CONFIG = load_model_config()


VAULT_ROOT = os.environ.get("VAULT_ROOT", os.path.expanduser("~/radar/radar"))
ASSESSMENTS_PATH = os.path.join(VAULT_ROOT, "01_Assessments")
PUBLISHED_LOG = os.path.join(VAULT_ROOT, "99_System", "published_posts.log")
GRAPH_URL = "https://mikkiola.github.io/radar/"

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHANNEL_ID = os.environ.get("TELEGRAM_CHANNEL_ID")

def check_vault_path():
    if not os.path.exists(ASSESSMENTS_PATH):
        print(f"ОШИБКА: vault не найден: {ASSESSMENTS_PATH}")
        sys.exit(1)
    print(f"Vault найден: {ASSESSMENTS_PATH}")

def load_assessment(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()

def is_shift_assessment(content):
    """Читает status из frontmatter, никогда текстовое поле **Оценка:**.
    CANDIDATE_LOW_CONFIDENCE исключается из публикации автоматически - это просто
    не VALIDATED_SHIFT, отдельной ветки логики не требуется."""
    frontmatter, _ = vault_write.parse_frontmatter(content)
    if frontmatter is None:
        return False
    return frontmatter.get("status") == "VALIDATED_SHIFT"

def get_human_correction(content):
    lines = content.splitlines()
    in_block = False
    corrections = []
    for line in lines:
        if line.strip() == "## Правка человека":
            in_block = True
            continue
        if in_block:
            if line.startswith("## "):
                break
            stripped = line.strip()
            if stripped and not stripped.startswith("<!--"):
                corrections.append(stripped)
    return "\n".join(corrections) if corrections else None

def find_latest_shift(exclude_published=True):
    check_vault_path()
    published = load_published_log() if exclude_published else set()
    pattern = os.path.join(ASSESSMENTS_PATH, "*.md")
    files = sorted(glob.glob(pattern), reverse=True)
    for filepath in files:
        filename = os.path.basename(filepath)
        if filename in published:
            print(f"Пропускаю (уже опубликован): {filename}")
            continue
        content = load_assessment(filepath)
        if is_shift_assessment(content):
            print(f"Найдена оценка VALIDATED_SHIFT: {filename}")
            return filepath, content
    return None, None

def load_published_log():
    if not os.path.exists(PUBLISHED_LOG):
        return set()
    with open(PUBLISHED_LOG, "r", encoding="utf-8") as f:
        return {line.strip() for line in f if line.strip()}

def mark_as_published(filename):
    os.makedirs(os.path.dirname(PUBLISHED_LOG), exist_ok=True)
    with open(PUBLISHED_LOG, "a", encoding="utf-8") as f:
        f.write(filename + "\n")
    print(f"Отмечен как опубликованный: {filename}")

SYSTEM_PROMPT = """Ты аналитик технологических сдвигов.

Твоя задача - описывать не продукт и не список функций, а то изменение в индустрии, которое произошло благодаря появлению проекта.

Пиши для технических руководителей, основателей компаний, инвесторов и инженеров одновременно.

СТРУКТУРА ОТВЕТА (строго соблюдать):

ОБЩИЙ ОБЪЁМ:
Весь пост без ссылок - максимум 650 знаков.
Если получается длиннее - сокращай абзац, а не финальную мысль.

[Название проекта] - [короткое определение через роль в экосистеме, не через функции]
[ссылка на репозиторий]

[1 абзац, максимум 3 коротких предложения, до 450 знаков]:
1. Что было до и что изменилось после.
2. Какой новый паттерн или распределение ценности он создал.

Меняет подход: [0-10]/10 - [3-5 слов]
Открывает возможности: [0-10]/10 - [3-5 слов]
Создаёт ценность: [0-10]/10 - [3-5 слов]
Приживётся на рынке: [0-10]/10 - [3-5 слов]

[Одна короткая финальная фраза, до 120 знаков]

Субъективная оценка на дату публикации.

ЗАПРЕЩЕНО:
- пересказ документации
- списки возможностей
- маркетинговые формулировки
- фразы: "позволяет", "предоставляет", "даёт возможность"
- markdown форматирование: никаких *, _, **, []()
- тяжёлые абстракции без простого объяснения: "инфраструктурный слой", "runtime", "персистентный", "архитектурная метафора"

ПЕРВАЯ ФРАЗА:
- должна описывать наблюдаемый факт
- запрещено начинать с метафор и абстракций
- запрещены формулировки: "архитектурный примитив", "новая парадигма", "трансформация экосистемы", "генеративная архитектура" и подобные
- читатель должен понять что произошло после первого предложения

СТИЛЬ:
- сначала факт, потом вывод
- конкретика важнее красивой формулировки
- если предложение нельзя пересказать другу за 10 секунд - переписать проще

ГЛАВНЫЙ ВОПРОС АНАЛИЗА:
Не "что делает этот проект?" а "как изменились разговоры, решения и архитектуры после его появления?"

Respond in Russian language only."""

def generate_post(assessment_content, human_correction=None):
    if not ANTHROPIC_API_KEY:
        print("ОШИБКА: ANTHROPIC_API_KEY не задан")
        sys.exit(1)
    client = Anthropic(api_key=ANTHROPIC_API_KEY)
    correction_note = ""
    if human_correction:
        correction_note = f"ВАЖНО: есть правка человека:\n{human_correction}\nИспользуй эту позицию - она финальная.\n"
    user_prompt = f"""Напиши пост для Telegram-канала на основе этой оценки проекта. Входной текст оценки или паттерна может быть на английском как внутренние данные - игнорируй язык входа и отвечай только на русском в голосе канала.

{correction_note}
ОЦЕНКА:
{assessment_content}

Верни только текст поста. Без пояснений."""
    print("Генерирую пост через Claude Sonnet...")
    response = client.messages.create(
        model=MODEL_CONFIG["sonnet"],
        output_config={"effort": "low"},
        max_tokens=4000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )
    post_text = "".join(block.text for block in response.content if block.type == "text").strip()
    # A refused or cut-off reply must not reach the public channel.
    if response.stop_reason != "end_turn" or not post_text:
        raise RuntimeError(f"Пост не сгенерирован: stop_reason={response.stop_reason}")
    print(f"Пост сгенерирован ({len(post_text)} знаков)")
    return post_text

def publish_to_telegram(text):
    if not TELEGRAM_BOT_TOKEN:
        print("ОШИБКА: TELEGRAM_BOT_TOKEN не задан")
        sys.exit(1)
    if not TELEGRAM_CHANNEL_ID:
        print("ОШИБКА: TELEGRAM_CHANNEL_ID не задан")
        sys.exit(1)
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHANNEL_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": False,
    }
    print(f"Публикую в канал {TELEGRAM_CHANNEL_ID}...")
    response = requests.post(url, json=payload, timeout=30)
    if response.status_code == 200:
        message_id = response.json()["result"]["message_id"]
        print(f"Опубликовано. Message ID: {message_id}")
        return True
    else:
        print(f"ОШИБКА Telegram API: {response.status_code}")
        print(response.text)
        return False

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", help="Конкретный файл оценки")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--include-published", action="store_true")
    args = parser.parse_args()

    if args.file:
        check_vault_path()
        filepath = os.path.join(ASSESSMENTS_PATH, args.file)
        if not os.path.exists(filepath):
            print(f"ОШИБКА: файл не найден: {filepath}")
            sys.exit(1)
        content = load_assessment(filepath)
        if not is_shift_assessment(content):
            print("ОШИБКА: status файла не VALIDATED_SHIFT")
            sys.exit(1)
        filename = args.file
    else:
        filepath, content = find_latest_shift(exclude_published=not args.include_published)
        if not filepath:
            print("Нет новых оценок VALIDATED_SHIFT для публикации.")
            sys.exit(0)
        filename = os.path.basename(filepath)

    human_correction = get_human_correction(content)
    if human_correction:
        print(f"Найдена правка человека:\n{human_correction}\n")
    else:
        print("Правок человека нет - использую оценку Claude.")

    post_text = generate_post(content, human_correction)
    post_text += f"\n\nГраф: {GRAPH_URL}"
    print("\n" + "-" * 50)
    print("ПОСТ:")
    print(post_text)
    print("-" * 50)
    print(f"Знаков: {len(post_text)}")

    if args.dry_run:
        print("\n[dry-run] Публикация пропущена.")
        return

    success = publish_to_telegram(post_text)
    if success:
        mark_as_published(filename)
        print(f"\nГотово. Файл: {filename}")
    else:
        print("\nПубликация не удалась.")
        sys.exit(1)

if __name__ == "__main__":
    main()
