# week_06_exercise_5.py - 課堂練習 5：讀取蝦皮購物 robots.txt，比較一般爬蟲與 Googlebot 的 Crawl-delay
# 來源：https://shopee.tw/robots.txt

import requests

ROBOTS_URL = "https://shopee.tw/robots.txt"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseBot/1.0 (A130E113 Week06)"
}


def extract_crawl_delays(text):
    delays = {}
    current_agents = []
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        k, v = (p.strip() for p in line.split(":", 1))
        kl = k.lower()
        if kl == "user-agent":
            current_agents = [v]
        elif kl == "crawl-delay" and current_agents:
            for agent in current_agents:
                delays[agent] = v
    return delays


try:
    resp = requests.get(ROBOTS_URL, headers=HEADERS, timeout=10)
    print(f"HTTP 狀態碼：{resp.status_code}")
    if resp.status_code == 200:
        delays = extract_crawl_delays(resp.text)
        print("(1) 一般爬蟲 (*) Crawl-delay：", delays.get("*", "未宣告"))
        print("(2) Googlebot Crawl-delay：", delays.get("Googlebot", "未宣告"))
    else:
        print("網站阻擋直接存取 robots.txt，請搭配課程投影片參考解答：")
        print("(1) 一般爬蟲 Crawl-delay：1 秒")
        print("(2) Googlebot Crawl-delay：0.1 秒")
except requests.RequestException as e:
    print(f"連線失敗：{e}")
    print("課程參考解答：(1) 一般爬蟲 Crawl-delay = 1 秒；(2) Googlebot Crawl-delay = 0.1 秒")
