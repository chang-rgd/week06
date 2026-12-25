# week_06_exercise_1.py - 課堂練習 1：爬取 Quotes to Scrape 全部名言存成 quotes_all.csv 並記錄 log
# 來源：http://quotes.toscrape.com/

import logging
import random
import time
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE_URL = "http://quotes.toscrape.com"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseBot/1.0 (A130E113 Week06)"
}
CSV_PATH = Path(__file__).with_name("quotes_all.csv")
LOG_PATH = Path(__file__).with_name("week_06_ex1_Quotes_all.log")
MAX_PAGES = 50

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("w06_ex1_Quotes")

session = requests.Session()
session.headers.update(HEADERS)

logger.info("開始爬取 %s", BASE_URL)
rows = []
page = 1
while page <= MAX_PAGES:
    url = f"{BASE_URL}/page/{page}/"
    resp = session.get(url, timeout=10)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    cards = soup.select("div.quote")
    if not cards:
        logger.info("第 %s 頁沒有資料，停止", page)
        break

    for card in cards:
        rows.append(
            {
                "page": page,
                "quote": card.select_one("span.text").get_text(strip=True),
                "author": card.select_one("small.author").get_text(strip=True),
                "tags": ";".join(t.get_text(strip=True) for t in card.select("a.tag")),
            }
        )
    logger.info("第 %s 頁：%s 句", page, len(cards))
    page += 1
    time.sleep(random.uniform(1, 2))

if page > MAX_PAGES:
    logger.warning("達到 MAX_PAGES=%s，資料可能沒抓完", MAX_PAGES)

df = pd.DataFrame(rows)
df.to_csv(CSV_PATH, index=False, encoding="utf-8-sig")
logger.info("已存檔 %s：%s 筆", CSV_PATH.name, len(df))

print(df.shape)
print("不重複名言：", df["quote"].nunique())
print("作者人數：", df["author"].nunique())
