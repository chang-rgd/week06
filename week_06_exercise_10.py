# week_06_exercise_10.py - 課堂練習 10：從 quotes_sqlite.db 查詢 Q1~Q4 並記錄到 week_06_exercise_10.log

import logging
import sqlite3
import sys
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).with_name("quotes_sqlite.db")
LOG_PATH = Path(__file__).with_name("week_06_exercise_10.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("week_06_exercise_10_Quotes_select")

if not DB_PATH.exists():
    logger.error("找不到 %s，請先執行 week_06_exercise_9.py", DB_PATH.name)
    sys.exit(1)

conn = sqlite3.connect(DB_PATH)

# Q1: fetchone 查詢總句數與作者數
total, authors = conn.execute(
    "SELECT COUNT(*), COUNT(DISTINCT author) FROM quotes"
).fetchone()
logger.info("Q1 : 共 %s 句名言、%s 位作者", total, authors)

# Q2: qmark style 查詢 Albert Einstein 共幾句並印出前 3 句
author = "Albert Einstein"
rows = conn.execute(
    "SELECT quote FROM quotes WHERE author = ? ORDER BY page", (author,)
).fetchall()
logger.info("Q2 : %s 共 %s 句，前 3 句：", author, len(rows))
for (quote,) in rows[:3]:
    logger.info("   %s", quote[:60])

# Q3: for 迴圈印出句數最多的前 5 位作者
logger.info("Q3 : 句數最多的前 5 位作者：")
for name, n in conn.execute(
    """
    SELECT author, COUNT(*) AS n
    FROM quotes
    GROUP BY author
    ORDER BY n DESC, author
    LIMIT 5
    """
):
    logger.info("   %-18s %s", name, n)

# Q4: pd.read_sql_query 查詢 tag 含 love 的名言
loose = pd.read_sql_query(
    "SELECT quote, tags FROM quotes WHERE tags LIKE ?", conn, params=("%love%",)
)
exact = pd.read_sql_query(
    "SELECT quote, tags FROM quotes WHERE ';' || tags || ';' LIKE ?",
    conn,
    params=("%;love;%",),
)
logger.info("Q4 : tags LIKE '%%love%%'：%s 句；精確比對 love：%s 句", len(loose), len(exact))
extra = loose[~loose["quote"].isin(exact["quote"])]
logger.info("   多算的：%s", extra["tags"].tolist())

conn.close()
