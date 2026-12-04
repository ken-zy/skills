# Skills 索引

本仓库包含 **12 个顶层 Skill 目录**（其中 `jdy_finance_skills` 为多模块金融投研合集）。下方先给出全量总览，再按**用途维度**分类索引——同一个 Skill 可出现在多个用途分类中。

---

## 一、全量总览

| Skill | 入口 | 一句话说明 | 适用用途 |
| --- | --- | --- | --- |
| `jdy_writer` | [SKILL.md](jdy_writer/SKILL.md) | 撰写/修改公众号文章与 X 中文内容，并执行草稿与发布流程 | 内容写作、社媒发布 |
| `higgsfield-viral-cover` | [SKILL.md](higgsfield-viral-cover/SKILL.md) | 为小红书/抖音/快手/视频号/B站/YouTube 双引擎设计并生成高 CTR 爆款封面，含手机信息流小图体检 | 视觉封面、内容写作、视频制作 |
| `jdy-url-to-markdown` | [SKILL.md](jdy-url-to-markdown/SKILL.md) | 抓取网页原文为 Markdown（含图片/内嵌视频持久化），并下载多平台视频、音频与字幕 | 信息采集、知识管理、内容写作、视频制作 |
| `jdy-voiceover` | [SKILL.md](jdy-voiceover/SKILL.md) | 调用本机 Voice Studio 制作/克隆本人声线旁白、语义分段、停顿优化与白板笔声混音 | 视频制作、音频配音 |
| `jdy-whiteboard-video` | [SKILL.md](jdy-whiteboard-video/SKILL.md) | 将文章/截图/故事制作成手绘逐笔白板讲解视频（文案、图稿、笔顺、字幕、音画对齐与封装） | 视频制作、内容写作 |
| `daily-note` | [SKILL.md](daily-note/SKILL.md) | 在 Obsidian 中按 `T-Daily` 模板创建或补充每日笔记 | 知识管理、日常效率 |
| `defillama-free` | [SKILL.md](defillama-free/SKILL.md) | 使用 DefiLlama 免费 API 查协议 TVL、费用收入、成交量、稳定币与收益池，带来源口径校验 | 链上数据、金融投研、信息采集 |
| `jdy_finance_skills` | [README.md](jdy_finance_skills/README.md) | 独立投资者金融投研合集，涵盖传统金融（TradFi）、加密（Crypto）、宏观（Macro）与组合管理（Portfolio） | 金融投研、链上数据、信息采集、日常效率 |
| `prompt-optimizer` | [SKILL.md](prompt-optimizer/SKILL.md) | 编写与优化可直接复用的 AI 提示词，补齐目标、约束与验收标准 | 提示词工程、内容写作、开发提效 |
| `merge-check` | [SKILL.md](merge-check/SKILL.md) | 检查当前 Git 分支是否包含最新 `origin/main`，必要时 rebase（不自动 push 或合并） | Git 工作流、开发提效 |
| `merge-to-main` | [SKILL.md](merge-to-main/SKILL.md) | 同步最新 `main`、完成验证并执行已授权的分支合并 | Git 工作流、开发提效 |
| `check-ip-quality` | [SKILL.md](check-ip-quality/SKILL.md) | 基于可追溯证据检查或比较公网 IP 的信誉、归属与代理风险 | 网络与环境排查、社媒发布 |

---

## 二、按用途分类（多标签索引）

### 1. 内容写作与社媒发布
* **[jdy_writer](jdy_writer/SKILL.md)** — 公众号长文与 X 中文图文帖的起草、风格校准、排版、配图上传与发布收尾。
* **[higgsfield-viral-cover](higgsfield-viral-cover/SKILL.md)** — 文章与短视频的高点击率封面设计、多比例安全区输出与信息流小图可读性体检。
* **[jdy-url-to-markdown](jdy-url-to-markdown/SKILL.md)** — 写作前抓原文、保存文章配图、提取 B站/YouTube/X/小红书视频字幕作为一手素材。
* **[jdy-whiteboard-video](jdy-whiteboard-video/SKILL.md)** — 将已有文章或故事改写成口播旁白与手绘分镜视频，扩展多平台内容形态。
* **[prompt-optimizer](prompt-optimizer/SKILL.md)** — 优化写作提示词、生图提示词及可复用内容模板。
* **[check-ip-quality](check-ip-quality/SKILL.md)** — 排查账号登录环境、代理节点或公众号固定出口 IP 的信誉风险。

### 2. 视觉封面、音频配音与视频制作
* **[higgsfield-viral-cover](higgsfield-viral-cover/SKILL.md)** — AI 换景重绘 + 本地人像精修（模式 A）或 0 额度本机实拍原帧 + Chrome 像素级排版（模式 B），一次输出多平台比例。
* **[jdy-voiceover](jdy-voiceover/SKILL.md)** — 基于本机 Voice Studio 生成本人声音旁白，执行语义分段、温和缩停顿及柔和笔声混音。
* **[jdy-whiteboard-video](jdy-whiteboard-video/SKILL.md)** — 手绘白板故事视频全流程（图稿、语义笔顺、手部动画、字幕、对齐 Voice Studio 音轨与封装）。
* **[jdy-url-to-markdown](jdy-url-to-markdown/SKILL.md)** — 多平台视频/音频/字幕下载与媒体信息探测，用于素材采集与参考拆解。

### 3. 信息采集、知识管理与日常效率
* **[jdy-url-to-markdown](jdy-url-to-markdown/SKILL.md)** — 网页转干净 Markdown（带 YAML front matter）并本地持久化图片与内嵌视频，方便归档进知识库。
* **[daily-note](daily-note/SKILL.md)** — 通过 Obsidian CLI 按 `T-Daily` 模板创建或增量补充 `50_Daily/YYYY/MM/YYYY-MM-DD.md`。
* **[defillama-free](defillama-free/SKILL.md)** — 零依赖脚本抓取链上协议指标并导出可核验的历史数据。
* **[jdy_finance_skills](jdy_finance_skills/README.md)** — 其中的 `macro/morning-note`、`macro/catalyst-calendar`、`macro/news-digest` 适用于每日市场跟踪与事件日历管理。

### 4. 金融投研与链上数据分析
* **[defillama-free](defillama-free/SKILL.md)** — DefiLlama 免费 API 独立取数与口径校验（TVL、费用/收入、DEX 成交量、稳定币、收益池）。
* **[jdy_finance_skills](jdy_finance_skills/README.md)** — 完整投研插件合集（4 个子模块、20 个活跃子 Skill，明细见下方附录）：
  * **加密与链上（`crypto`）**：空投评估、合约级代币调研、DeFi 协议分析、Dune 链上 SQL 查询、代币基本面与代币经济学。
  * **宏观与事件（`macro`）**：宏观经济看板、每日晨报、催化剂日历、自动新闻补充。
  * **传统金融（`tradfi`）**：DCF 估值、可比公司分析、财报点评、竞争格局、模型更新、选股思路、投资逻辑追踪、表格审计与数据清洗。
  * **组合管理（`portfolio`）**：组合再平衡、税务亏损收割（TLH）。

### 5. Git 工作流、开发提效与网络排查
* **[merge-check](merge-check/SKILL.md)** — 合并前核对当前分支与 `origin/main` 差距并在需要时 rebase。
* **[merge-to-main](merge-to-main/SKILL.md)** — 同步最新 `main`、执行验证与复核后完成已授权合并。
* **[prompt-optimizer](prompt-optimizer/SKILL.md)** — 精简与结构化 Agent / 开发任务提示词。
* **[check-ip-quality](check-ip-quality/SKILL.md)** — 核验开发机、代理或发信出口 IP 的黑名单、归属与代理风险。

---

## 三、常见组合用法

* **公众号 / X 内容生产**：`jdy-url-to-markdown`（收素材）→ `jdy_writer`（成稿与发布）→ `higgsfield-viral-cover`（做封面）
* **手绘白板视频制作**：`jdy-url-to-markdown`（取素材）→ `jdy-voiceover`（配音与笔声混音）+ `jdy-whiteboard-video`（分镜与成片）→ `higgsfield-viral-cover`（视频封面）
* **加密 / 宏观投研**：`defillama-free`（链上免费取数）+ `jdy_finance_skills`（分析框架与研报输出）→ `daily-note`（沉淀到 Obsidian）
* **分支合入与收尾**：`merge-check`（同步检查）→ `merge-to-main`（验证并合并）

---

## 四、附录：`jdy_finance_skills` 活跃子 Skill 明细

| 模块 | 子 Skill | 说明 |
| --- | --- | --- |
| `crypto` | [airdrop-eval](jdy_finance_skills/crypto/skills/airdrop-eval/SKILL.md) | 空投项目 v3 门槛+加权评分与档位判定 |
| `crypto` | [crypto-project-research](jdy_finance_skills/crypto/skills/crypto-project-research/SKILL.md) | 按链与合约地址做 GeckoTerminal / CoinGecko 链上快照调研 |
| `crypto` | [defi-protocol](jdy_finance_skills/crypto/skills/defi-protocol/SKILL.md) | DeFi 协议 TVL、多链分布、收益与竞品分析 |
| `crypto` | [onchain-query](jdy_finance_skills/crypto/skills/onchain-query/SKILL.md) | 基于 Dune Analytics MCP 的自然语言/SQL 链上查询 |
| `crypto` | [token-analysis](jdy_finance_skills/crypto/skills/token-analysis/SKILL.md) | 代币基本面、代币经济学与市场结构分析 |
| `macro` | [catalyst-calendar](jdy_finance_skills/macro/skills/catalyst-calendar/SKILL.md) | 传统金融与加密关键事件/解锁/财报催化剂日历 |
| `macro` | [macro-dashboard](jdy_finance_skills/macro/skills/macro-dashboard/SKILL.md) | 利率、通胀、就业、情绪与加密宏观全景看板 |
| `macro` | [morning-note](jdy_finance_skills/macro/skills/morning-note/SKILL.md) | 2 分钟隔夜市场动态与关键事件每日晨报 |
| `macro` | [news-digest](jdy_finance_skills/macro/skills/news-digest/SKILL.md) | 提及公司或代币时自动补充最新新闻 |
| `portfolio` | [portfolio-rebalance](jdy_finance_skills/portfolio/skills/portfolio-rebalance/SKILL.md) | 持仓偏离度计算与税务/成本感知再平衡建议 |
| `portfolio` | [tax-loss-harvesting](jdy_finance_skills/portfolio/skills/tax-loss-harvesting/SKILL.md) | 税务亏损收割（TLH）与 Wash Sale 替代标的建议 |
| `tradfi` | [audit-xls](jdy_finance_skills/tradfi/skills/audit-xls/SKILL.md) | 财务模型与表格公式审计、配平与逻辑体检 |
| `tradfi` | [clean-data-xls](jdy_finance_skills/tradfi/skills/clean-data-xls/SKILL.md) | 表格脏数据标准化、去重与格式清洗 |
| `tradfi` | [competitive-analysis](jdy_finance_skills/tradfi/skills/competitive-analysis/SKILL.md) | 行业竞争格局、同行对标与市场定位分析 |
| `tradfi` | [comps-analysis](jdy_finance_skills/tradfi/skills/comps-analysis/SKILL.md) | 可比公司估值倍数与同业基准表 |
| `tradfi` | [dcf-model](jdy_finance_skills/tradfi/skills/dcf-model/SKILL.md) | 基于财报数据的 DCF 现金流折现估值模型 |
| `tradfi` | [earnings-analysis](jdy_finance_skills/tradfi/skills/earnings-analysis/SKILL.md) | 季度财报超预期/不及预期分析与更新报告 |
| `tradfi` | [idea-generation](jdy_finance_skills/tradfi/skills/idea-generation/SKILL.md) | 系统化选股筛选与主题投资机会挖掘 |
| `tradfi` | [model-update](jdy_finance_skills/tradfi/skills/model-update/SKILL.md) | 按最新财报/指引刷新财务模型假设与估值 |
| `tradfi` | [thesis-tracker](jdy_finance_skills/tradfi/skills/thesis-tracker/SKILL.md) | 持仓与观察列表投资逻辑及关键节点追踪 |

> 注：`jdy_finance_skills/tradfi/_reference/` 下另含 16 个投行/研究参考模板，按需查阅即可。
