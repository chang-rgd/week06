# week_06_exercise_3.py - 課堂練習 3：登入 Quotes to Scrape 並逐頁爬取全部名言存成 quotes_all.csv
# 來源：http://quotes.toscrape.com/login

import logging
import random
import sys
import time
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE = "http://quotes.toscrape.com"
LOGIN_URL = f"{BASE}/login"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseBot/1.0 (A130E113 Week06)"
}
ACCOUNT = {"username": "student", "password": "demo"}
MAX_PAGES = 50
LOG_PATH = Path(__file__).with_name("week_06_ex3_Quotes_login.log")
CSV_PATH = Path(__file__).with_name("quotes_all.csv")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("week_06_exercise_3_Quotes_login")

session = requests.Session()
session.headers.update(HEADERS)

logger.info("開始爬取 %s", LOGIN_URL)
try:
    resp = session.get(LOGIN_URL, timeout=10)
    resp.raise_for_status()
    token = BeautifulSoup(resp.text, "html.parser").select_one("input[name=csrf_token]")["value"]
    logger.info("GET /login：狀態碼 %s，cookie=%s", resp.status_code, list(session.cookies.keys()))
    time.sleep(random.uniform(1, 2))

    resp = session.post(LOGIN_URL, data={"csrf_token": token, **ACCOUNT}, timeout=10)
    resp.raise_for_status()
    logger.info("POST /login：狀態碼 %s，轉址到 %s", resp.status_code, resp.url)
except requests.RequestException as e:
    logger.error("請求失敗：%s", e)
    sys.exit(1)

soup = BeautifulSoup(resp.text, "html.parser")
if soup.select_one('a[href="/logout"]') is None:
    logger.error("登入失敗：頁面沒有 Logout 連結")
    sys.exit(1)
logger.info("登入成功")

rows = []
page = 1
while page <= MAX_PAGES:
    url = f"{BASE}/page/{page}/"
    try:
        resp = session.get(url, timeout=10)
        resp.raise_for_status()
    except requests.RequestException as e:
        logger.error("第 %s 頁請求失敗：%s", page, e)
        sys.exit(1)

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
    logger.info("第 %s 頁：%s 句（累計 %s 句）", page, len(cards), len(rows))
    page += 1
    time.sleep(random.uniform(1, 2))

if page > MAX_PAGES:
    logger.warning("達到 MAX_PAGES=%s，資料可能沒抓完", MAX_PAGES)
if not rows:
    logger.error("找不到任何 div.quote")
    sys.exit(1)

df = pd.DataFrame(rows)
df.to_csv(CSV_PATH, index=False, encoding="utf-8-sig")
logger.info("已存檔 %s：%s 筆", CSV_PATH.name, len(df))

print(df.shape)
print("每頁筆數：", df["page"].value_counts().sort_index().tolist())
print("作者人數：", df["author"].nunique())
