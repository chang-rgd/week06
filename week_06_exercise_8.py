# week_06_exercise_8.py - 課堂練習 8：解析 iThome 的 robots.txt 並擷取 Content-Signal 資訊
# 來源：https://www.ithome.com.tw/robots.txt

import logging
import sys
import time
from pathlib import Path
from urllib import robotparser

import requests

ROBOTS_URL = "https://www.ithome.com.tw/robots.txt"
MY_USER_AGENT = "MyCustomBot"
AI_BOTS = ["GPTBot", "ClaudeBot"]
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseBot/1.0 (A130E113 Week06)"
}
SIGNAL_MEANING = {
    "search": "建立搜尋索引、提供搜尋結果（不含 AI 摘要）",
    "ai-input": "把內容即時餵給 AI 模型（例如 RAG、AI 回答時引用）",
    "ai-train": "拿來訓練或微調 AI 模型",
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(Path(__file__).with_name("w06_ex8_RobotsiThome.log"), encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("week_06_exercise_8_iThome_robots")
logger.info("Python %s", sys.version.split()[0])


def read_robots(robots_url):
    rp = robotparser.RobotFileParser(robots_url)
    resp = requests.get(robots_url, headers=HEADERS, timeout=10)
    if 200 <= resp.status_code < 300:
        resp.encoding = "utf-8"
        rp.parse(resp.text.splitlines())
    elif resp.status_code in (401, 403):
        rp.disallow_all = True
    elif 400 <= resp.status_code < 500:
        rp.allow_all = True
    else:
        rp.disallow_all = True
    logger.info("robots.txt 狀態碼 %s：%s", resp.status_code, robots_url)
    return rp, resp.text if 200 <= resp.status_code < 300 else ""


def parse_content_signals(robots_text):
    groups = {}
    agents = []
    seen_rule = False
    for line in robots_text.splitlines():
        line = line.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        key = key.lower()
        if key == "user-agent":
            if seen_rule:
                agents, seen_rule = [], False
            agents.append(value.lower())
            groups.setdefault(value.lower(), {})
            continue
        seen_rule = True
        if key == "content-signal" and agents:
            for item in value.split(","):
                if "=" in item:
                    name, val = (x.strip().lower() for x in item.split("=", 1))
                    for agent in agents:
                        groups[agent][name] = val
    return groups


def content_signals_for(groups, user_agent):
    ua = user_agent.lower()
    if ua in groups:
        return ua, groups[ua]
    return "*", groups.get("*", {})


try:
    rp, robots_text = read_robots(ROBOTS_URL)
except requests.RequestException as e:
    logger.error("讀取失敗：%s", e)
    sys.exit(1)

test_urls = {
    "首頁": "https://www.ithome.com.tw/",
    "最新新聞": "https://www.ithome.com.tw/latest",
    "單篇新聞": "https://www.ithome.com.tw/news/171234",
    "站內搜尋": "https://www.ithome.com.tw/search/python",
    "會員登入": "https://www.ithome.com.tw/user/login/",
    "CSS 檔": "https://www.ithome.com.tw/misc/a.css",
}

for name, url in test_urls.items():
    status = "允許" if rp.can_fetch(MY_USER_AGENT, url) else "禁止"
    logger.info("%-6s [%s] %s", name, status, url)

delay = rp.crawl_delay(MY_USER_AGENT)
logger.info("Crawl-delay：%s 秒", delay)
for bot in AI_BOTS:
    status = "允許" if rp.can_fetch(bot, test_urls["最新新聞"]) else "禁止"
    logger.info("%-10s 爬 /latest：[%s]", bot, status)

groups = parse_content_signals(robots_text)
declared = {agent: sig for agent, sig in groups.items() if sig}
if not declared:
    logger.info("Content-Signal：沒有宣告")
else:
    logger.info("Content-Signal：有宣告，出現在群組 %s", list(declared))
    group, signals = content_signals_for(groups, MY_USER_AGENT)
    logger.info("%s 適用 User-agent: %s 群組", MY_USER_AGENT, group)
    for name in list(SIGNAL_MEANING) + [n for n in signals if n not in SIGNAL_MEANING]:
        value = signals.get(name, "未宣告")
        meaning = SIGNAL_MEANING.get(name, "（其他訊號）")
        logger.info("  %-8s = %-6s %s", name, value, meaning)
