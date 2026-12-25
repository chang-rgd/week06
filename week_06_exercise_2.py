# week_06_exercise_2.py - 課堂練習 2：登入 Quotes to Scrape 並爬取第一頁名言存成 quotes_first_page.csv
# 來源：http://quotes.toscrape.com/login

import logging
import sys
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

LOGIN_URL = "http://quotes.toscrape.com/login"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseBot/1.0 (A130E113 Week06)"
}
ACCOUNT = {"username": "student", "password": "demo"}
LOG_PATH = Path(__file__).with_name("week_06_ex2_Quotes_login.log")
CSV_PATH = Path(__file__).with_name("quotes_first_page.csv")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("week_06_exercise_2_Quotes_login")

session = requests.Session()
session.headers.update(HEADERS)

try:
    resp = session.get(LOGIN_URL, timeout=10)
    resp.raise_for_status()
    token = BeautifulSoup(resp.text, "html.parser").select_one("input[name=csrf_token]")["value"]
    logger.info("GET /login：狀態碼 %s，cookie=%s", resp.status_code, list(session.cookies.keys()))

    resp = session.post(LOGIN_URL, data={"csrf_token": token, **ACCOUNT}, timeout=10)
    resp.raise_for_status()
except requests.RequestException as e:
    logger.error("請求失敗：%s", e)
    sys.exit(1)

soup = BeautifulSoup(resp.text, "html.parser")
if soup.select_one('a[href="/logout"]') is None:
    logger.error("登入失敗：頁面沒有 Logout 連結")
    sys.exit(1)
logger.info("登入成功：狀態碼 %s，轉址到 %s", resp.status_code, resp.url)

rows = []
for card in soup.select("div.quote"):
    rows.append(
        {
            "page": 1,
            "quote": card.select_one("span.text").get_text(strip=True),
            "author": card.select_one("small.author").get_text(strip=True),
            "tags": ";".join(t.get_text(strip=True) for t in card.select("a.tag")),
        }
    )

if not rows:
    logger.error("第一頁找不到任何 div.quote")
    sys.exit(1)

logger.info("第 1 頁：%s 句", len(rows))
df = pd.DataFrame(rows)
df.to_csv(CSV_PATH, index=False, encoding="utf-8-sig")
logger.info("已存檔 %s：%s 筆", CSV_PATH.name, len(df))

print(df.shape)
print("作者人數：", df["author"].nunique())
print(df.head(3).to_string(index=False))
