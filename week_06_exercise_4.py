# week_06_exercise_4.py - 課堂練習 4：讀取 Hacker News 的 robots.txt，確認 Crawl-delay 與禁止項目
# 來源：https://news.ycombinator.com/robots.txt

from urllib import robotparser

import requests

ROBOTS_URL = "https://news.ycombinator.com/robots.txt"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseBot/1.0 (A130E113 Week06)"
}

resp = requests.get(ROBOTS_URL, headers=HEADERS, timeout=10)
resp.raise_for_status()
text = resp.text

print("=== Hacker News robots.txt 原文 ===")
print(text)

rp = robotparser.RobotFileParser(ROBOTS_URL)
rp.parse(text.splitlines())

print("=== 解析結果 ===")
print("(1) Crawl-delay：", rp.crawl_delay("*"), "秒")
disallows = [line.strip() for line in text.splitlines() if line.strip().lower().startswith("disallow:")]
print(f"(2) User-agent: * 禁止項目（共 {len(disallows)} 項）：")
for item in disallows:
    print("   ", item)
