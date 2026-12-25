# Week 06：分頁爬取、資料儲存與爬蟲規範

崑山科技大學資訊工程學系 第115學年度 第1學期｜Python 爬蟲實務應用

## 練習清單
- **課堂練習 1**（`week_06_exercise_1.py`）：`while` 分頁爬取 Quotes to Scrape 全部名言 → `quotes_all.csv` + `week_06_ex1_Quotes_all.log`
- **課堂練習 2**（`week_06_exercise_2.py`）：`Session` + CSRF Token 登入後爬取第一頁名言 → `quotes_first_page.csv` + `week_06_ex2_Quotes_login.log`
- **課堂練習 3**（`week_06_exercise_3.py`）：登入狀態逐頁爬取全部名言 → `quotes_all.csv` + `week_06_ex3_Quotes_login.log`
- **課堂練習 4**（`week_06_exercise_4.py`）：解析 Hacker News `robots.txt`（`Crawl-delay: 30`、禁止項目）
- **課堂練習 5**（`week_06_exercise_5.py`）：解析蝦皮購物 `robots.txt`（一般爬蟲 `1` 秒、`Googlebot` `0.1` 秒）
- **課堂練習 6**（`week_06_exercise_6.py`）：解析 MoneyDJ `robots.txt`（`Allow: /ads.txt`、封鎖的 AI 訓練爬蟲）
- **課堂練習 7**（`week_06_exercise_7.py`）：解析博客來 `robots.txt`（`GPTBot`、`*` 禁止項目與 `Content-Signal`）
- **課堂練習 8**（`week_06_exercise_8.py`）：以 `robotparser` 判讀 iThome `robots.txt` 並擷取 `Content-Signal` → `w06_ex8_RobotsiThome.log`
- **課堂練習 9**（`week_06_exercise_9.py`）：爬取全部名言寫入 SQLite `quotes_sqlite.db` → `week_06_exercise_9.log`
- **課堂練習 10**（`week_06_exercise_10.py`）：SQLite `SELECT` / `pd.read_sql_query` 查詢 Q1~Q4 → `week_06_exercise_10.log`
- **課堂練習 11**（`week_06_exercise_11.py`）：先備份再執行 `UPDATE`（空 tags → `NULL`、彎引號 `’` → 直引號 `'`）→ `week_06_exercise_11.log`
- **課堂練習 12**（`week_06_exercise_12.py`）：先 `SELECT` 確認再 `DELETE` 含 `paraphrased` 標籤的名言 → `week_06_exercise_12.log`
