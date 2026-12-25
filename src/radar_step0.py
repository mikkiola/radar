from ghapi.core import GhApi
import os
import requests
import time
from datetime import datetime, timedelta

GITHUB_TIMEOUT = 10
GITHUB_TOKEN = os.environ.get("GH_READ_TOKEN")
gh_api = GhApi(timeout=GITHUB_TIMEOUT, sync=True, token=GITHUB_TOKEN)

def fetch_hacker_news():
    print("\n📡 Hacker News...")
    url = "https://hn.algolia.com/api/v1/search"
    params = {"query": "open source AI agents MCP automation", "tags": "story", "hitsPerPage": 30}
    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        hits = r.json().get("hits", [])
        projects = []
        for h in hits:
            title = h.get("title", "")
            url_item = h.get("url", "")
            points = h.get("points", 0)
            if url_item and points > 10:
                projects.append({"title": title, "url": url_item, "score": points, "source": "HN"})
        print(f"   Найдено: {len(projects)}")
        return projects
    except Exception as e:
        print(f"   Ошибка: {e}")
        return []

def fetch_github():
    print("\n📡 GitHub Search...")
    cutoff = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

    # Срез 1 — новые: молодые проекты, ранний сигнал
    new_queries = [
        f"topic:ai-agents created:>{cutoff}",
        f"topic:mcp-server created:>{cutoff}",
        f"topic:llm-tools created:>{cutoff}",
    ]

    # Срез 2 — звёздные: подтверждённые паттерны с тягой
    hot_queries = [
        "topic:ai-agents pushed:>2025-01-01 stars:>500",
        "topic:mcp-server pushed:>2025-01-01 stars:>500",
        "topic:llm-tools pushed:>2025-01-01 stars:>500",
    ]

    projects = []

    for q in new_queries:
        try:
            res = gh_api.search.repos(
                q=q + " is:public fork:false archived:false stars:10..500",
                sort="updated",
                order="desc",
                per_page=10,
            )
            items = res.get("items", [])
            for item in items:
                projects.append({
                    "title": item["full_name"],
                    "description": item.get("description", ""),
                    "url": item["html_url"],
                    "score": item["stargazers_count"],
                    "source": "GitHub/new",
                })
            time.sleep(1)
        except Exception as e:
            print(f"   Ошибка '{q}': {e}")

    for q in hot_queries:
        try:
            res = gh_api.search.repos(
                q=q + " is:public fork:false archived:false",
                sort="stars",
                order="desc",
                per_page=10,
            )
            items = res.get("items", [])
            for item in items:
                projects.append({
                    "title": item["full_name"],
                    "description": item.get("description", ""),
                    "url": item["html_url"],
                    "score": item["stargazers_count"],
                    "source": "GitHub/hot",
                })
            time.sleep(1)
        except Exception as e:
            print(f"   Ошибка '{q}': {e}")

    print(f"   Найдено: {len(projects)}")
    return projects

def fetch_awesome_lists():
    print("\n📡 Awesome Lists...")
    awesome_repos = [
        "punkpeye/awesome-mcp-servers",
        "e2b-dev/awesome-ai-agents",
        "Hannibal046/Awesome-LLM",
        "awesome-selfhosted/awesome-selfhosted",
    ]
    results = []
    for repo in awesome_repos:
        try:
            owner, repo_name = repo.split("/", 1)
            data = gh_api.repos.get(owner=owner, repo=repo_name)
            results.append({
                "title": data.get("name", repo),
                "description": data.get("description", ""),
                "url": data.get("html_url", ""),
                "score": data.get("stargazers_count", 0),
                "topics": data.get("topics", []),
                "source": "AwesomeList"
            })
        except Exception as e:
            print(f"   Ошибка {repo}: {e}")
    print(f"   Найдено: {len(results)}")
    return results

def deduplicate(projects):
    seen = set()
    unique = []
    for p in projects:
        url = p["url"].rstrip("/").lower()
        if url not in seen:
            seen.add(url)
            unique.append(p)
    return unique
