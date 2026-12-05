# -*- coding: utf-8 -*-
"""生成三份成员操作手册 DOCX"""

import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUTDIR = "/home/user/Doubao/chats/38458340669732866"
SONG, HEI, KAI = "宋体", "黑体", "楷体"
TNR = "Times New Roman"


def set_font(run, cn=SONG, size=12, bold=False):
    run.font.name = TNR
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor(0, 0, 0)
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    rf.set(qn("w:eastAsia"), cn)
    rf.set(qn("w:ascii"), TNR)
    rf.set(qn("w:hAnsi"), TNR)


def body(doc, text, size=12, indent=True, space_after=6):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    if indent:
        pf.first_line_indent = Pt(size * 2)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text)
    set_font(r, cn=SONG, size=size)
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
    r = p.add_run(text)
    set_font(r, cn=HEI, size=sizes[level], bold=True)
    return p


def cmd(doc, text):
    """命令行：等宽样式呈现"""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.8)
    pf.first_line_indent = Pt(0)
    pf.space_before = Pt(3)
    pf.space_after = Pt(3)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    r = p.add_run(text)
    set_font(r, cn=SONG, size=10.5)
    r.font.name = "Consolas"
    rpr = r._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    rf.set(qn("w:ascii"), "Consolas")
    rf.set(qn("w:hAnsi"), "Consolas")
    return p


def note(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.8)
    pf.first_line_indent = Pt(0)
    pf.space_before = Pt(0)
    pf.space_after = Pt(8)
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    r = p.add_run(text)
    set_font(r, cn=KAI, size=11)
    return p


def caption(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.space_before = Pt(6)
    pf.space_after = Pt(4)
    pf.first_line_indent = Pt(0)
    pf.keep_with_next = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    set_font(r, cn=SONG, size=10.5)


def table(doc, headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        r = p.add_run(h)
        set_font(r, cn=SONG, size=10.5, bold=True)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), "F2F2F2")
        cell._tc.get_or_add_tcPr().append(shd)
    for row in rows:
        cells = t.add_row().cells
        t.rows[-1]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(str(v))
            set_font(r, cn=SONG, size=10.5)
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    return t


def new_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for a in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(sec, a, Cm(2.5))
    st = doc.styles["Normal"]
    st.font.name = TNR
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)
    for lv in (1, 2, 3):
        s = doc.styles[f"Heading {lv}"]
        s.font.name = TNR
        s.font.color.rgb = RGBColor(0, 0, 0)
        s.font.bold = True
        rpr = s.element.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts")
            rpr.append(rf)
        rf.set(qn("w:eastAsia"), HEI)
    # 页脚页码
    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    p._p.append(fld)
    return doc


def title_block(doc, title, meta):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(title)
    set_font(r, cn=HEI, size=20, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_after = Pt(14)
    r = p.add_run(meta)
    set_font(r, cn=KAI, size=11)
    # 分隔线
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "6")
    bottom.set(qn("w:color"), "999999")
    pbdr.append(bottom)
    pPr.append(pbdr)


# ==================== 文档 A ====================
def build_a():
    doc = new_doc()
    title_block(doc, "成员 A 任务操作手册",
                "数据采集与预处理　|　运行环境：Windows　|　预计耗时：半天　|　对应报告第三章")

    heading(doc, "一、你的任务边界", 1)
    body(doc, '你负责整条流水线的第一环，把新闻从互联网上取下来，整理成一份干净的表格，交给成员 B 分析。'
              '你的产出只有两个文件：news.csv 是全量数据，sample_100.csv 是前 100 条样本，'
              '后者直接作为报告里的“数据样本”插图。')
    body(doc, '需要明确的是，你不负责分析也不负责画图。B 拿到你的 CSV 后能独立完成分词和情感打分，'
              '说明你的交付是合格的；如果 B 还要回头找你补字段，说明交付不完整。')

    caption(doc, "表 1  成员 A 的交付物与验收标准")
    table(doc,
          ["交付物", "内容要求", "验收方式"],
          [["news.csv", "不少于 3000 条，含标题、时间、来源、链接、正文五列", "用命令读出条数与列名"],
           ["sample_100.csv", "前 100 条，列名与全量一致", "打开确认有 101 行（含表头）"],
           ["运行日志", "含条数、耗时、速率三项", "截图保存，写进报告"]],
          widths=[3.4, 7.6, 4.6])

    heading(doc, "二、环境准备", 1)
    body(doc, '开始前先确认 Python 是否可用。打开命令提示符（按 Win 加 R，输入 cmd 回车），执行下面这条命令，'
              '看到版本号即说明环境就绪；若提示“不是内部或外部命令”，需要先安装 Python 并勾选加入环境变量。')
    cmd(doc, "python --version")
    body(doc, '接着为项目建一个独立文件夹。文件夹名称建议用英文，避免后续某些工具对中文路径支持不佳。'
              '建好后进入该目录，并用不带参数的 cd 命令确认当前位置。')
    cmd(doc, "mkdir news_demo")
    cmd(doc, "cd news_demo")
    cmd(doc, "cd")
    note(doc, "说明：最后一条 cd 不带任何参数，作用是打印当前所在目录。确认输出的路径正是你刚建的那个，"
              "再往下做，避免文件散落在别处。")

    heading(doc, "三、安装依赖", 1)
    body(doc, '把项目压缩包里的 requirements.txt 放到当前目录，然后一次性安装全部依赖。'
              '相比逐条执行 pip install，用清单安装不会漏装，也方便以后重装。')
    cmd(doc, "pip install -r requirements.txt")
    note(doc, "说明：这条命令会读取清单里的 8 个库并自动下载安装。若下载缓慢，可在末尾加上"
              " --index-url https://pypi.tuna.tsinghua.edu.cn/simple 换成国内源。")
    body(doc, '安装完成后做一次验证，确认四个关键库都能导入。')
    cmd(doc, "python -c \"import requests, bs4, feedparser, pandas; print('依赖完整')\"")
    note(doc, "说明：输出“依赖完整”表示环境正常。若报 ModuleNotFoundError，错误信息里会写明缺哪个库，"
              "单独安装那一个即可，不必全部重装。")

    heading(doc, "四、认识采集配置", 1)
    body(doc, '运行之前，先花两分钟看懂脚本的配置区，这决定了你能采到多少数据。用下面这条命令定位配置项所在行，'
              '再打开文件跳到对应位置查看。')
    cmd(doc, "findstr /n \"RSS_FEEDS SCROLL_DAYS DETAIL_WORKERS\" crawler.py")
    note(doc, "说明：findstr 相当于在文件里搜索关键词，/n 表示显示行号。看到行号后用记事本或 VSCode 打开"
              " crawler.py 跳到那几行，就能看到频道列表和日期列表。")
    body(doc, '三个配置项的含义如下：RSS_FEEDS 是 RSS 频道清单，当前已配置 35 个频道；'
              'SCROLL_DAYS 是滚动页的日期列表，当前为连续 8 天；DETAIL_WORKERS 是详情页的并发线程数，'
              '保持 8 即可，调大容易触发目标站点的访问限制。')

    heading(doc, "五、执行采集", 1)
    body(doc, '确认配置无误后开始采集。整个过程会依次打印每个频道的抓取条数、滚动页的新增条数、'
              '详情页的抓取进度，最后输出汇总信息。')
    cmd(doc, "python crawler.py")
    note(doc, "说明：正常情况下会看到“已完成 500/5603”这样的进度行，每 500 条打印一次。"
              "整个过程约需 7 分钟，期间不要关闭窗口。若长时间停在某一步，多为网络波动，"
              "可按 Ctrl 加 C 中断后重新运行，脚本会从头开始。")

    heading(doc, "六、验证结果", 1)
    body(doc, '采集结束后，先确认两个文件确实生成了，再看大小是否合理。')
    cmd(doc, "dir news.csv sample_100.csv")
    note(doc, "说明：dir 会列出文件名、大小和修改时间。news.csv 应有十几 MB，"
              "若只有几 KB，说明正文没抓到，需要检查网络或选择器。")
    body(doc, '然后用一条命令读出条数与列名，这是最有说服力的验收方式。')
    cmd(doc, "python -c \"import pandas as pd; d=pd.read_csv('news.csv'); print(len(d), list(d.columns))\"")
    note(doc, "说明：输出应为 5321 和五个字段名。条数超过 3000 即达标；若明显偏少，"
              "回到第四节增加 SCROLL_DAYS 的日期后重跑。")

    heading(doc, "七、抽查数据真实性", 1)
    body(doc, '这一步看似多余，却是答辩时最容易被追问的地方。请打开 sample_100.csv，'
              '随意挑一条记录，复制它的 url 列内容，粘贴到浏览器地址栏打开。'
              '如果能看到对应的新闻页面，说明数据是真实采集的，不是构造出来的。')
    body(doc, '建议挑三条不同来源的记录各试一次，并把打开后的页面截图保存。'
              '答辩时若被问及数据来源，直接展示这张截图，比任何解释都有效。')

    heading(doc, "八、记录性能数据", 1)
    body(doc, '脚本运行结束时会打印总耗时与平均速率，这两个数字要抄下来写进报告的第六章。'
              '本次实测结果为：原始链接 5603 条，清洗后有效 5321 条，耗时 408.7 秒，速率 13.0 条每秒。')
    body(doc, '需要提醒的是，这两个数字与你电脑的网络状况密切相关，不同环境下会有差异。'
              '报告里应填写你自己那次运行的实测值，不要直接照抄本文的数字，'
              '否则被问及“你的电脑什么配置、为什么是这个速度”时会答不上来。')

    heading(doc, "九、常见问题排查", 1)
    caption(doc, "表 2  采集环节常见问题")
    table(doc,
          ["现象", "可能原因", "处理办法"],
          [["条数不足 3000", "日期范围不够或频道失效", "在 SCROLL_DAYS 中增加日期，或补充 RSS_FEEDS 频道"],
           ["正文大量为空", "详情页结构变化，选择器未命中", "检查正文容器类名是否变化，调整选择器"],
           ["运行中途中断", "网络波动或请求被拒", "降低 DETAIL_WORKERS 到 4，加大请求间隔后重跑"],
           ["部分条目无时间", "RSS 源时间字段缺失", "脚本已用详情页时间与链接日期兜底，无需处理"],
           ["提示缺少 feedparser", "依赖未装全", "执行 pip install feedparser"]],
          widths=[3.6, 5.4, 6.6])

    heading(doc, "十、答辩时怎么介绍", 1)
    body(doc, '介绍控制在 90 秒左右，按“做了什么、怎么做的、结果如何、遇到什么问题”四段推进。'
              '下面这段话可以直接作为讲稿，按自己的语气调整。')
    note(doc, "“我负责数据采集与预处理。系统需要至少 3000 条真实的新闻数据，同时包含结构化和非结构化字段。"
              "我先尝试直接解析门户首页，发现页面由脚本动态渲染，直接请求只能拿到空壳，于是改用 RSS 订阅源作为主要入口，"
              "配合滚动列表页补充链接，最后进入详情页抓取正文。采集时我把并发限制在 8 个线程、每次请求间隔 0.08 秒，"
              "避免给对方服务器造成压力。最终获得 5321 条有效数据，其中标题、时间、来源、链接是结构化字段，"
              "正文是非结构化字段，平均长度约 1170 字。整个过程耗时约 7 分钟，速率约每秒 13 条。”")
    body(doc, '讲完之后主动补一句：“我抽查了若干条记录，链接都能正常打开，数据是真实的。”'
              '这句话能提前化解最常见的质疑。')

    heading(doc, "十一、可能被追问的问题", 1)
    caption(doc, "表 3  成员 A 答辩问答准备")
    table(doc,
          ["可能被问", "建议回答"],
          [["数据是真实爬的吗", "是。RSS 与滚动页获取链接，再逐条进入详情页抓取正文，可当场打开链接验证"],
           ["为什么不是正好 3000 条", "清洗时按标题和链接双重去重，并过滤了正文过短的记录，最终保留 5321 条有效数据"],
           ["网站改版了怎么办", "采集逻辑分三层，频道地址与页面选择器都做成了配置项，改版后只需调整配置，不必重写代码"],
           ["这样爬取合规吗", "遵循基本礼貌：限制并发、设置请求间隔、携带浏览器标识，不对目标站点造成压力"],
           ["为什么有的日期是 2025 年", "部分 RSS 频道返回的是历史归档内容，这类数据计入总量，但趋势分析只取最近 8 天窗口"],
           ["为什么用 RSS 而不是直接爬网页", "RSS 是标准 XML 格式，字段规整且不受脚本渲染影响，稳定性远高于解析网页"]],
          widths=[4.6, 11.0])

    heading(doc, "十二、交付清单", 1)
    body(doc, '完成后向小组提交三样东西：news.csv 与 sample_100.csv 两个数据文件、'
              '采集时的终端输出截图、以及你记录的性能数据（条数、耗时、速率）。'
              '这三样分别对应报告的数据基础、运行佐证和第六章的性能表格。')

    out = os.path.join(OUTDIR, "成员A-数据采集操作手册.docx")
    doc.save(out)
    return out


# ==================== 文档 B ====================
def build_b():
    doc = new_doc()
    title_block(doc, "成员 B 任务操作手册",
                "数据分析与异常告警　|　运行环境：Windows　|　预计耗时：半天　|　对应报告第四章")

    heading(doc, "一、你的任务边界", 1)
    body(doc, '你负责流水线的第二环，把成员 A 交来的表格加工成结论。你的产出只有一个 result.json 文件，'
              '但里面要装四类内容：热点词排名、按日趋势序列、负面舆情明细、关键词突增记录。'
              '成员 C 会直接读取这个文件画图，所以字段名和结构不能随意改动。')
    body(doc, '你的工作难点不在把代码跑通，而在于让结果有意义。同样一批数据，'
              '分词方式不同、阈值不同，得出的热点词可能天差地别。本手册会把几个关键参数的来由讲清楚，'
              '这也是答辩时最容易被追问的部分。')

    caption(doc, "表 1  成员 B 的交付物与验收标准")
    table(doc,
          ["交付物", "内容要求", "验收方式"],
          [["result.json", "含 12 个字段，覆盖热点词、趋势、来源、两类告警", "用命令打印字段列表核对"],
           ["运行日志", "含 TOP10、告警条数、耗时、速率", "截图保存，写进报告"],
           ["参数说明", "三个关键阈值的取值依据", "写进报告第四章"]],
          widths=[3.4, 7.6, 4.6])

    heading(doc, "二、开工前的确认", 1)
    body(doc, '先确认 A 的产出已经到位。若文件不存在，说明上一步没完成，此时不要往下做。')
    cmd(doc, "dir news.csv")
    note(doc, "说明：dir 会显示文件大小与修改时间。news.csv 应有十几 MB；若提示找不到文件，"
              "说明当前目录不对，用 cd 切换到项目目录再试。")

    heading(doc, "三、安装依赖", 1)
    body(doc, 'B 环节用到分词、情感分析和数据处理三类库，同样用清单一次装齐。')
    cmd(doc, "pip install -r requirements.txt")
    note(doc, "说明：若之前已为 A 环节装过依赖，这一步会提示已满足，直接跳过即可。")
    body(doc, '验证三个关键库是否可用。')
    cmd(doc, "python -c \"import jieba, snownlp, pandas; print('依赖完整')\"")
    note(doc, "说明：输出“依赖完整”即可继续。jieba 首次导入时会构建词典缓存，"
              "看到 Building prefix dict 属于正常输出，不是报错。")

    heading(doc, "四、执行分析", 1)
    body(doc, '直接运行分析脚本。它会逐条读取正文，做分词、按日聚合、情感打分，最后写出结果文件。')
    cmd(doc, "python analysis.py")
    note(doc, "说明：整个过程约需 3 到 4 分钟，主要耗时在情感打分。正常输出包含热点词 TOP10、"
              "来源统计、日期跨度、两类告警条数、总耗时与速率。若中途报错，"
              "错误信息通常指向缺少依赖或 news.csv 格式异常。")

    heading(doc, "五、验证结果", 1)
    body(doc, '分析完成后，用一条命令核对结果文件的字段是否齐全。')
    cmd(doc, "python -c \"import json; r=json.load(open('result.json',encoding='utf-8')); print(list(r.keys()))\"")
    note(doc, "说明：应输出 12 个字段名，包括 total_count、top10_hot_words、trend_dates、"
              "trend_series、alarm_count、surge_alarm_count 等。缺少任何一个，C 的页面都会显示异常。")
    body(doc, '再核对关键数值是否符合预期。')
    cmd(doc, "python -c \"import json; r=json.load(open('result.json',encoding='utf-8')); "
             "print('趋势天数', len(r['trend_dates']), '负面告警', r['alarm_count'], '突增告警', r['surge_alarm_count'])\"")
    note(doc, "说明：本次实测为趋势 8 天、负面告警 682 条、突增告警 2 条。你的数值可能略有差异，"
              "属于正常现象，因为数据是每次重新采集的。")

    heading(doc, "六、三个关键参数的来由", 1)
    body(doc, '这一节是答辩的核心，请务必理解而不是死记。系统里有三个数字看起来是随手写的，'
              '实际上都有依据。')

    caption(doc, "表 2  三个关键参数及其依据")
    table(doc,
          ["参数", "取值", "为什么是这个数"],
          [["情感阈值", "0.2", "低于该值判为负面。实测标记 682 条，占总量约 12.8%，处于可接受区间；"
                              "调低会漏报，调高会把中性报道也算进去"],
           ["突增倍数", "2 倍", "当日提及量超过前三日均值两倍才告警，可过滤日常波动，只保留明显异常"],
           ["回看天数", "3 天", "趋势窗口仅 8 天，若回看 7 天，可用于比较的位置只剩最后一个，规则几乎无法触发"]],
          widths=[2.8, 2.2, 10.6])

    body(doc, '关于第三个参数，这里有个真实的调试经历值得讲。系统最初把回看天数设为 7 天，'
              '运行后一条突增告警都没有产生。检查后才发现，趋势窗口本身只有 8 天，'
              '回看 7 天意味着只有最后一个位置可以比较，规则形同虚设。改为 3 天后，'
              '系统识别出“市场”和“媒体”两条突增记录。这个故事在答辩时讲出来，'
              '比任何理论解释都更能说明你真的做过调试。')

    heading(doc, "七、理解分词的三层过滤", 1)
    body(doc, '热点词不是简单按出现次数排序，而是经过三层筛选。第一层按词性过滤，'
              '只保留名词，去掉动词形容词等修饰成分；第二层对照停用词表，'
              '剔除“的、了、是”这类虚词，以及“中国、国家、发展”这类新闻高频通用词；'
              '第三层剔除纯数字和英文串，避免日期、编号混入统计。')
    body(doc, '不加这三层过滤会怎样？早期版本直接按词频排序，结果前几名是“编辑”“国际”“项目”。'
              '它们出现次数确实最多，但对理解热点毫无帮助，因为“编辑”来自每篇新闻末尾的署名。'
              '加入过滤后，热点词变成“市场”“北京”“科技”“数据”，结果才具备解释力。'
              '这个对比是答辩时最有说服力的素材。')

    heading(doc, "八、记录性能数据", 1)
    body(doc, '脚本结束时会打印处理耗时与速率，抄下来写进报告第六章。本次实测为处理 5321 条、'
              '耗时 212.9 秒、速率 25.0 条每秒。')
    body(doc, '有一个优化细节可以写进报告：情感打分最初对全文计算，耗时约 9 分钟；'
              '改为取正文前 300 字后，耗时降到约 3.5 分钟，速率提升约 2.6 倍，'
              '而告警条数几乎不变。这说明对新闻文本而言，开头的表述已足以判断情感倾向。')

    heading(doc, "九、常见问题排查", 1)
    caption(doc, "表 3  分析环节常见问题")
    table(doc,
          ["现象", "可能原因", "处理办法"],
          [["提示找不到 news.csv", "工作目录不对", "用 cd 切换到项目目录，或用 dir 确认文件存在"],
           ["分词结果都是虚词", "停用词表未生效", "检查停用词集合是否包含该词，必要时补充"],
           ["情感打分极慢", "正文过长", "确认是否已按前 300 字截断，未截断则修改"],
           ["突增告警为 0", "回看天数超过窗口长度", "把回看天数改为 3 天以内"],
           ["结果文件字段缺失", "脚本版本较旧", "重新运行最新的 analysis.py"]],
          widths=[3.8, 5.2, 6.6])

    heading(doc, "十、答辩时怎么介绍", 1)
    body(doc, '介绍控制在 90 秒，重点讲清“做了什么分析、参数为什么这么设、结果说明什么”。'
              '下面这段话可以直接作为讲稿。')
    note(doc, "“我负责数据分析与异常告警。系统做了两类分析：一是热点词提取与趋势统计，"
              "用结巴分词配合词性过滤，只保留名词，再剔除虚词和高频通用词，得出排名前十的热点词，"
              "并按日期聚合成 8 天的趋势曲线；二是异常告警，用 SnowNLP 给每篇新闻打情感分，"
              "低于 0.2 的判为负面舆情，共识别 682 条；同时设置了关键词突增规则，"
              "当日提及量超过前三日均值两倍就告警，识别出 2 条。整个过程处理 5321 条数据，耗时约 3.5 分钟。”")
    body(doc, '讲完主动补充调参过程：“一开始热点词全是‘编辑’‘国际’这类词，加了词性过滤才变成‘市场’‘科技’；'
              '突增规则最初回看 7 天，一条告警都没有，改成 3 天才生效。”'
              '这两句话能立刻让老师相信你亲手做过。')

    heading(doc, "十一、可能被追问的问题", 1)
    caption(doc, "表 4  成员 B 答辩问答准备")
    table(doc,
          ["可能被问", "建议回答"],
          [["情感阈值为什么是 0.2", "实测该阈值标记 682 条，占总量约 12.8%，既能覆盖明显负面内容，又不会把中性报道算进来"],
           ["突增为什么是 2 倍、回看 3 天", "2 倍可过滤日常波动；回看 3 天是因为趋势窗口只有 8 天，回看 7 天时规则无法触发"],
           ["SnowNLP 的原理是什么", "基于朴素贝叶斯的中文情感分类，用商品评论语料训练，输出 0 到 1 的情感概率"],
           ["情感判断准确率多少", "未做人工标注验证，这是通用模型的局限；如需提高可用领域数据微调"],
           ["为什么不用更复杂的模型", "课程作业侧重全流程实践，通用模型已能满足告警需求，且推理速度快、依赖简单"],
           ["为什么按前 300 字判断情感", "新闻的倾向通常在开头已明确，截断后速度提升约 2.6 倍，告警条数几乎不变"]],
          widths=[4.6, 11.0])

    heading(doc, "十二、交付清单", 1)
    body(doc, '完成后向小组提交三样东西：result.json 结果文件、分析时的终端输出截图、'
              '以及三个关键参数的取值说明。前者供 C 直接使用，后两者写进报告第四章。')

    out = os.path.join(OUTDIR, "成员B-数据分析操作手册.docx")
    doc.save(out)
    return out


# ==================== 文档 C ====================
def build_c():
    doc = new_doc()
    title_block(doc, "成员 C 任务操作手册",
                "可视化与容器化部署　|　运行环境：Linux 虚拟机 + Render 公有云　|　预计耗时：半天　|　对应报告第五章")

    heading(doc, "一、你的任务边界", 1)
    body(doc, '你负责流水线的最后一环，把成员 B 的分析结果变成可访问的网页，并用容器封装起来。'
              '你的工作分三段：先在本地把页面调通，确认四张图和两张表都能正常显示；'
              '再把整个项目打包成镜像，在虚拟机里跑起来，让 Windows 的浏览器能够访问；'
              '最后把同一个镜像发布到公有云平台 Render，获得一个任何人都能打开的公网地址。')
    body(doc, '与前两位不同，你的难点不在代码逻辑，而在环境。端口映射、防火墙、镜像源、'
              '图表脚本加载，任何一环出问题都会导致页面打不开，而报错信息往往不够直观。'
              '本手册会把每个环节的验证方法写清楚，出问题时能快速定位。'
              '本地容器与公有云两套环境使用的是同一份 Dockerfile，区别只在云端多了一步推送代码。')

    caption(doc, "表 1  成员 C 的交付物与验收标准")
    table(doc,
          ["交付物", "内容要求", "验收方式"],
          [["可访问网页", "四张图、两张告警表正常显示", "浏览器打开确认无空白区域"],
           ["容器镜像", "构建成功，名称与版本正确", "docker images 能看到该镜像"],
           ["运行容器", "状态为 Up，端口映射生效", "docker ps 与 docker port 输出正确"],
           ["公网地址", "Render 分配的 https 地址可正常打开", "浏览器打开确认四图两表显示"],
           ["截图素材", "镜像列表、容器状态、网页效果", "至少三张，写进报告第五章"]],
          widths=[3.4, 7.6, 4.6])

    heading(doc, "二、把项目传进虚拟机", 1)
    body(doc, '三种方式任选其一。第一种是 VMware 共享文件夹，在虚拟机设置里把项目目录设为共享，'
              '虚拟机内通常出现在 /mnt/hgfs/ 下，改代码后两边同步，最省事。'
              '第二种是上传到代码仓库后克隆，适合项目已经托管的情况。'
              '第三种是直接把压缩包拖进虚拟机窗口再解压，适合临时传一次。')
    body(doc, '传好后进入目录，先确认关键文件都在。')
    cmd(doc, "cd /path/to/news_demo")
    cmd(doc, "ls")
    note(doc, "说明：ls 列出当前目录的全部文件。必须能看到 app.py、result.json、"
              "requirements.txt、Dockerfile 四个文件。其中 result.json 尤其重要，"
              "容器启动时要读它，缺了这个文件网页会报 500 错误。")

    heading(doc, "三、确认 Docker 可用", 1)
    body(doc, '构建之前先确认容器环境正常。')
    cmd(doc, "docker --version")
    note(doc, "说明：输出版本号即表示 Docker 已安装。若提示命令不存在，需要先安装；"
              "若提示无法连接守护进程，执行 sudo systemctl start docker 启动服务后再试。")

    heading(doc, "四、构建镜像", 1)
    body(doc, '这条命令会按 Dockerfile 的描述，依次完成拉取基础镜像、安装依赖、复制代码三步，'
              '最终生成一个名为 news-monitor、版本为 1.0 的镜像。')
    cmd(doc, "docker build -t news-monitor:1.0 .")
    note(doc, "说明：结尾的句点表示构建上下文是当前目录，不能省略。首次构建需要下载基础镜像并安装依赖，"
              "约需 2 到 5 分钟；再次构建时会复用缓存，通常几十秒即可完成。")
    body(doc, '如果安装依赖时长时间卡住或报 403 错误，说明默认的软件源不可用。'
              'Dockerfile 已把源做成可覆盖的参数，构建时换一个源即可。')
    cmd(doc, "docker build --build-arg PIP_INDEX=https://pypi.org/simple -t news-monitor:1.0 .")
    note(doc, "说明：这条命令与上一条作用相同，只是把下载源换成了官方源。"
              "国内网络下优先用默认配置，出现 403 时再用这条。")

    heading(doc, "五、启动容器", 1)
    body(doc, '镜像构建完成后启动容器。三个参数各有作用：-d 表示后台运行，'
              '--name 给容器起名便于后续管理，-p 把虚拟机的 5000 端口映射到容器内的 5000 端口。')
    cmd(doc, "docker run -d --name news-web -p 5000:5000 news-monitor:1.0")
    note(doc, "说明：没有 -p 参数，容器内的服务只能在容器内部访问，外部无法连接，"
              "这是初学者最常遗漏的一步。")
    body(doc, '启动后立即确认状态。')
    cmd(doc, "docker ps")
    note(doc, "说明：STATUS 列显示 Up 加时间表示正常运行。若显示 Exited，"
              "说明容器启动后立即退出，需要用下一条命令查看日志。")
    cmd(doc, "docker port news-web")
    note(doc, "说明：应输出 5000/tcp 对应 0.0.0.0:5000，表示端口映射已生效。"
              "若输出为空，说明启动时漏掉了 -p 参数，需要删除容器后重新启动。")

    heading(doc, "六、验证服务", 1)
    body(doc, '先在虚拟机内部测试，确认容器里的服务本身是正常的。')
    cmd(doc, "curl -I http://127.0.0.1:5000")
    note(doc, "说明：返回 HTTP/1.1 200 OK 表示服务正常。若连接被拒绝，"
              "说明容器没起来或端口没映射，回到上一节检查 docker ps 与 docker port。")
    body(doc, '容器内部正常后，再从 Windows 访问。由于容器运行在虚拟机里，'
              '浏览器在 Windows 上，中间隔了一层，因此必须用虚拟机的网卡地址，'
              '不能用 127.0.0.1。先查出虚拟机的地址。')
    cmd(doc, "ip addr")
    note(doc, "说明：在输出中找 ens33 或 eth0 后面的 inet 地址，形如 192.168.xxx.xxx。"
              "把这个地址记下来，在 Windows 浏览器里输入该地址加端口号即可访问。")
    body(doc, '若浏览器打不开，按表 2 逐层排查，从上往下依次验证。')

    caption(doc, "表 2  访问失败排查顺序")
    table(doc,
          ["排查层次", "验证命令", "正常结果", "异常时处理"],
          [["容器内服务", "curl -I http://127.0.0.1:5000", "返回 200", "查看 docker logs news-web"],
           ["端口映射", "docker port news-web", "显示 5000 映射", "删除容器，带 -p 参数重新启动"],
           ["虚拟机防火墙", "sudo ufw status", "显示 inactive", "执行 sudo ufw allow 5000 放行"],
           ["虚拟机网络", "ip addr 查看地址", "有合法内网地址", "改用桥接模式后重启虚拟机"]],
          widths=[3.2, 6.0, 3.6, 4.8])

    heading(doc, "七、采集报告截图", 1)
    body(doc, '答辩与报告需要三张截图，按顺序采集。第一张是镜像列表，证明构建成功；'
              '第二张是容器状态，证明服务在运行；第三张是浏览器里的网页效果，证明四张图正常渲染。'
              '完成第九节后，再补一张带地址栏的公网访问截图。'
              '截图时注意让终端字号大一些，投影时才看得清。')
    body(doc, '此外建议再截一张容器日志，内容包含 gunicorn 的启动信息与工作进程数量，'
              '这张图能佐证你使用了生产级服务器而非开发服务器。')

    heading(doc, "八、修改代码后的重新部署", 1)
    body(doc, '这一步极易出错：容器里运行的是镜像中的旧代码，直接改文件不会生效。'
              '正确顺序是先删除旧容器，再重新构建镜像，最后重新启动。')
    cmd(doc, "docker stop news-web && docker rm news-web")
    cmd(doc, "docker build -t news-monitor:1.0 .")
    cmd(doc, "docker run -d --name news-web -p 5000:5000 news-monitor:1.0")
    note(doc, "说明：三条命令必须按顺序执行。若跳过第一条直接启动，会提示容器名已被占用。"
              "构建时会命中依赖层的缓存，所以第二次构建通常很快。")

    heading(doc, "九、发布到公有云（Render）", 1)
    body(doc, '本地容器跑通后，再把项目发布到公有云平台，获得一个公网地址。'
              'Render 是一个支持 Docker 的云平台，免费实例足以支撑课程演示，'
              '它直接读取仓库里的 Dockerfile 来构建镜像，因此云端与本地用的是同一份部署文件，'
              '这正是容器化的价值所在。整个发布分四步，约 20 分钟。')

    heading(doc, "（一）准备仓库", 2)
    body(doc, '需要一个 GitHub 账号。新建一个仓库，名称建议用 news-monitor，'
              '属性选公开或私有均可。项目目录里已经放了 .gitignore 文件，'
              '它会让 17MB 的数据文件、截图和压缩包不进入仓库，只上传代码、'
              '依赖清单、Dockerfile、Procfile、render.yaml 和结果文件。')
    body(doc, '在 Windows 上安装 Git 后，在项目目录打开命令提示符，依次执行下面的命令完成推送。'
              '执行前把第五条里的仓库地址换成你自己的。')
    cmd(doc, "git init")
    cmd(doc, "git add .")
    cmd(doc, "git commit -m \"新闻监测系统 初始版本\"")
    cmd(doc, "git branch -M main")
    cmd(doc, "git remote add origin https://github.com/你的用户名/news-monitor.git")
    cmd(doc, "git push -u origin main")
    note(doc, "说明：git add 后可执行 git status 查看将要上传的文件列表，"
              "确认 news.csv 没有出现在列表里再推送。首次推送会弹窗要求登录 GitHub，按提示授权即可。")

    heading(doc, "（二）创建服务", 2)
    body(doc, '登录 Render 官网，用 GitHub 账号授权注册。进入控制台后点击新建，'
              '选择 Web Service，在列表中找到刚推送的仓库并连接。'
              '关键配置只有三项：语言选 Docker，区域选新加坡（离国内最近，访问较快），'
              '实例类型选免费。其余保持默认。')
    body(doc, '在环境变量一栏添加一条：名称填 PIP_INDEX，值填 https://pypi.org/simple。'
              'Render 会把它自动转成构建参数，云端构建时就会从官方源下载依赖，'
              '避免国内镜像在海外服务器上不可用。')
    note(doc, "说明：仓库里已提供 render.yaml 配置文件。若在新建时选择 Blueprint 而不是 Web Service，"
              "平台会读取该文件自动填好上述全部配置，更为省事。两种方式任选其一。")

    heading(doc, "（三）等待构建并获取地址", 2)
    body(doc, '点击部署后，页面会实时滚动显示构建日志，依次出现拉取基础镜像、安装依赖、'
              '复制代码三段内容。整个过程约 3 到 8 分钟，日志末尾出现部署成功的提示即表示完成。')
    body(doc, '构建完成后，页面顶部会显示一个形如 https://news-monitor-xxxx.onrender.com 的地址，'
              '点击即可打开。这就是可以写进报告、也可以在答辩时直接展示的公网地址。')
    body(doc, '在 Windows 浏览器里打开该地址，确认四张图和两张表都正常显示，然后截图保存。'
              '截图要连同浏览器地址栏一起截，地址栏里的网址是“公有云部署”最直接的证据。')

    heading(doc, "（四）休眠与唤醒", 2)
    body(doc, '免费实例有一个特点：15 分钟无人访问会自动休眠，下一次访问需要等待约 1 分钟冷启动，'
              '期间浏览器显示正在加载，这是正常现象，不是故障。')
    body(doc, '答辩当天提前几分钟打开一次地址，等页面出来后服务就已唤醒，'
              '之后 15 分钟内再打开都是秒开。建议答辩前把地址发给组员各自点一次，确保状态稳定。')

    heading(doc, "十、常见问题排查", 1)
    caption(doc, "表 3  部署环节常见问题")
    table(doc,
          ["现象", "可能原因", "处理办法"],
          [["容器状态为 Exited", "代码报错或缺少 result.json", "执行 docker logs news-web 查看具体错误"],
           ["网页报 500 错误", "结果文件缺失或格式异常", "确认 result.json 在目录中且内容完整"],
           ["网页打开但图表空白", "图表脚本从外网加载失败", "在 app.py 中指定图表资源地址，或改用本地脚本"],
           ["浏览器连接超时", "防火墙拦截或网络模式不符", "放行 5000 端口，或改用桥接网络"],
           ["构建时依赖安装失败", "软件源不可用", "本地构建加参数切换源；云端确认已设置 PIP_INDEX"],
           ["提示容器名已存在", "旧容器未删除", "先执行 docker rm news-web 再启动"],
           ["Render 构建失败", "依赖下载超时或文件缺失", "查看构建日志定位，确认 PIP_INDEX 已设置"],
           ["Render 地址打开很慢", "免费实例正在冷启动", "等待约 1 分钟；答辩前提前访问一次"],
           ["推送时提示仓库不存在", "地址填错或未新建仓库", "核对 git remote 的地址是否与网页一致"]],
          widths=[3.8, 5.2, 6.6])

    heading(doc, "十一、答辩时怎么介绍", 1)
    body(doc, '介绍控制在 90 秒，重点讲清“页面有什么、怎么部署的、为什么要上云”。'
              '下面这段话可以直接作为讲稿。')
    note(doc, "“我负责可视化与容器化部署。页面用 Flask 提供路由，用 Pyecharts 渲染图表，"
              "自上而下分为四部分：顶部是数据总量、告警数量等指标，中间依次是热点趋势折线图、"
              "关键词排名条形图、来源分布饼图、告警统计柱状图，最后是突增告警和负面舆情两张明细表。"
              "部署分两层：先在虚拟机里用 Docker 构建镜像并运行，验证端口映射与页面效果；"
              "再把同一份 Dockerfile 推送到公有云平台 Render，由云端构建并发布，"
              "得到一个公网地址，任何人都能直接访问。服务进程使用 gunicorn 而非开发服务器。"
              "选择容器是为了保证环境一致，镜像里固化了 Python 版本和全部依赖，"
              "本地与云端运行的是完全相同的环境。”")
    body(doc, '讲完可以补一句设计上的取舍：“趋势图最初想用词云，但词云依赖额外插件，'
              '在离线环境无法加载，改用条形图后既稳定又便于阅读长词。”'
              '这类细节能体现你的判断力，而不只是执行了教程。')

    heading(doc, "十二、可能被追问的问题", 1)
    caption(doc, "表 4  成员 C 答辩问答准备")
    table(doc,
          ["可能被问", "建议回答"],
          [["容器和虚拟机有什么区别", "虚拟机虚拟整台计算机含操作系统，容器只隔离应用进程、共享宿主内核，"
                                    "因此更轻量、启动更快、占用资源更少"],
           ["为什么要做端口映射", "容器有独立网络命名空间，内部端口默认不对外暴露，"
                                 "映射后宿主机才能把请求转发进去"],
           ["为什么用 gunicorn 而不是 Flask 自带服务器", "Flask 自带的是开发服务器，单线程、性能低、不稳定；"
                                                          "gunicorn 支持多进程，适合生产环境"],
           ["Dockerfile 里为什么先复制依赖清单", "利用镜像分层缓存，修改代码时不必重新安装依赖，构建更快"],
           ["本地和云端用的是同一个镜像吗", "是同一份 Dockerfile，本地和 Render 各自构建；"
                                        "基础镜像与依赖版本固定，结果一致"],
           ["云平台为什么选 Render", "原生支持 Dockerfile，免费实例够课程演示，配置简单，"
                                  "比自购云服务器更适合小项目"],
           ["页面响应为什么这么快", "分析结果已预先固化为文件，页面请求时不做计算，只读取数据并渲染"],
           ["如果现场演示连不上怎么办", "优先用公网地址；若网络异常则切换到虚拟机本地容器；"
                                      "同时准备了运行截图作为备选"]],
          widths=[4.6, 11.0])

    heading(doc, "十三、交付清单", 1)
    body(doc, '完成后向小组提交五样东西：Render 公网地址、虚拟机本地访问地址（含虚拟机 IP）、'
              'Dockerfile 与项目代码、公网与本地各一张运行截图、以及你记录的构建耗时与镜像体积。'
              '前两项证明系统已上线，后三项写进报告第五章。')

    out = os.path.join(OUTDIR, "成员C-部署操作手册.docx")
    doc.save(out)
    return out


if __name__ == "__main__":
    for fn in (build_a, build_b, build_c):
        p = fn()
        print("saved:", p, os.path.getsize(p), "bytes")
