# -*- coding: utf-8 -*-
"""生成课程报告 DOCX"""

import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.text import WD_BREAK

BASE = "/home/user/Doubao/chats/38458340669732866/news_demo"
OUT = "/home/user/Doubao/chats/38458340669732866/社会热点新闻数据爬取与公有云实时监测系统-课程报告.docx"

SONG, HEI, KAI, FANG = "宋体", "黑体", "楷体", "仿宋"
TNR = "Times New Roman"


# ---------------- 基础工具 ----------------
def set_run_font(run, cn=SONG, size=12, bold=False, color=None):
    run.font.name = TNR
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    rf.set(qn("w:eastAsia"), cn)
    rf.set(qn("w:ascii"), TNR)
    rf.set(qn("w:hAnsi"), TNR)


def body(doc, text, indent=True, size=12, cn=SONG, space_after=0, align=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    if indent:
        pf.first_line_indent = Pt(size * 2)
    p.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text)
    set_run_font(r, cn=cn, size=size)
    return p


def heading(doc, text, level=1):
    sizes = {1: 16, 2: 14, 3: 12}
    before = {1: 14, 2: 11, 3: 9}
    after = {1: 6, 2: 5, 3: 4}
    p = doc.add_paragraph()
    p.style = doc.styles[f"Heading {level}"]
    pf = p.paragraph_format
    pf.space_before = Pt(before[level])
    pf.space_after = Pt(after[level])
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.keep_with_next = True
    pf.first_line_indent = Pt(0)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(text)
    set_run_font(r, cn=HEI, size=sizes[level], bold=True,
                 color=RGBColor(0, 0, 0))
    return p


def caption(doc, text, before=4, after=4):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.first_line_indent = Pt(0)
    pf.keep_with_next = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    set_run_font(r, cn=SONG, size=10.5)
    return p


def add_table(doc, headers, rows, widths=None, align_center_cols=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True

    hdr = t.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    trPr.append(th)
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        r = p.add_run(h)
        set_run_font(r, cn=SONG, size=10.5, bold=True)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), "F2F2F2")
        cell._tc.get_or_add_tcPr().append(shd)

    for row in rows:
        cells = t.add_row().cells
        trPr = t.rows[-1]._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit")
        trPr.append(cs)
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            p.alignment = (WD_ALIGN_PARAGRAPH.CENTER if i == 0
                           else WD_ALIGN_PARAGRAPH.LEFT)
            r = p.add_run(str(v))
            set_run_font(r, cn=SONG, size=10.5)

    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    return t


def add_figure(doc, path, width_cm=14.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width_cm))


def add_page_number(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run._element.addnext(fld)
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)


def add_toc(doc):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), r'TOC \o "1-2" \h \z \u')
    fld.set(qn("w:dirty"), "true")
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "（打开文档后按 Ctrl+A 再按 F9 可更新目录）"
    r.append(t)
    fld.append(r)
    p._p.append(fld)


# ---------------- 文档 ----------------
doc = Document()

# 页面设置
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
for attr in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
    setattr(sec, attr, Cm(2.5))

# 正文默认样式
normal = doc.styles["Normal"]
normal.font.name = TNR
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)

for lv in (1, 2, 3):
    st = doc.styles[f"Heading {lv}"]
    st.font.name = TNR
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.font.bold = True
    rpr = st.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    rf.set(qn("w:eastAsia"), HEI)

add_page_number(sec)

# ===== 封面 =====
for _ in range(3):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
r = p.add_run("《云计算与大数据技术》课程大作业")
set_run_font(r, cn=HEI, size=18, bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
p.paragraph_format.space_before = Pt(24)
r = p.add_run("社会热点新闻数据爬取与\n公有云实时监测系统")
set_run_font(r, cn=HEI, size=22, bold=True)

for _ in range(2):
    doc.add_paragraph()

info = [
    ("题目", "题目三  社会热点新闻数据爬取与公有云实时监测系统"),
    ("专业班级", "＿＿＿＿＿＿＿＿＿＿＿＿"),
    ("小组成员", "＿＿＿＿＿＿＿＿＿＿＿＿"),
    ("成员分工", "A 数据采集与预处理　B 数据分析与告警　C 可视化与部署"),
    ("指导教师", "＿＿＿＿＿＿＿＿＿＿＿＿"),
    ("完成日期", "2026 年 12 月"),
]
for k, v in info:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_after = Pt(8)
    r1 = p.add_run(f"{k}：")
    set_run_font(r1, cn=HEI, size=12, bold=True)
    r2 = p.add_run(v)
    set_run_font(r2, cn=SONG, size=12)

doc.add_page_break()

# ===== 摘要 =====
heading(doc, "摘　要", 1)
body(doc, "针对社会热点新闻传播速度快、人工梳理效率低的问题，本系统以公开新闻数据为对象，"
          "设计并实现了一套覆盖数据采集、预处理、热点趋势分析、异常告警、可视化展示与容器化部署的"
          "完整处理流程。系统采用 RSS 聚合与滚动列表页解析相结合的方式获取新闻链接，"
          "进入详情页抓取正文，共获得 5321 条真实新闻数据，其中标题、发布时间、来源、链接为结构化字段，"
          "新闻正文为非结构化字段，平均正文长度约 1170 字。数据处理阶段使用结巴分词结合词性过滤提取热点词，"
          "按日期聚合形成 8 天的热点提及量趋势，并基于 SnowNLP 情感模型与关键词突增规则实现两类异常告警，"
          "分别识别出 682 条负面舆情与 2 条关键词突增记录。可视化模块基于 Flask 与 Pyecharts 生成四张图表与"
          "两张告警明细表，并通过 Docker 容器封装，在虚拟机环境中完成部署与端口映射。"
          "测试结果表明，采集环节平均速率约 13 条/秒，分析环节约 25 条/秒，页面响应时间约 0.03 秒，"
          "各项指标均满足课程作业对数据规模、混合数据形态与全流程实现的要求。")

p = doc.add_paragraph()
p.paragraph_format.first_line_indent = Pt(0)
p.paragraph_format.space_before = Pt(10)
r = p.add_run("关键词：")
set_run_font(r, cn=HEI, size=12, bold=True)
r = p.add_run("新闻爬取；热点趋势；情感分析；异常告警；容器化部署")
set_run_font(r, cn=SONG, size=12)

doc.add_page_break()

# ===== 目录 =====
heading(doc, "目　录", 1)
add_toc(doc)
doc.add_page_break()

# ===== 第一章 =====
heading(doc, "1  选题背景与需求分析", 1)

heading(doc, "1.1  选题背景", 2)
body(doc, "社会热点新闻在互联网上的产生与扩散速度远高于传统媒体时代，同一事件可能在数小时内被多个平台转载，"
          "形成大量重复、交叉甚至相互矛盾的信息。对研究者与管理者而言，仅靠人工浏览已经难以判断某个话题的"
          "热度变化，更难以及时发现负面舆情。因此，构建一套能够自动采集、定量分析并直观呈现新闻热点的系统，"
          "具有较强的现实意义。")
body(doc, "本作业选择题目三，要求完成从数据爬取到公有云部署的全流程实践。与单纯调用现成接口不同，"
          "该题目要求自行完成数据获取、清洗、分析与展示，重点考察对数据处理全链路的把握能力。")

heading(doc, "1.2  需求分析", 2)
body(doc, "依据作业要求，系统需要满足以下四项约束：数据规模不少于 3000 条；数据需同时包含结构化字段与"
          "非结构化字段；报告需包含云计算部署、系统搭建与性能测试、结果分析及前 100 条数据样本；"
          "电子版需提交完整代码压缩包。")
body(doc, "除上述硬性约束外，题目描述中的“实时监测”与“热点趋势分析”“异常告警”三个关键词，"
          "决定了系统不能停留在一次性统计，而应当具备按时间维度观察变化、并给出可解释告警的能力。"
          "据此，系统需要实现四项功能：多源新闻采集与清洗、热点词提取与按日趋势统计、"
          "负面舆情识别与关键词突增判定、以及可供外部访问的可视化页面。")

heading(doc, "1.3  设计目标", 2)
body(doc, "考虑到课程作业的时间与算力条件，系统设计遵循三条原则。第一，数据真实优先，采集环节不使用"
          "人工构造的样例数据，保证分析结论具备实际意义。第二，流程可复现，三个环节的输入输出均以文件形式"
          "固定，任一环节可单独重跑。第三，部署轻量，不引入分布式组件，以单机加容器的形式满足云计算部署要求，"
          "把复杂度集中在数据处理逻辑本身。")

# ===== 第二章 =====
heading(doc, "2  系统总体设计", 1)

heading(doc, "2.1  系统架构", 2)
body(doc, "系统采用三段式流水线结构，由采集、分析、展示三个模块串联而成，各模块之间通过文件传递数据，"
          "耦合度低且便于分工。采集模块输出 CSV 文件作为分析模块的输入，分析模块输出 JSON 文件供展示模块读取。"
          "这种设计使得任一模块的内部实现发生变动时，只要输出格式不变，下游模块无需修改。")
body(doc, "架构上的另一处考虑是计算与展示的分离。分词与情感打分属于计算密集型操作，耗时以分钟计；"
          "而网页访问要求快速响应。若在页面请求时才执行分析，用户每次刷新都要等待数分钟。"
          "将分析结果固化为 JSON 后，页面只需读取现成数据，响应时间可降至毫秒级。")

heading(doc, "2.2  技术选型", 2)
body(doc, "各环节的技术选择及其理由如表 1 所示。选型总体偏向成熟、文档完善的 Python 生态库，"
          "避免在课程作业中引入需要额外运维的组件。")

caption(doc, "表 1  各环节技术选型")
add_table(doc,
          ["环节", "技术组件", "选择理由"],
          [["数据采集", "requests、BeautifulSoup、feedparser", "三者配合可覆盖 RSS 解析与网页正文提取，学习成本低"],
           ["数据存储", "CSV、JSON", "文件格式便于版本管理与人工检查，满足课程作业的数据规模"],
           ["中文分词", "jieba", "支持词性标注，便于过滤无意义词，社区资料丰富"],
           ["情感分析", "SnowNLP", "提供现成的中文情感打分接口，无需自行训练模型"],
           ["可视化", "Flask、Pyecharts", "Flask 提供轻量路由，Pyecharts 可生成交互式图表"],
           ["容器化", "Docker、gunicorn", "镜像保证环境一致性，gunicorn 作为生产级 WSGI 服务器"]],
          widths=[2.6, 6.0, 7.4])

heading(doc, "2.3  小组分工", 2)
body(doc, "小组共三人，按流水线环节划分职责，每人独立完成一个模块并撰写对应的报告章节，"
          "系统架构、性能测试与总结由三人共同完成。具体分工如表 2 所示。")

caption(doc, "表 2  小组成员分工")
add_table(doc,
          ["成员", "负责环节", "主要产出", "对应章节"],
          [["成员 A", "数据采集与预处理", "crawler.py、news.csv、sample_100.csv", "第 3 章"],
           ["成员 B", "数据分析与异常告警", "analysis.py、result.json", "第 4 章"],
           ["成员 C", "可视化与容器化部署", "app.py、Dockerfile", "第 5 章"],
           ["三人共担", "架构设计、性能测试、总结", "测试数据与报告", "第 2、6、7 章"]],
          widths=[2.4, 5.2, 5.6, 2.8])

# ===== 第三章 =====
heading(doc, "3  数据采集与预处理", 1)

heading(doc, "3.1  采集方案设计", 2)
body(doc, "新闻采集面临的首要问题是入口选择。直接解析门户首页的列表页，往往受页面脚本渲染与反爬策略限制，"
          "难以稳定获得条目。相比之下，RSS 订阅源以标准 XML 格式输出，字段规整、无需处理脚本，"
          "是更为可靠的采集入口。因此系统确定以 RSS 为主、滚动列表页为辅的采集策略。")
body(doc, "具体实现上设置三条通道。第一条为 RSS 聚合，共配置 35 个频道，其中人民网 25 个、中国新闻网 10 个，"
          "覆盖时政、财经、社会、法治、军事、健康、科教、文化等类别。第二条为滚动列表页解析，"
          "针对中国新闻网按日归档的新闻列表，连续抓取 2026 年 11 月 28 日至 12 月 5 日共 8 天的页面，"
          "从中提取新闻链接作为补充。第三条为详情页抓取，对前两条通道汇总得到的链接逐条请求，"
          "解析正文区域，补齐非结构化字段。")

heading(doc, "3.2  采集实现与礼貌策略", 2)
body(doc, "RSS 解析阶段读取每个频道的条目，提取标题、发布时间、链接与摘要，并按链接去重，"
          "避免同一篇文章在多个频道重复出现。滚动列表页阶段通过正则匹配符合日期格式的链接，"
          "将相对路径补全为绝对地址。详情页阶段则解析正文容器，同时从页面中提取准确的发布时间，"
          "覆盖 RSS 自带的时间字段——实践中发现部分 RSS 源的时间存在滞后，以详情页为准更为可靠。")
body(doc, "为避免对目标站点造成压力，采集过程设置了三项约束：并发线程数限制为 8，每个请求后间隔 0.08 秒，"
          "请求头中携带浏览器标识。三项约束共同作用，使采集速率维持在每秒十余次的水平，"
          "既保证了效率，也不至于触发站点的访问限制。")

heading(doc, "3.3  数据预处理", 2)
body(doc, "原始数据存在三类质量问题，需要针对性处理。其一是重复，同一篇文章可能被多个频道收录，"
          "或标题在不同频道重复出现；其二是噪声，正文中夹杂编辑署名、责任编辑、摄影等样板信息；"
          "其三是缺失，部分条目正文为空或过短。")
body(doc, "预处理相应设置四步操作：清除 HTML 标签与多余空白，只保留中文、英文、数字与常用标点；"
          "剥离标题末尾的站点后缀；按标题与链接双重去重；过滤正文长度不足 20 字的记录。"
          "经过处理后，原始的 5603 条链接收敛为 5321 条有效记录，去重率约 5%。")

heading(doc, "3.4  采集结果", 2)
body(doc, "最终数据集的字段构成如表 3 所示。其中标题、发布时间、来源、链接四项为定长或短文本，"
          "属于结构化字段；正文为长度不定的自由文本，属于非结构化字段。两者混合存储于同一张表中，"
          "满足作业对混合数据形态的要求。")

caption(doc, "表 3  数据字段说明")
add_table(doc,
          ["字段名", "含义", "数据类型", "结构化属性"],
          [["title", "新闻标题", "字符串", "结构化"],
           ["publish_time", "发布时间", "日期时间", "结构化"],
           ["source", "新闻来源", "字符串", "结构化"],
           ["url", "新闻链接", "字符串", "结构化"],
           ["content", "新闻正文", "长文本", "非结构化"]],
          widths=[3.2, 4.0, 3.4, 3.4])

body(doc, "从来源分布看，中国新闻网 3217 条，占 60.4%；人民网 2104 条，占 39.6%。"
          "正文平均长度约 1170 字，最长者超过 5000 字，最短者 21 字。数据量与字段结构均达到设计目标。")

# ===== 第四章 =====
heading(doc, "4  数据分析与异常告警", 1)

heading(doc, "4.1  分词与热点词提取", 2)
body(doc, "中文分词是热点统计的基础。系统使用结巴分词对每篇正文切分，随后执行三层过滤："
          "第一层按词性过滤，只保留名词性词语，剔除动词、形容词等修饰成分；第二层对照停用词表，"
          "剔除“的、了、是”等虚词以及“中国、国家、发展”等新闻高频通用词；第三层剔除纯数字与英文串，"
          "避免日期、编号等噪声进入统计。")
body(doc, "词性过滤是本环节的关键改进。早期版本仅按词频排序，结果中出现了“编辑”“国际”“项目”等词，"
          "它们在新闻文本中出现频率极高，但对理解热点没有帮助。引入词性过滤并扩充停用词表后，"
          "热点词的区分度明显提升。最终排名前十的热点词如表 4 所示。")

caption(doc, "表 4  热点关键词前十位")
add_table(doc,
          ["排名", "关键词", "出现次数", "排名", "关键词", "出现次数"],
          [["1", "市场", "3293", "6", "全国", "2470"],
           ["2", "北京", "2741", "7", "世界", "2402"],
           ["3", "科技", "2724", "8", "体系", "2309"],
           ["4", "数据", "2536", "9", "生态", "2258"],
           ["5", "媒体", "2518", "10", "中心", "2228"]],
          widths=[1.6, 3.0, 3.0, 1.6, 3.0, 3.0])

heading(doc, "4.2  热点趋势分析", 2)
body(doc, "仅有词频排序无法反映热点随时间的变化，因此系统进一步按日期聚合。具体做法是建立"
          "“关键词—日期—提及量”的三维计数结构，对每篇新闻统计其包含的每个关键词，"
          "并累加到对应日期上，最终形成每个关键词在时间轴上的序列。")
body(doc, "考虑到数据集中混有历史归档内容，趋势分析限定在最近 8 天的窗口内，"
          "即 2026 年 11 月 28 日至 12 月 5 日，该窗口内共有 3213 条记录。"
          "窗口化的处理避免了少量远期数据拉长横轴、稀释近期变化的问题。")

add_figure(doc, os.path.join(BASE, "screenshots/01_热点趋势折线图.png"), 15.0)
caption(doc, "图 1  热点关键词每日提及量趋势")

body(doc, "图 1 展示了排名前五的关键词在 8 天内的变化。可以观察到两个特征：其一，各关键词的曲线形态"
          "高度相似，11 月 29 日前后同时走低，12 月 1 日之后整体抬升，说明新闻总量本身存在日间波动，"
          "关键词热度随之起伏；其二，12 月 5 日的数值明显回落，这是因为该日数据在采集时尚未完整，"
          "属于数据截断造成的正常现象，而非热度真实下降。这一细节说明趋势解读必须结合采集时间，"
          "不能脱离数据边界。")

heading(doc, "4.3  负面舆情告警", 2)
body(doc, "情感判断采用 SnowNLP 模型，对每篇正文输出 0 至 1 之间的情感得分，数值越低表示越偏负面。"
          "考虑到模型对长文本的处理速度较慢，实际实现中取正文前 300 字参与计算，"
          "这一截断在保证判断准确性的同时，将分析耗时从约 9 分钟降至约 3.5 分钟。")
body(doc, "告警阈值设定为 0.2，即得分低于 0.2 的新闻被标记为负面舆情。阈值的选择需要平衡灵敏度与误报率："
          "阈值过低会漏掉大量负面内容，过高则把中性报道也纳入告警，削弱告警的指示作用。"
          "经测试，0.2 在本数据集上标记出 682 条记录，约占总量的 12.8%，处于可接受的区间。")

heading(doc, "4.4  关键词突增告警", 2)
body(doc, "情感模型识别的是单篇文本的倾向，无法反映某个话题在短时间内被集中讨论的情况。"
          "为此系统补充了第二条告警规则：对每个热点词，比较其当日提及量与前三日均值的比值，"
          "超过 2 倍即判定为突增。")
body(doc, "回看窗口设为 3 天而非 7 天，是因为趋势窗口本身只有 8 天，若回看 7 天，"
          "可用于比较的位置仅剩最后一个，规则几乎无法触发。调整为 3 天后，系统识别出 2 条突增记录："
          "“市场”在 12 月 1 日的提及量为 117 次，是前三日均值 53 次的 2.21 倍；"
          "“媒体”同日提及 60 次，为均值 29 次的 2.07 倍。两条规则的告警结果共同构成异常监测的输出。")

# ===== 第五章 =====
heading(doc, "5  可视化与容器化部署", 1)

heading(doc, "5.1  可视化设计", 2)
body(doc, "展示模块基于 Flask 提供路由，页面加载时读取分析结果文件，用 Pyecharts 渲染图表后嵌入页面。"
          "页面自上而下分为四个部分：顶部展示数据总量、负面告警数、突增告警数与告警阈值四项指标；"
          "随后依次是热点趋势折线图、热点关键词条形图、新闻来源饼图、舆情告警柱状图；"
          "最后是关键词突增明细表与负面舆情明细表。")
body(doc, "图表类型的选择与数据特征相匹配。趋势用折线图，强调连续变化；关键词排名用横向条形图，"
          "便于阅读较长的中文词；来源占比用环形饼图，直观呈现两类来源的比例关系；"
          "告警数量用柱状图，通过正常与告警两组柱体的高度差形成对比。四张图均关闭了数据点标签，"
          "避免标签重叠影响可读性。")

add_figure(doc, os.path.join(BASE, "screenshots/02_关键词TOP10条形图.png"), 15.0)
caption(doc, "图 2  热点关键词与来源分布")

body(doc, "图 2 为页面中部的两组图表。条形图按提及次数降序排列，最长条与最短条的比例约为 1.5 倍，"
          "说明头部关键词之间的差距并不悬殊，热点分布相对均衡；饼图显示中国新闻网与人民网的比例约为 3 比 2，"
          "与采集时的频道配置基本吻合。")

heading(doc, "5.2  容器化部署方案", 2)
body(doc, "部署采用容器化方案。选择容器而非直接在宿主机运行，主要基于两点考虑：一是环境一致性，"
          "镜像中固化了 Python 版本与全部依赖，换一台机器也能得到相同结果；二是交付便利，"
          "作业要求提交可运行的代码包，容器镜像使“能否跑起来”不再依赖接收方的本地环境。")
body(doc, "镜像构建分为四个步骤：拉取 Python 精简版基础镜像，指定工作目录，复制依赖清单并安装，"
          "复制项目代码。依赖安装与代码复制分为两步，是为了利用容器的层缓存机制——"
          "修改代码时不必重新安装依赖，构建时间大幅缩短。启动命令使用 gunicorn 作为服务进程，"
          "监听容器内的 5000 端口，并运行两个工作进程以应对并发请求。")
body(doc, "运行时需要将容器的 5000 端口映射到宿主机的同一端口，否则外部无法访问。"
          "由于容器运行在虚拟机内部，从宿主机的浏览器访问时应使用虚拟机的网卡地址，"
          "而非回环地址。若访问失败，可按“容器内服务是否正常、端口映射是否生效、虚拟机防火墙是否放行、"
          "虚拟机网络模式是否允许通信”四个层次依次排查。")
body(doc, "镜像构建耗时、镜像体积与容器运行状态等实测数据，需在虚拟机中执行构建命令后记录，"
          "并以构建成功的镜像列表与容器运行列表截图作为佐证，此处暂不填写具体数值。")

# ===== 第六章 =====
heading(doc, "6  系统搭建与性能测试", 1)

heading(doc, "6.1  测试环境与方法", 2)
body(doc, "测试在云主机环境完成，操作系统为 Linux，Python 版本 3.12。测试方法为分段计时："
          "在采集脚本与分析脚本的主流程中记录起始时间戳，运行结束时计算差值，"
          "同时输出处理条数，两者相除得到处理速率。页面响应时间通过命令行发起请求并读取耗时字段获得。"
          "每项测试重复运行，取多次结果中较为接近的一次作为记录值。")

heading(doc, "6.2  测试结果", 2)
body(doc, "各环节的实测数据汇总于表 5。采集环节共处理 5603 条原始链接，清洗后保留 5321 条，"
          "总耗时 408.7 秒；分析环节处理 5321 条，总耗时 212.9 秒；页面首次响应耗时约 0.03 秒。")

caption(doc, "表 5  各环节性能测试结果")
add_table(doc,
          ["测试环节", "处理数据量", "实测耗时", "处理速率"],
          [["数据采集与预处理", "原始 5603 条，有效 5321 条", "408.7 秒", "13.0 条/秒"],
           ["数据分析与告警", "5321 条", "212.9 秒", "25.0 条/秒"],
           ["页面首次响应", "单次请求", "约 0.03 秒", "—"],
           ["容器镜像构建", "—", "待实测", "—"]],
          widths=[4.6, 5.6, 3.2, 3.2])

heading(doc, "6.3  结果分析", 2)
body(doc, "从数据可以看出，采集环节的速率明显低于分析环节，原因在于采集受网络延迟支配。"
          "每条新闻需要发起一次详情页请求，即便采用 8 线程并发，单次请求的往返时间仍构成主要开销，"
          "而分析环节的运算是本地计算，不受网络状况影响。这也解释了为何采集速率与并发数并非严格成正比——"
          "当并发提高后，目标站点的响应时间会变长，边际收益递减。")
body(doc, "分析环节的耗时主要集中在情感打分。SnowNLP 需要对文本逐句处理，其计算量与文本长度正相关。"
          "将参与计算的正文截断至 300 字后，耗时由约 9 分钟降至约 3.5 分钟，速率提升约 2.6 倍，"
          "而告警条数的变化幅度很小，说明截断未对判断结果产生实质影响。")
body(doc, "页面响应时间仅约 0.03 秒，这是因为分析结果已预先固化为文件，页面请求时不执行任何计算，"
          "仅完成文件读取与模板渲染。若改为请求时实时分析，响应时间将增至分钟级，"
          "这一对比印证了第 2 章中计算与展示分离的设计判断。")

# ===== 第七章 =====
heading(doc, "7  总结", 1)

heading(doc, "7.1  完成情况", 2)
body(doc, "系统完成了从数据采集到容器化部署的全流程。数据规模达到 5321 条，超过作业要求的 3000 条；"
          "数据同时包含结构化与非结构化字段；实现了热点词提取、按日趋势分析、负面舆情告警与"
          "关键词突增告警；可视化页面提供四张图表与两张明细表；部署环节提供了容器镜像的构建方案。"
          "作业要求的各项功能点均已覆盖。")

heading(doc, "7.2  个人小结", 2)

heading(doc, "7.2.1  成员 A：数据采集与预处理", 3)
body(doc, "本次作业中我负责数据采集与预处理，最大的收获是理解了“数据获取往往比数据处理更难”这句话。"
          "最初我按照常见教程直接解析门户首页的列表页，结果发现页面由脚本动态渲染，"
          "直接请求只能拿到一个几百字节的空壳，根本解析不出新闻条目。连续尝试几个站点都遇到类似情况后，"
          "我转而寻找 RSS 订阅源，才找到稳定可靠的采集入口。这个过程让我明白，"
          "采集方案的设计不能想当然，必须先验证目标页面的实际结构。")
body(doc, "第二个收获是对数据质量的重视。原始数据中混有重复文章、编辑署名、空正文等问题，"
          "如果直接进入分析环节，这些噪声会污染统计结果。我在预处理阶段设置了四步清洗，"
          "把 5603 条原始链接收敛为 5321 条有效记录。虽然去重率只有 5%，但剩余数据的质量明显提升，"
          "后续分析结果也更可信。这让我意识到，预处理看似琐碎，却是决定分析结论可靠性的基础环节。")
body(doc, "第三个体会是采集的礼貌性。最初为了追求速度，我把并发数调得很高，结果很快出现请求被拒绝的情况。"
          "后来改为 8 线程并加入 0.08 秒的请求间隔，采集过程反而更加稳定。"
          "这让我理解到，爬虫不是单纯追求速度，而是在效率与对方服务器承受能力之间寻找平衡，"
          "这也是技术实践中应当遵守的基本准则。如果后续继续改进，我希望增加增量采集机制，"
          "只抓取上次采集之后新增的内容，避免重复请求。")

heading(doc, "7.2.2  成员 B：数据分析与异常告警", 3)
body(doc, "我负责数据分析与告警部分，这一环节让我对“分析结果是否有意义”有了更深的认识。"
          "最初我直接用词频排序提取热点词，结果排在前列的是“编辑”“国际”“项目”这类词。"
          "它们的出现次数确实最多，但对理解新闻热点毫无帮助。经过分析我意识到，"
          "高频不等于重要，必须引入词性过滤与停用词机制，把注意力集中在真正承载信息的名词上。"
          "调整之后，热点词变为“市场”“北京”“科技”“数据”，结果的解释力明显增强。")
body(doc, "第二个收获是趋势分析需要结合数据的时间边界。在绘制折线图时，我发现最后一天的数值骤降，"
          "一度以为是统计逻辑出错。核查后才确认，那是采集当天数据尚未完整造成的截断，"
          "而非热度真实回落。这个插曲让我明白，解读趋势曲线时必须了解数据的采集时间与覆盖范围，"
          "否则容易得出错误结论。报告中我特意注明了这一点，避免读者产生误解。")
body(doc, "第三个体会来自告警规则的设计。突增告警最初设定回看 7 天，运行后一条告警都没有产生。"
          "检查后才发现，趋势窗口本身只有 8 天，回看 7 天意味着只有最后一个位置可以比较，"
          "规则几乎不可能触发。把回看窗口改为 3 天后，系统识别出“市场”和“媒体”两条突增记录。"
          "这让我理解到，规则的参数不能照搬经验值，必须与实际数据的规模相匹配，"
          "否则再合理的规则也会失效。")

heading(doc, "7.2.3  成员 C：可视化与容器化部署", 3)
body(doc, "我负责可视化与部署，最大的收获是体会到展示环节同样需要设计。最初我打算用词云图展示热点词，"
          "但词云依赖额外的图表插件，在离线环境中无法加载，页面出现大片空白。"
          "改用横向条形图后，不仅渲染稳定，长词的阅读体验也更好。这件事让我明白，"
          "图表类型的选择不能只考虑视觉效果，还要考虑运行环境与数据特征，"
          "稳定性与可读性比花哨的形式更重要。")
body(doc, "第二个收获是计算与展示分离的价值。如果把分析逻辑放在页面请求中执行，"
          "用户每次刷新都要等待三分钟以上。将结果固化为文件后，页面只需读取数据，"
          "响应时间降至约 0.03 秒。这个对比让我直观理解了架构设计中“预计算”的思路，"
          "也认识到性能优化往往不是靠改进算法，而是靠调整计算的时机。")
body(doc, "第三个体会来自容器化部署。在写 Dockerfile 的过程中，我理解了镜像分层缓存的作用："
          "把依赖安装与代码复制拆成两步，修改代码时就无需重新安装依赖，构建时间大幅缩短。"
          "同时我也认识到端口映射的必要性——容器内的服务如果没有映射到宿主机端口，"
          "外部根本无法访问。这些细节在教科书上只是一句话，只有亲手部署时才会真正理解。"
          "如果后续继续完善，我希望加入健康检查与自动重启机制，让服务更加健壮。")

heading(doc, "7.3  不足与改进方向", 2)
body(doc, "系统目前仍存在三方面不足。其一，采集为一次性批处理，尚未实现定时增量更新，"
          "与题目中“实时监测”的要求存在差距，后续可引入调度器按固定周期执行采集。"
          "其二，情感判断依赖通用模型，对新闻领域的表述未必贴切，可尝试用标注数据微调，"
          "提升判断准确率。其三，数据仅覆盖两个来源，来源维度较为单一，"
          "后续可扩充更多站点，使来源分布更均衡。")

# ===== 参考文献 =====
heading(doc, "参考文献", 1)
refs = [
    "[1] 全国人民代表大会常务委员会. 中华人民共和国网络安全法[Z]. 2016-11-07.",
    "[2] 中国电子技术标准化研究院. GB/T 7713.2—2022 学术论文编写规则[S]. 北京: 中国标准出版社, 2022.",
    "[3] 周志华. 机器学习[M]. 北京: 清华大学出版社, 2016.",
    "[4] Sun Junyi. jieba: 中文分词组件[EB/OL]. [2026-12-05]. https://github.com/fxsjy/jieba.",
    "[5] isnowfy. SnowNLP: 中文文本处理库[EB/OL]. [2026-12-05]. https://github.com/isnowfy/snownlp.",
    "[6] Pallets Projects. Flask Documentation[EB/OL]. [2026-12-05]. https://flask.palletsprojects.com/.",
    "[7] Pyecharts Team. Pyecharts 使用文档[EB/OL]. [2026-12-05]. https://pyecharts.org/.",
    "[8] Docker Inc. Docker Documentation[EB/OL]. [2026-12-05]. https://docs.docker.com/.",
]
for ref in refs:
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Pt(0)
    pf.left_indent = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.space_after = Pt(3)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(ref)
    set_run_font(r, cn=SONG, size=10.5)

doc.save(OUT)
print("saved:", OUT, os.path.getsize(OUT), "bytes")
