# week_06_exercise_11.py - 課堂練習 11：備份並更新 quotes_sqlite.db 資料
# Q1：將沒有 tag 的名言，tags 欄位改成 NULL
# Q2：將有彎引號 ’ 的名言，統一改成直引號 '

import logging
import shutil
import sqlite3
import sys
from pathlib import Path

DB_PATH = Path(__file__).with_name("quotes_sqlite.db")
BACKUP_PATH = Path(__file__).with_name("quotes_sqlite_backup.db")
LOG_PATH = Path(__file__).with_name("week_06_exercise_11.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("week_06_exercise_11_Quotes_update")

if not DB_PATH.exists():
    logger.error("找不到 %s，請先執行 week_06_exercise_9.py", DB_PATH.name)
    sys.exit(1)

# 保險做法：先備份一份資料庫
shutil.copy2(DB_PATH, BACKUP_PATH)
logger.info("已建立備份：%s", BACKUP_PATH.name)

conn = sqlite3.connect(DB_PATH)

# Q1：沒有 tag 的名言（空字串 ''）→ tags 改成 NULL
cur1 = conn.execute("UPDATE quotes SET tags = NULL WHERE tags = ''")
conn.commit()
logger.info("Q1 UPDATE：將 %d 筆空 tags 改為 NULL", cur1.rowcount)

# Q2：將名言中的彎引號 ’ 統一改成直引號 '
cur2 = conn.execute(
    "UPDATE quotes SET quote = REPLACE(quote, ?, ?) WHERE quote LIKE ?",
    ("’", "'", "%’%"),
)
conn.commit()
logger.info("Q2 UPDATE：將 %d 筆含彎引號 ’ 的名言改為直引號 '", cur2.rowcount)

conn.close()
