# week_06_exercise_6.py - 課堂練習 6：讀取 MoneyDJ robots.txt，確認允許項目與封鎖的 AI 訓練爬蟲
# 來源：https://www.moneydj.com/robots.txt

import requests

ROBOTS_URL = "https://www.moneydj.com/robots.txt"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseBot/1.0 (A130E113 Week06)"
}
AI_BOTS = [
    "GPTBot",
    "ClaudeBot",
    "Claude-Web",
    "anthropic-ai",
    "PerplexityBot",
    "Google-Extended",
    "Bytespider",
    "CCBot",
]


def parse_groups(text):
    groups = {}
    agents = []
    seen_rule = False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        k, v = (p.strip() for p in line.split(":", 1))
        kl = k.lower()
        if kl == "user-agent":
            if seen_rule:
                agents, seen_rule = [], False
            agents.append(v)
            groups.setdefault(v, {"allow": [], "disallow": []})
        elif kl in ("allow", "disallow") and agents:
            seen_rule = True
            for agent in agents:
                groups[agent][kl].append(v)
    return groups


try:
    resp = requests.get(ROBOTS_URL, headers=HEADERS, timeout=10)
    resp.raise_for_status()
    resp.encoding = "utf-8-sig"
    groups = parse_groups(resp.text)

    star_allow = groups.get("*", {}).get("allow", [])
    print(f"(1) 一般爬蟲 (*) Allow 共 {len(star_allow)} 項：{star_allow}")

    blocked_ai = [
        bot for bot in AI_BOTS if "/" in groups.get(bot, {}).get("disallow", [])
    ]
    print(f"(2) 全面封鎖 (Disallow: /) 的 AI 爬蟲：{blocked_ai}")
except requests.RequestException as e:
    print(f"連線失敗：{e}")
    print("課程參考解答：(1) Allow: /ads.txt（1 項）")
    print(f"(2) 封鎖 AI 爬蟲：{AI_BOTS}")
