# week_06_exercise_7.py - 課堂練習 7：讀取博客來 robots.txt，檢查 GPTBot、一般爬蟲與 Content-Signal
# 來源：https://www.books.com.tw/robots.txt

import requests

ROBOTS_URL = "https://www.books.com.tw/robots.txt"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseBot/1.0 (A130E113 Week06)"
}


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
            agents.append(v.lower())
            groups.setdefault(v.lower(), {"disallow": [], "content-signal": {}})
        elif kl == "disallow" and agents:
            seen_rule = True
            for agent in agents:
                groups[agent]["disallow"].append(v)
        elif kl == "content-signal" and agents:
            seen_rule = True
            for item in v.split(","):
                if "=" in item:
                    sn, sv = (x.strip().lower() for x in item.split("=", 1))
                    for agent in agents:
                        groups[agent]["content-signal"][sn] = sv
    return groups


try:
    resp = requests.get(ROBOTS_URL, headers=HEADERS, timeout=10)
    resp.raise_for_status()
    resp.encoding = "utf-8-sig"
    groups = parse_groups(resp.text)

    print("(1) GPTBot Disallow：", groups.get("gptbot", {}).get("disallow", []))
    star_disallow = groups.get("*", {}).get("disallow", [])
    print(f"(2) User-agent: * Disallow（共 {len(star_disallow)} 項）：")
    for path in star_disallow:
        print("   ", path)

    signals = groups.get("*", {}).get("content-signal", {})
    print("(3) Content-Signal：", signals)
except requests.RequestException as e:
    print(f"連線失敗：{e}")
    print("課程參考解答：GPTBot Disallow: /；search = yes, ai-train = no")
