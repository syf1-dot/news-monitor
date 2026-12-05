# -*- coding: utf-8 -*-
"""
成员 B：数据分析与异常告警逻辑（负责“加工”）
功能：
  1. 读取 A 产出的 news.csv；
  2. jieba 中文分词 -> 高频热点词 TOP10；统计新闻来源分布；
  3. 按日期聚合 -> 热点词随时间的提及量（热点趋势分析）；
  4. SnowNLP 情感打分（0~1，越低越负面），分数 < 0.2 标记为负面舆情告警；
  5. 关键词突增告警：某热点词当日提及量超过前 7 日均值 2 倍则告警；
  6. 结果写入 result.json 交给成员 C，并记录处理耗时与速率。
依赖：pip install pandas jieba snownlp
"""

import re
import time
import json
from collections import Counter, defaultdict

import pandas as pd
import jieba
import jieba.posseg as pseg
from snownlp import SnowNLP

# 中文停用词（过滤“的、了、是”等无意义虚词与新闻套话）
STOP_WORDS = {
    "的", "了", "是", "在", "和", "有", "就", "都", "而", "及", "与", "也",
    "不", "他", "她", "它", "这", "那", "我们", "你们", "他们", "一个", "一些",
    "目前", "相关", "表示", "记者", "报道", "通过", "进行", "问题", "情况",
    "涉及", "工作", "人员", "事件", "已经", "可以", "以及", "方面",
    "各项", "公开", "信息", "举措", "措施", "意见", "安排", "合理",
    "新华社", "中新网", "日电", "指出", "强调", "要求", "进一步", "持续",
    "不断", "全面", "重要", "发展", "推动", "加强", "推进", "落实",
    # 新闻高频通用词，滤掉后热点词更有区分度
    "中国", "国家", "建设", "服务", "企业", "技术", "创新", "产业",
    "文化", "经济", "社会", "新闻", "记者", "地区", "方面", "领域",
    "编辑", "国际", "项目", "单位", "平台", "产品", "全球", "责任编辑",
}
NEG_THRESHOLD = 0.2      # 情感分低于该阈值 -> 负面舆情告警
SURGE_RATIO = 2.0        # 突增告警：当日提及量 / 前几日均值 > 2
SURGE_LOOKBACK = 3       # 突增告警回看天数（与网页表头保持一致）
TREND_TOP_N = 5          # 趋势图展示前 N 个热点词


def strip_byline(text: str) -> str:
    """剥离新闻正文末尾的编辑署名、责任编辑等样板信息，避免污染词频"""
    text = re.sub(r"【编辑[：:][^】]*】", "", text)
    text = re.sub(r"(责任编辑|编辑|记者|来源|摄影)[：:]\s*[\u4e00-\u9fa5A-Za-z0-9]{1,10}", "", text)
    text = re.sub(r"\(完\)|（完）", "", text)
    return text


def main():
    t0 = time.time()

    # 1) 读取数据
    df = pd.read_csv("news.csv", encoding="utf-8-sig")
    total = len(df)
    df["publish_time"] = pd.to_datetime(df["publish_time"], errors="coerce")
    df["date"] = df["publish_time"].dt.strftime("%Y-%m-%d")
    print(f"待分析数据总量：{total}，有效日期 {df['date'].notna().sum()} 条")

    word_all = []
    alarm_list = []
    source_counter = Counter(df["source"])
    # 词 -> 日期 -> 提及量
    word_by_date = defaultdict(Counter)

    # 2) 逐条：分词 + 情感打分
    for _, row in df.iterrows():
        content = strip_byline(str(row["content"]))
        title = str(row["title"])
        date = row["date"] if isinstance(row["date"], str) else None

        # 中文分词 + 词性过滤（只保留名词）+ 停用词过滤 + 剔除数字/英文噪声
        words = pseg.lcut(content)
        words_filter = [w for w, flag in words
                        if w not in STOP_WORDS and len(w) >= 2
                        and not w.isdigit() and not w.isascii()
                        and flag.startswith("n")]
        word_all.extend(words_filter)

        # 统计每个词每天的提及量（用于趋势）
        if date:
            for w in set(words_filter):
                word_by_date[w][date] += 1

        # SnowNLP 情感倾向：0 极度负面，1 极度正面（取正文前 300 字判断，兼顾速度）
        score = SnowNLP(content[:300]).sentiments
        if score < NEG_THRESHOLD:
            alarm_list.append({
                "title": title,
                "source": str(row["source"]),
                "date": date or "",
                "sentiment_score": round(float(score), 4),
            })

    # 3) 热点词 TOP10
    word_counter = Counter(word_all)
    top10 = word_counter.most_common(10)
    top_words = [w for w, _ in top10[:TREND_TOP_N]]

    # 4) 热点趋势：取最近 8 天窗口，避免历史归档数据干扰趋势曲线
    max_date = pd.to_datetime(df["publish_time"]).max()
    window_start = (max_date - pd.Timedelta(days=7)).strftime("%Y-%m-%d")
    recent = df[df["date"] >= window_start]
    all_dates = sorted([d for d in recent["date"].dropna().unique()])
    print(f"趋势窗口：{all_dates[0] if all_dates else '-'} ~ "
          f"{all_dates[-1] if all_dates else '-'}，样本 {len(recent)} 条")

    trend_series = []
    for w in top_words:
        trend_series.append({
            "word": w,
            "counts": [word_by_date[w].get(d, 0) for d in all_dates],
        })

    # 5) 关键词突增告警：当日提及量超过前几日均值的 2 倍
    surge_alarms = []
    for w in top_words:
        series = [word_by_date[w].get(d, 0) for d in all_dates]
        for i in range(SURGE_LOOKBACK, len(series)):
            base = series[i - SURGE_LOOKBACK:i]
            avg = sum(base) / SURGE_LOOKBACK if base else 0
            if avg > 0 and series[i] > avg * SURGE_RATIO:
                surge_alarms.append({
                    "word": w,
                    "date": all_dates[i],
                    "count": series[i],
                    "avg_prev_days": round(avg, 1),
                    "ratio": round(series[i] / avg, 2),
                })

    # 6) 汇总结果
    result = {
        "total_count": total,
        "neg_threshold": NEG_THRESHOLD,
        "top10_hot_words": [[w, c] for w, c in top10],
        "source_stat": dict(source_counter),
        "trend_dates": all_dates,
        "trend_window": [all_dates[0], all_dates[-1]] if all_dates else [],
        "trend_sample_count": int(len(recent)),
        "trend_series": trend_series,
        "alarm_count": len(alarm_list),
        "alarm_details": alarm_list,
        "surge_alarm_count": len(surge_alarms),
        "surge_alarms": surge_alarms[:20],
    }

    with open("result.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    elapsed = time.time() - t0
    speed = total / elapsed if elapsed > 0 else 0

    print("=" * 55)
    print(f"热点 TOP10：{top10}")
    print(f"来源统计：{dict(source_counter)}")
    print(f"日期跨度：{all_dates[0] if all_dates else '-'} ~ {all_dates[-1] if all_dates else '-'}（{len(all_dates)} 天）")
    print(f"负面舆情告警：{len(alarm_list)} 条 / {total}")
    print(f"关键词突增告警：{len(surge_alarms)} 条")
    print(f"处理总耗时：{elapsed:.2f} 秒")
    print(f"处理速率：{speed:.1f} 条/秒")
    print("已输出：result.json")
    print("=" * 55)


if __name__ == "__main__":
    main()
