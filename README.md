# 社会热点新闻数据爬取与公有云实时监测系统（课程大作业）

> 对应题目：题目三「社会热点新闻数据爬取与公有云实时监测系统」
> 全流程：数据爬取 → 预处理 → 大数据分析与异常告警 → 可视化 → 容器化部署

---

## 一、整体流程与角色分工

```
        成员A（进货）              成员B（加工）                成员C（开店）
   ┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐
   │  crawler.py      │     │  analysis.py     │     │  app.py          │
   │                  │     │                  │     │                  │
   │ RSS 聚合         │     │ jieba 分词       │     │ Flask 路由       │
   │ 滚动页解析  ─────┼──▶  │ 热点词 TOP10 ────┼──▶  │ Pyecharts 四图   │
   │ 详情页抓正文     │CSV  │ 按日趋势聚合     │JSON │ 告警明细表       │
   │ 清洗 / 去重      │     │ SnowNLP 情感告警 │     │ 容器化部署       │
   │                  │     │ 关键词突增告警   │     │                  │
   └──────────────────┘     └──────────────────┘     └──────────────────┘
         news.csv                  result.json            http://IP:5000
```

| 成员 | 负责环节 | 产出文件 | 报告对应章节 |
| --- | --- | --- | --- |
| A | 数据采集与预处理 | `news.csv`、`sample_100.csv` | 第三章 数据爬取与预处理 |
| B | 数据分析与异常告警 | `result.json` | 第四章 数据分析与告警算法 |
| C | 可视化与容器化部署 | `app.py`、`Dockerfile` | 第五章 可视化与云端部署 |
| 三人共担 | 系统架构、性能测试、总结 | 性能测试表 | 第一、二、六章 |

---

## 二、项目目录结构

```
news_demo/
├─ crawler.py          # 成员A：数据采集与预处理（进货）
├─ analysis.py         # 成员B：分词分析 + 趋势分析 + 情感/突增告警（加工）
├─ app.py              # 成员C：Flask 可视化 + 四张图表 + 两张告警表
├─ requirements.txt    # Python 依赖清单（本地安装与镜像构建共用）
├─ Dockerfile          # 容器镜像构建脚本
├─ .dockerignore       # 构建镜像时忽略的文件，减小镜像体积
├─ Procfile            # PaaS 平台启动配置，监听平台分配的 $PORT
├─ render.yaml         # Render 蓝图配置（一键创建云服务）
├─ .gitignore          # 推送 GitHub 时忽略数据文件与截图
├─ news.csv            # A 运行产出：全量新闻数据（5321 条真实数据，17.2MB）
├─ sample_100.csv      # 前 100 条数据样本（报告“数据样本”配图用）
├─ result.json         # B 运行产出：热点词 / 趋势 / 来源统计 / 告警明细
├─ screenshots/        # 页面演示截图（报告插图用）
├─ docs/               # 作业要求截图
└─ README.md           # 本说明
```

---

## 三、环境准备

Python 3.10 以上。在项目目录打开命令行，安装依赖：

```bash
pip install -r requirements.txt
```

这条命令会读取 `requirements.txt` 里列出的 8 个库并自动安装，比手动一条条 `pip install` 更不容易漏装。安装完可以验证一下关键库是否就位：

```bash
python -c "import requests, bs4, feedparser, pandas, jieba, snownlp, flask, pyecharts; print('依赖完整')"
```

输出 `依赖完整` 说明环境没问题；若报 `ModuleNotFoundError`，说明缺哪个库就单独装哪个。

---

## 四、运行流程（A → B → C，顺序不可颠倒）

### 第 1 步：成员 A 采集数据

```bash
python crawler.py
```

脚本会依次执行三条采集通道：先解析 35 个 RSS 频道拿到标题、时间、链接、摘要；再抓取中新网 8 天的滚动列表页补充链接；最后用 8 个线程并发进入详情页抓取新闻正文。全过程带 0.08 秒请求间隔，避免给目标站点造成压力。

运行结束后查看产出：

```bash
ls -lh news.csv sample_100.csv
```

应能看到两个文件，`news.csv` 约 17MB。再确认数据条数：

```bash
python -c "import pandas as pd; d=pd.read_csv('news.csv'); print(len(d), list(d.columns))"
```

输出 `5321 ['title', 'publish_time', 'source', 'url', 'content']` 即为正常。首次运行约需 7 分钟（受网络影响），之后可重复运行覆盖旧数据。

### 第 2 步：成员 B 分析与告警

```bash
python analysis.py
```

脚本读取 `news.csv`，逐条做词性过滤分词、按日聚合热点词提及量、SnowNLP 情感打分，最后把热点词、趋势序列、来源统计、负面告警与突增告警全部写入 `result.json`。

运行完检查结果文件是否完整：

```bash
python -c "import json; r=json.load(open('result.json',encoding='utf-8')); print(list(r.keys())); print('趋势天数', len(r['trend_dates']), '告警', r['alarm_count'])"
```

应输出 12 个字段名，趋势天数 8，告警 682。这一步约需 3～4 分钟，主要耗时在 SnowNLP 逐条打分。

### 第 3 步：成员 C 启动可视化

```bash
python app.py
```

浏览器打开 `http://127.0.0.1:5000`，应看到四张图（趋势折线、关键词 TOP10、来源饼图、告警柱状图）和两张表（突增告警、负面舆情明细）。

---

## 五、容器化部署（虚拟机 Docker）

> Docker 装在虚拟机里是标准做法，虚拟机提供 Linux 环境，容器运行在其中。

### 5.1 把项目放进虚拟机

三种方式任选：VMware 共享文件夹（虚拟机内路径通常为 `/mnt/hgfs/`）、`git clone`、或直接拖拽 zip 进虚拟机后解压。进入目录后先确认文件齐全：

```bash
cd /path/to/news_demo
ls
```

必须能看到 `Dockerfile`、`app.py`、`result.json` 三个文件——**`result.json` 缺失会导致容器启动后网页报 500**。

### 5.2 构建镜像

```bash
docker build -t news-monitor:1.0 .
```

按 `Dockerfile` 逐条执行：拉取 `python:3.11-slim` 基础镜像 → 安装依赖 → 复制代码。结尾的 `.` 表示构建上下文为当前目录，不能省略。首次构建需下载基础镜像，约 2～5 分钟。

构建完成后查看镜像：

```bash
docker images
```

找到 `news-monitor` 那一行，记下镜像大小，报告里可写“镜像体积约 XXX MB”。

### 5.3 启动容器

```bash
docker run -d --name news-web -p 5000:5000 news-monitor:1.0
```

`-d` 后台运行，`--name` 指定容器名，`-p 5000:5000` 把虚拟机 5000 端口映射到容器内 5000 端口。**没有端口映射，外部无法访问。**

确认运行状态：

```bash
docker ps
```

`STATUS` 为 `Up xx seconds` 即正常；若显示 `Exited`，用下面的命令看报错原因：

```bash
docker logs news-web
```

### 5.4 从 Windows 浏览器访问

容器在虚拟机内，浏览器在 Windows 上，需要用**虚拟机 IP** 而非 `127.0.0.1`。先查 IP：

```bash
ip addr
```

找 `ens33` 或 `eth0` 后的 `inet` 地址（形如 `192.168.xxx.xxx`），在 Windows 浏览器打开 `http://该IP:5000`。

打不开时按顺序排查：

| 排查项 | 命令 | 正常结果 |
| --- | --- | --- |
| 容器内服务 | `curl -I http://127.0.0.1:5000` | `HTTP/1.1 200 OK` |
| 端口映射 | `docker port news-web` | `5000/tcp -> 0.0.0.0:5000` |
| 虚拟机防火墙 | `sudo ufw status` | 若 active 则执行 `sudo ufw allow 5000` |
| VMware 网络 | 虚拟机设置 → 网络适配器 | NAT 或桥接均可，改后重启虚拟机 |

### 5.5 停止与重新部署

```bash
docker stop news-web && docker rm news-web
```

改代码后需重新构建镜像再启动，否则容器里跑的仍是旧代码。

---

## 六、公有云上线（Render）

本地容器验证通过后，可把同一个 Dockerfile 发布到 Render，获得公网地址。四步完成：

1. **推送代码**：在 GitHub 新建仓库，在项目目录执行 `git init`、`git add .`、`git commit`、`git push`。目录中的 `.gitignore` 会排除 17MB 数据文件与截图，只上传代码、Dockerfile、`render.yaml`、`Procfile` 和 `result.json`。
2. **创建服务**：在 Render 控制台新建 Web Service 并连接该仓库，语言选 **Docker**，区域选新加坡，实例选免费。
3. **设置依赖源**：在环境变量中添加 `PIP_INDEX = https://pypi.org/simple`，Render 会自动把它转为构建参数，避免海外构建时国内镜像不可用。若新建时选择 Blueprint，`render.yaml` 会自动填好这些配置。
4. **获取地址**：构建约 3 到 8 分钟，完成后得到 `https://xxx.onrender.com` 形式的公网地址。

免费实例 15 分钟无访问会休眠，再次访问需等待约 1 分钟，答辩前提前打开一次即可。`Procfile` 已改为监听平台分配的 `$PORT`，若改用原生 Python 运行时也可直接使用。

---

## 七、本次实测数据（报告可直接引用）

### 6.1 数据采集

| 项目 | 实测值 |
| --- | --- |
| 采集通道 | RSS 聚合（35 个频道）+ 中新网滚动页（8 天）+ 详情页正文 |
| 原始链接 | 5603 条 |
| 清洗去重后 | **5321 条**（≥3000 达标） |
| 来源分布 | 中国新闻网 3217 条、人民网 2104 条 |
| 结构化字段 | 标题、发布时间、来源、链接 |
| 非结构化字段 | 新闻正文（平均约 1170 字） |
| 采集耗时 | 408.7 秒，13.0 条/秒 |

### 6.2 数据分析

| 项目 | 实测值 |
| --- | --- |
| 处理数据量 | 5321 条 |
| 热点词 TOP10 | 市场 3293、北京 2741、科技 2724、数据 2536、媒体 2518、全国 2470、世界 2402、体系 2309、生态 2258、中心 2228 |
| 趋势窗口 | 2026-11-28 ~ 2026-12-05（8 天，样本 3213 条） |
| 负面舆情告警 | 682 条（情感分 < 0.2） |
| 关键词突增告警 | 2 条（市场 2.21×、媒体 2.07×） |
| 分析耗时 | 212.9 秒，25.0 条/秒 |

### 6.3 可视化与访问

| 项目 | 实测值 |
| --- | --- |
| 图表数量 | 4 张 |
| 告警表格 | 2 张 |
| 首页响应 | HTTP 200，约 0.03 秒（本地） |

---

## 八、数据样本与统计说明（作业要求项）

- **数据量**：5321 条，全部为真实联网采集的新闻。
- **结构化字段**：标题、发布时间、来源、链接。
- **非结构化字段**：新闻正文。
- **数据样本**：`sample_100.csv` 为前 100 条，报告中贴入该表截图并附字段说明。
- **日期说明**：中新网滚动页提供 2026-11-28 至 2026-12-05 连续日期，用于趋势分析；人民网 RSS 含部分历史归档（2021—2025），计入总量但不参与趋势窗口。

---

## 九、报告截图清单

| 章节 | 截图内容 | 获取方式 |
| --- | --- | --- |
| 第三章 | CSV 前 100 行 | 打开 `sample_100.csv` 截图 |
| 第三章 | 采集运行日志 | 运行 `crawler.py` 时截取终端输出 |
| 第四章 | 热点词 TOP10 与告警统计 | 运行 `analysis.py` 时截取终端输出 |
| 第四章 | 趋势折线图 | `screenshots/01_热点趋势折线图.png` |
| 第五章 | 网页四张图 | `screenshots/` 下三张 |
| 第五章 | 镜像构建成功 | `docker images` |
| 第五章 | 容器运行中 | `docker ps` |
| 第五章 | 公网/虚拟机 IP 访问 | 浏览器截图 |
| 第六章 | 性能测试汇总 | 本文第六章三张表 |

---

## 十、常见问题

**1. 图表区域空白**
pyecharts 默认从 CDN 加载 ECharts 脚本，网络不通时图表不显示。在 `app.py` 顶部加：
```python
from pyecharts.globals import CurrentConfig
CurrentConfig.ONLINE_HOST = "https://assets.pyecharts.org/assets/"
```

**2. 容器启动后网页报 500**
多为 `result.json` 未复制进镜像。检查目录内是否有该文件，或查看 `docker logs news-web` 的具体报错。

**3. 采集条数不足 3000**
在 `crawler.py` 的 `SCROLL_DAYS` 里增加日期，或往 `RSS_FEEDS` 里加频道，然后重跑第 1 步。

**4. 分析阶段很慢**
SnowNLP 逐条打分是瓶颈。若机器性能较弱，可把 `analysis.py` 中 `content[:300]` 改为 `content[:150]`，速度提升约一倍，准确率影响很小。

---

## 十一、提交材料清单（学习通）

1. 完整代码压缩包（含爬取、预处理、分析、部署代码与配置文件）；
2. 课程报告（按模板分章节，嵌入 `screenshots/` 截图与 `sample_100.csv` 样本）；
3. 压缩包命名格式：`班级-学号-姓名.zip`。
