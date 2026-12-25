# week_06_exercise_12.py - 課堂練習 12：刪除 quotes_sqlite.db 中 tag 含 paraphrased 的名言

import logging
import sqlite3
import sys
from pathlib import Path

DB_PATH = Path(__file__).with_name("quotes_sqlite.db")
LOG_PATH = Path(__file__).with_name("week_06_exercise_12.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("week_06_exercise_12_Quotes_delete")

if not DB_PATH.exists():
    logger.error("找不到 %s，請先執行 week_06_exercise_9.py", DB_PATH.name)
    sys.exit(1)

conn = sqlite3.connect(DB_PATH)

before_count = conn.execute("SELECT COUNT(*) FROM quotes").fetchone()[0]
logger.info("DELETE 前資料總筆數：%d", before_count)

# 刪除前先用 SELECT 驗證對象
targets = conn.execute(
    "SELECT author, tags, substr(quote, 1, 50) FROM quotes WHERE ';' || COALESCE(tags, '') || ';' LIKE ?",
    ("%;paraphrased;%",),
).fetchall()
logger.info("DELETE 前確認：符合條件共 %d 筆 → %s", len(targets), targets)

cur = conn.execute(
    "DELETE FROM quotes WHERE ';' || COALESCE(tags, '') || ';' LIKE ?",
    ("%;paraphrased;%",),
)
conn.commit()

after_count = conn.execute("SELECT COUNT(*) FROM quotes").fetchone()[0]
logger.info("DELETE 完成：刪了 %d 筆，剩餘 %d 筆", cur.rowcount, after_count)

conn.close()
