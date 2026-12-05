# -*- coding: utf-8 -*-
"""
成员 A：数据采集与预处理（负责“进货”）—— 真实联网采集版
数据来源：
  通道一：RSS 聚合（人民网、中新网多个频道），拿到标题、发布时间、链接、摘要；
  通道二：中新网按日滚动列表页，补充更多新闻链接；
  通道三：进入新闻详情页抓取正文（非结构化数据）。
输出字段：
  title         新闻标题        （结构化）
  publish_time  发布时间        （结构化）
  source        新闻来源        （结构化）
  url           新闻链接        （结构化）
  content       新闻正文        （非结构化）
依赖：pip install requests beautifulsoup4 pandas feedparser
"""

import re
import time
import datetime
import requests
import pandas as pd
import feedparser
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed

# ====================== 配置区 ======================
TARGET_COUNT = 3200          # 目标条数（要求 >=3000）
DETAIL_WORKERS = 8           # 详情页并发线程数（不要调太大，礼貌采集）
DETAIL_SLEEP = 0.08          # 每个详情请求后的间隔（秒）
REQUEST_TIMEOUT = 12
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/120.0.0.0 Safari/537.36")
}

# RSS 频道池：(频道名, 地址, 来源标签)
RSS_FEEDS = [
    ("人民网时政", "http://www.people.com.cn/rss/politics.xml", "人民网"),
    ("人民网国际", "http://www.people.com.cn/rss/world.xml", "人民网"),
    ("人民网财经", "http://www.people.com.cn/rss/finance.xml", "人民网"),
    ("人民网社会", "http://www.people.com.cn/rss/society.xml", "人民网"),
    ("人民网法治", "http://www.people.com.cn/rss/legal.xml", "人民网"),
    ("人民网军事", "http://www.people.com.cn/rss/military.xml", "人民网"),
    ("人民网健康", "http://www.people.com.cn/rss/health.xml", "人民网"),
    ("人民网科教", "http://www.people.com.cn/rss/scitech.xml", "人民网"),
    ("人民网文化", "http://www.people.com.cn/rss/culture.xml", "人民网"),
    ("人民网观点", "http://www.people.com.cn/rss/opinion.xml", "人民网"),
    ("人民网理论", "http://www.people.com.cn/rss/theory.xml", "人民网"),
    ("人民网教育", "http://www.people.com.cn/rss/edu.xml", "人民网"),
    ("人民网环保", "http://www.people.com.cn/rss/NY.xml", "人民网"),
    ("人民网能源", "http://www.people.com.cn/rss/energy.xml", "人民网"),
    ("人民网房产", "http://www.people.com.cn/rss/house.xml", "人民网"),
    ("人民网汽车", "http://www.people.com.cn/rss/auto.xml", "人民网"),
    ("人民网旅游", "http://www.people.com.cn/rss/travel.xml", "人民网"),
    ("人民网读书", "http://www.people.com.cn/rss/book.xml", "人民网"),
    ("人民网传媒", "http://www.people.com.cn/rss/media.xml", "人民网"),
    ("人民网图片", "http://www.people.com.cn/rss/pic.xml", "人民网"),
    ("人民网体育", "http://www.people.com.cn/rss/sports.xml", "人民网"),
    ("人民网游戏", "http://www.people.com.cn/rss/game.xml", "人民网"),
    ("人民网港澳", "http://www.people.com.cn/rss/haixia.xml", "人民网"),
    ("人民网两会", "http://www.people.com.cn/rss/npc.xml", "人民网"),
    ("人民网政协", "http://www.people.com.cn/rss/cppcc.xml", "人民网"),
    ("中新网滚动", "https://www.chinanews.com.cn/rss/scroll-news.xml", "中国新闻网"),
    ("中新网时政", "https://www.chinanews.com.cn/rss/china.xml", "中国新闻网"),
    ("中新网国际", "https://www.chinanews.com.cn/rss/world.xml", "中国新闻网"),
    ("中新网财经", "https://www.chinanews.com.cn/rss/finance.xml", "中国新闻网"),
    ("中新网社会", "https://www.chinanews.com.cn/rss/society.xml", "中国新闻网"),
    ("中新网健康", "https://www.chinanews.com.cn/rss/health.xml", "中国新闻网"),
    ("中新网教育", "https://www.chinanews.com.cn/rss/edu.xml", "中国新闻网"),
    ("中新网文化", "https://www.chinanews.com.cn/rss/culture.xml", "中国新闻网"),
    ("中新网理论", "https://www.chinanews.com.cn/rss/theory.xml", "中国新闻网"),
    ("中新网体育", "https://www.chinanews.com.cn/rss/sports.xml", "中国新闻网"),
]

# 中新网按日滚动列表页（近期连续日期，用于热点趋势分析）
SCROLL_DAYS = ["2026/1205", "2026/1204", "2026/1203", "2026/1202",
               "2026/1201", "2026/1130", "2026/1129", "2026/1128"]
SCROLL_URL = "https://www.chinanews.com.cn/scroll-news/{day}/news.shtml"
# ====================================================


def _clean_html(raw: str) -> str:
    """去掉 HTML 标签与多余空白"""
    if not raw:
        return ""
    txt = re.sub(r"<[^>]+>", " ", str(raw))
    txt = txt.replace("&nbsp;", " ").replace("&amp;", "&")
    return re.sub(r"\s+", " ", txt).strip()


def _fmt_time(parsed) -> str:
    """RSS 时间结构 -> 'YYYY-MM-DD HH:MM'"""
    try:
        dt = datetime.datetime(*parsed[:6])
        return dt.strftime("%Y-%m-%d %H:%M")
    except Exception:
        return ""


# ---------------- 通道一：RSS 聚合 ----------------
def collect_from_rss() -> list:
    """解析所有 RSS 频道，返回 [{title, publish_time, source, url, summary}]"""
    rows, seen = [], set()
    print(f"[RSS] 开始解析 {len(RSS_FEEDS)} 个频道 ...")
    for name, url, source in RSS_FEEDS:
        try:
            feed = feedparser.parse(url)
            cnt = 0
            for e in feed.entries:
                link = getattr(e, "link", "") or ""
                if not link or link in seen:
                    continue
                seen.add(link)
                rows.append({
                    "title": _clean_html(getattr(e, "title", "")),
                    "publish_time": _fmt_time(getattr(e, "published_parsed", None)),
                    "source": source,
                    "url": link,
                    "summary": _clean_html(getattr(e, "summary", "")),
                })
                cnt += 1
            print(f"  {name}: 新增 {cnt} 条")
        except Exception as ex:
            print(f"  {name}: 解析失败 {ex}")
    print(f"[RSS] 合计去重后 {len(rows)} 条")
    return rows


# ---------------- 通道二：按日滚动列表页 ----------------
def collect_from_scroll() -> list:
    """解析中新网按日滚动页，补充新闻链接"""
    rows = []
    pat = re.compile(r"/\d{4}/\d{2}-\d{2}/\d+\.shtml")
    for day in SCROLL_DAYS:
        try:
            r = requests.get(SCROLL_URL.format(day=day), headers=HEADERS,
                             timeout=REQUEST_TIMEOUT)
            r.encoding = "utf-8"
            soup = BeautifulSoup(r.text, "html.parser")
            cnt = 0
            for a in soup.find_all("a", href=True):
                href = a["href"]
                if not pat.search(href):
                    continue
                link = href if href.startswith("http") else "https://www.chinanews.com.cn" + href
                title = a.get_text(strip=True)
                if len(title) < 6:
                    continue
                rows.append({
                    "title": title,
                    "publish_time": "",
                    "source": "中国新闻网",
                    "url": link,
                    "summary": "",
                })
                cnt += 1
            print(f"  滚动页 {day}: 新增 {cnt} 条")
        except Exception as ex:
            print(f"  滚动页 {day}: 失败 {ex}")
    print(f"[滚动页] 合计 {len(rows)} 条")
    return rows


# ---------------- 通道三：详情页抓正文 ----------------
def fetch_detail(item: dict) -> dict:
    """请求新闻详情页，提取正文；失败时回退用 RSS 摘要"""
    content = ""
    try:
        r = requests.get(item["url"], headers=HEADERS, timeout=REQUEST_TIMEOUT)
        r.encoding = "utf-8"
        soup = BeautifulSoup(r.text, "html.parser")

        body = soup.select_one(".left_zw") or soup.select_one(".content") or soup.select_one("#cont_1_1_2")
        if body:
            content = body.get_text(" ", strip=True)

        # 详情页发布时间最准确，统一以详情页为准（覆盖 RSS 自带时间）
        m = re.search(r"(\d{4})年(\d{1,2})月(\d{1,2})日\s*(\d{1,2}):(\d{2})", r.text)
        if m:
            y, mo, d, hh, mm = m.groups()
            item["publish_time"] = f"{y}-{int(mo):02d}-{int(d):02d} {int(hh):02d}:{mm}"
        time.sleep(DETAIL_SLEEP)
    except Exception:
        content = ""
    if not content:
        content = item.get("summary", "")
    # 详情页时间缺失时，从中新网链接中的日期兜底（/2026/12-04/）
    if not item.get("publish_time"):
        m2 = re.search(r"/(\d{4})/(\d{2})-(\d{2})/", item.get("url", ""))
        if m2:
            item["publish_time"] = f"{m2.group(1)}-{m2.group(2)}-{m2.group(3)} 00:00"
    item["content"] = content
    return item


def fetch_all_details(items: list) -> list:
    """多线程抓取详情页正文"""
    print(f"[详情页] 开始抓取 {len(items)} 个页面（并发 {DETAIL_WORKERS}）...")
    done, out = 0, []
    with ThreadPoolExecutor(max_workers=DETAIL_WORKERS) as pool:
        futs = [pool.submit(fetch_detail, it) for it in items]
        for fu in as_completed(futs):
            out.append(fu.result())
            done += 1
            if done % 500 == 0:
                print(f"  已完成 {done}/{len(items)}")
    print(f"[详情页] 抓取完成 {len(out)} 条")
    return out


# ---------------- 数据预处理 ----------------
def clean_content(text: str) -> str:
    """清洗正文：去 HTML 残留、多余空白、特殊符号"""
    text = _clean_html(text)
    text = re.sub(r"[^\u4e00-\u9fa5a-zA-Z0-9，。！？；：、（）()《》“”‘’%\- ]", "", text)
    return text.strip()


def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    df["title"] = df["title"].astype(str).str.strip()
    df["content"] = df["content"].map(clean_content)
    # 去掉标题里的站点后缀
    df["title"] = df["title"].str.replace(r"[-_—]\s*(中新网|人民网).*$", "", regex=True)
    # 标题去重 + 链接去重
    df = df.drop_duplicates(subset=["title"], keep="first")
    df = df.drop_duplicates(subset=["url"], keep="first")
    # 过滤空正文与过短正文
    df = df[df["content"].str.len() > 20]
    df = df[df["title"].str.len() >= 6]
    return df.reset_index(drop=True)


def main():
    t0 = time.time()

    # 1) 汇总两个列表通道并按链接去重
    items = collect_from_rss()
    items += collect_from_scroll()
    unique, seen = [], set()
    for it in items:
        if it["url"] in seen:
            continue
        seen.add(it["url"])
        unique.append(it)
    print(f"[合并] 链接去重后待抓取 {len(unique)} 条")

    # 2) 抓详情页正文
    detailed = fetch_all_details(unique)

    # 3) 预处理
    df = pd.DataFrame(detailed)
    df = df[["title", "publish_time", "source", "url", "content"]]
    df = preprocess(df)

    # 4) 性能统计
    elapsed = time.time() - t0
    speed = len(df) / elapsed if elapsed > 0 else 0

    df.to_csv("news.csv", index=False, encoding="utf-8-sig")
    df.head(100).to_csv("sample_100.csv", index=False, encoding="utf-8-sig")

    print("=" * 60)
    print(f"采集原始条数：{len(unique)}")
    print(f"清洗去重后有效条数：{len(df)}")
    print(f"总耗时：{elapsed:.1f} 秒")
    print(f"平均速率：{speed:.1f} 条/秒")
    print(f"达标情况：{'达标（>=3000）' if len(df) >= 3000 else '未达 3000，需增加频道或日期'}")
    print(f"来源分布：{df['source'].value_counts().to_dict()}")
    print("已输出：news.csv、sample_100.csv")
    print("=" * 60)


if __name__ == "__main__":
    main()
