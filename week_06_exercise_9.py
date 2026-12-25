# week_06_exercise_9.py - 課堂練習 9：爬取 Quotes to Scrape 全部名言並寫入 SQLite 資料庫
# 來源：http://quotes.toscrape.com/

import logging
import re
import sqlite3
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

BASE = "http://quotes.toscrape.com/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseBot/1.0 (A130E113 Week06)"
}
DB_PATH = Path(__file__).with_name("quotes_sqlite.db")
LOG_PATH = Path(__file__).with_name("week_06_exercise_9.log")
MAX_PAGES = 50
SLEEP_SECONDS = 1

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("week_06_exercise_9_Quotes_sqlite")

conn = sqlite3.connect(DB_PATH)
conn.execute(
    """
    CREATE TABLE IF NOT EXISTS quotes (
        quote      TEXT PRIMARY KEY,
        author     TEXT NOT NULL,
        tags       TEXT,
        page       INTEGER,
        scraped_at TEXT
    )
    """
)
logger.info("已連線 SQLite：%s，資料表 quotes 準備好", DB_PATH.name)

session = requests.Session()
session.headers.update(HEADERS)

try:
    robots_url = urljoin(BASE, "/robots.txt")
    resp = session.get(robots_url, timeout=10)
    logger.info("robots.txt 狀態碼：%s", resp.status_code)
    if 200 <= resp.status_code < 300:
        rp = RobotFileParser()
        rp.parse(resp.text.splitlines())
        allowed = rp.can_fetch(HEADERS["User-Agent"], BASE)
    elif 400 <= resp.status_code < 500:
        allowed = True
    else:
        allowed = False

    if not allowed:
        logger.error("robots.txt 不允許爬取 %s，停止", BASE)
        conn.close()
        sys.exit(1)
    logger.info("robots.txt 檢查：允許爬取 %s", BASE)

    page = 1
    inserted_total = 0
    quote_with_apostrophe = 0
    while page <= MAX_PAGES:
        url = urljoin(BASE, f"/page/{page}/")
        resp = session.get(url, timeout=10)
        logger.info("第 %s 頁 狀態碼 %s：%s", page, resp.status_code, url)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")
        cards = soup.select("div.quote")
        if not cards:
            logger.info("第 %s 頁沒有資料，停止", page)
            break

        now = datetime.now().isoformat(timespec="seconds")
        rows = []
        for card in cards:
            text = card.select_one("span.text").get_text(strip=True)
            quote = re.sub(r'^[“"]|[”"]$', "", text)
            author = card.select_one("small.author").get_text(strip=True)
            tags = ";".join(t.get_text(strip=True) for t in card.select("a.tag"))
            rows.append((quote, author, tags, page, now))
            if "'" in quote or "'" in author:
                quote_with_apostrophe += 1

        cur = conn.executemany(
            "INSERT OR IGNORE INTO quotes VALUES (?, ?, ?, ?, ?)", rows
        )
        conn.commit()
        inserted_total += cur.rowcount
        logger.info("第 %s 頁：抓到 %s 句、新增 %s 筆", page, len(rows), cur.rowcount)

        page += 1
        time.sleep(SLEEP_SECONDS)

    if page > MAX_PAGES:
        logger.warning("達到 MAX_PAGES=%s，資料可能沒抓完", MAX_PAGES)
except requests.RequestException as e:
    logger.error("請求失敗：%s", e)
    conn.close()
    sys.exit(1)

total = conn.execute("SELECT COUNT(*) FROM quotes").fetchone()[0]
authors = conn.execute("SELECT COUNT(DISTINCT author) FROM quotes").fetchone()[0]
logger.info("本次新增 %s 筆；資料表共 %s 筆、%s 位作者", inserted_total, total, authors)
logger.info("含單引號 ' 的名言或作者：%s 筆", quote_with_apostrophe)
conn.close()
