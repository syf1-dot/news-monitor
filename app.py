# -*- coding: utf-8 -*-
"""
成员 C：可视化与公有云部署（负责“开店”）
功能：
  1. Flask 读取 B 产出的 result.json；
  2. Pyecharts 生成四张图：热点关键词 TOP10、热点趋势折线、新闻来源饼图、舆情告警柱状图；
  3. 展示负面舆情告警明细与关键词突增告警；
  4. 本地预览 / 适配公有云部署（host=0.0.0.0，端口读环境变量）。
依赖：pip install flask pyecharts gunicorn
"""

import os
import json

from flask import Flask, render_template_string
from pyecharts.charts import Pie, Bar, Line
from pyecharts import options as opts

app = Flask(__name__)

# 读取分析结果
with open("result.json", "r", encoding="utf-8") as f:
    RES = json.load(f)


def chart_topwords() -> str:
    """热点关键词 TOP10 横向条形图"""
    words = RES["top10_hot_words"]
    names = [w for w, _ in words][::-1]
    counts = [c for _, c in words][::-1]
    bar = (
        Bar()
        .add_xaxis(names)
        .add_yaxis("出现次数", counts, color="#5470c6")
        .reversal_axis()
        .set_global_opts(title_opts=opts.TitleOpts(title="热点新闻关键词 TOP10"))
        .set_series_opts(label_opts=opts.LabelOpts(position="right"))
    )
    return bar.render_embed()


def chart_trend() -> str:
    """热点趋势折线图：各热点词每日提及量"""
    dates = RES.get("trend_dates", [])
    series = RES.get("trend_series", [])
    line = Line().add_xaxis(dates)
    for item in series:
        line.add_yaxis(
            item["word"],
            item["counts"],
            is_smooth=True,
            label_opts=opts.LabelOpts(is_show=False),
        )
    line.set_global_opts(
        title_opts=opts.TitleOpts(title="热点关键词趋势（每日提及量）"),
        tooltip_opts=opts.TooltipOpts(trigger="axis"),
        legend_opts=opts.LegendOpts(pos_top="6%"),
        yaxis_opts=opts.AxisOpts(name="提及次数"),
        xaxis_opts=opts.AxisOpts(name="日期"),
    )
    return line.render_embed()


def chart_pie() -> str:
    """新闻来源分布饼图"""
    source_data = list(RES["source_stat"].items())
    pie = (
        Pie()
        .add("", source_data, radius=["30%", "65%"])
        .set_global_opts(title_opts=opts.TitleOpts(title="新闻来源分布"))
        .set_series_opts(label_opts=opts.LabelOpts(formatter="{b}: {c}"))
    )
    return pie.render_embed()


def chart_bar() -> str:
    """舆情告警统计柱状图"""
    normal = RES["total_count"] - RES["alarm_count"]
    alarm = RES["alarm_count"]
    bar = (
        Bar()
        .add_xaxis(["正常新闻", "负面告警新闻"])
        .add_yaxis("新闻数量", [normal, alarm], color=["#5470c6", "#ee6666"])
        .set_global_opts(title_opts=opts.TitleOpts(title="舆情告警统计"))
    )
    return bar.render_embed()


@app.route("/")
def index():
    top_html = chart_topwords()
    trend_html = chart_trend()
    pie_html = chart_pie()
    bar_html = chart_bar()

    alarm_rows = "".join(
        f"<tr><td style='text-align:left'>{a['title']}</td><td>{a['source']}</td>"
        f"<td>{a.get('date', '')}</td><td>{a['sentiment_score']}</td></tr>"
        for a in RES["alarm_details"][:15]
    )
    surge_rows = "".join(
        f"<tr><td>{s['word']}</td><td>{s['date']}</td><td>{s['count']}</td>"
        f"<td>{s['avg_prev_days']}</td><td style='color:#ee6666'>{s['ratio']}×</td></tr>"
        for s in RES.get("surge_alarms", [])[:10]
    )
    window = RES.get("trend_window", ["-", "-"])

    html = f"""
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>社会热点新闻公有云实时监测系统</title>
        <style>
            body {{ font-family: "Microsoft YaHei", sans-serif; background: #f5f7fa; margin: 0; }}
            .header {{ background: #2c3e50; color: #fff; padding: 22px; text-align: center; }}
            .header p {{ margin: 6px 0 0; color: #b8c4d0; font-size: 14px; }}
            .summary {{ display: flex; justify-content: center; gap: 38px; margin: 18px 0; flex-wrap: wrap; }}
            .card {{ background: #fff; border-radius: 10px; padding: 10px; margin: 18px auto; width: 92%;
                     box-shadow: 0 2px 8px rgba(0,0,0,.08); }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: center; font-size: 13px; }}
            th {{ background: #f0f3f7; }}
            h3 {{ margin: 10px 0 12px; color: #2c3e50; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>社会热点新闻数据爬取与公有云实时监测系统</h1>
            <p>趋势窗口：{window[0]} ~ {window[1]}（样本 {RES.get('trend_sample_count', 0)} 条）</p>
        </div>
        <div class="summary">
            <div>总数据量：<b>{RES['total_count']}</b> 条</div>
            <div>负面舆情告警：<b style="color:#ee6666">{RES['alarm_count']}</b> 条</div>
            <div>关键词突增告警：<b style="color:#e6a23c">{RES.get('surge_alarm_count', 0)}</b> 条</div>
            <div>告警阈值：情感分 &lt; {RES['neg_threshold']}</div>
        </div>
        <div class="card">{trend_html}</div>
        <div class="card">{top_html}</div>
        <div class="card">{pie_html}</div>
        <div class="card">{bar_html}</div>
        <div class="card">
            <h3>关键词突增告警（当日提及量 &gt; 前 3 日均值 × 2）</h3>
            <table>
                <tr><th>关键词</th><th>日期</th><th>当日提及量</th><th>前3日均值</th><th>倍数</th></tr>
                {surge_rows or '<tr><td colspan="5">本期无关键词突增</td></tr>'}
            </table>
        </div>
        <div class="card">
            <h3>负面舆情告警明细（前 15 条）</h3>
            <table>
                <tr><th>新闻标题</th><th>来源</th><th>日期</th><th>情感得分</th></tr>
                {alarm_rows}
            </table>
        </div>
    </body>
    </html>
    """
    return render_template_string(html)


if __name__ == "__main__":
    # 适配公有云 PaaS：端口取环境变量，host 必须 0.0.0.0
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
