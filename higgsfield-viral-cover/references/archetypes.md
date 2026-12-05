# Higgsfield 风格 5 大爆款视觉原型与 Prompt 手册

> 适用范围：模式 A（AI 端到端生图）提示词蓝本 + 模式 B（本地实拍原帧 Chrome 排版）视觉参数基线。  
> 所有色值与构图均遵循「高对比、零剧透、酸橙绿唯一强调色、真实 24mm/35mm 镜头感」。

---

## 一、通用色彩与质感 Token

| 角色 | 色值 | 用途 |
|---|---|---|
| **Acid Lime 酸橙绿（唯一高亮色）** | `#D4FF00` / `#CCFF00` | 金句实心高亮底块、核心关键词、黑板粉笔圈选、电影海报左侧竖条 |
| **Pure White 纯白** | `#FFFFFF` | 主标题对比白字、手绘弯箭头、纪实引言白字 |
| **Obsidian Black 曜石黑** | `#0A0B0C` | 酸橙绿底块上的超粗黑字、暗调背景基色 |
| **Matte Charcoal 哑光深炭** | `#14191B` / `#1D2324` | 黑板与暗调工作室背景 |
| **Clean Studio Light 浅灰棚拍白** | `#F2F3F5` | White-Studio Proof 实证型浅底 |

---

## 二、通用人像锚定片段（AI 生图必带：锁角度防假脸 + 防显老）

每次调用 `image-generator` 锁定真人底片换背景时，**必须**拼入以下人像约束段落（核心纪律：**严禁要求 AI 自由脑补大角度转身或全新头姿**，必须锁死参考原照的头肩角度与相近手势，确保 100% 是本人；若仍略显老，出图后交由 `scripts/retouch_portrait.py` 本地高低频柔化眼袋法令纹）：

```text
SUBJECT, POSE-LOCK & NATURAL COMMERCIAL LIGHTING:
- Preserve 100% EXACT facial identity, eye shape, nose, mouth, half-rim browline glasses, neat dark-brown hairstyle, and outfit from the reference photo.
- STRICT POSE & HEAD-ANGLE LOCK: Keep the EXACT same head angle, camera perspective, facial expression, and natural hand gesture as the reference photo — DO NOT invent a rotated side-profile pose or re-synthesize a different face geometry.
- Unified physical light field: Place the subject and the new background inside ONE coherent camera lens, depth-of-field, and natural studio light falloff (ZERO hard-pasted cutout edges).
- Rested youthful commercial lighting (~29–31yo founder energy): soft even warm studio key fill light across the face, gently brighten and soften under-eye shadows, forehead creases, and nasolabial folds while preserving fine natural skin texture — NEVER aged, NEVER harsh downward shadow wrinkles, NEVER waxy plastic doll.
```

---

## 三、5 大视觉原型详解与 AI 提示词模板

### 原型 1 · `chalkboard-editorial`（黑板/暗调工作室 × 前景景深遮挡）
- **适用题材**：概念科普、AI 术语拆解、方法论对比、工具组合框架（如 EP.06「5 个 AI 热词」）。
- **核心视觉手法**：暗哑光黑板填满背景上方 65%，用极简白粉笔写出核心英文词/极简对比表，**只用酸橙绿粉笔圈出或高亮最关键的一项**，留白问号绝不剧透答案；人物在前景偏下，头肩自然遮挡黑板下沿形成立体景深；底部满宽 2 行超粗大字（白 + 酸橙绿）。
- **Prompt 模板**：
```text
Generate a {{RATIO_DESC}} high-CTR Higgsfield-style viral cover photograph based strictly on {{REF_IMAGE_PATH}}.

{{PORTRAIT_BEAUTIFICATION_BLOCK}}

SCENE & FOREGROUND DEPTH OVERLAP:
- Candid 24mm f/2.0 close-up studio realism with natural warm key lighting and subtle film grain.
- Pose lock: Keep the EXACT same head angle, camera perspective, and natural hand gesture as {{REF_IMAGE_PATH}} (DO NOT invent a rotated side-profile pose or change facial geometry).
- Behind the subject (slightly soft-focused) is a dark matte charcoal chalkboard filling the upper 65% of the frame.
- Written neatly in white chalk on the board are ONLY these exact unique items (ZERO duplicates, ZERO Chinese answers/spoilers): {{BOARD_ITEMS}}. Highlight ONLY the final key item `{{ACCENT_ITEM}}` with a vivid electric acid-lime (#CCFF00) chalk circle or box.
- The subject's head and hair naturally overlap the lower-middle edge of the chalkboard writing for authentic 3D depth.

TYPOGRAPHY (100% razor-sharp Simplified Chinese, ZERO typos, ZERO muddy outline):
- Lower foreground spanning 85% width over dark clothing with soft natural shadow falloff:
  - Line 1 (ultra-bold pure white sans-serif): `{{LINE1}}`
  - Line 2 (ultra-bold electric acid-lime #CCFF00 sans-serif): `{{LINE2}}`
- Full-bleed edge-to-edge photo, zero borders, zero episode badges, zero bottom tables.
```

---

### 原型 2 · `documentary-quote`（纪实金句特写 × 酸橙绿实心高亮块）
- **适用题材**：反共识观点、效率心法、深度访谈、100% 实拍原帧零割裂封面（**模式 B 本地渲染首选**）。
- **核心视觉手法**：35mm 电影纪实近景人物居右下/中右，左上/中上留深炭暗调负空间；纯白超大引言第一行 + **实心酸橙绿 `#D4FF00` 矩形高亮块压纯黑超粗字**第二行 + 一行克制英文关键词 + 白色手绘弯箭头配手写小注指向人物。
- **Prompt 模板（如需 AI 生成）**：
```text
Generate a {{RATIO_DESC}} Higgsfield-style "Documentary Quote Poster" viral cover based strictly on {{REF_IMAGE_PATH}}.

{{PORTRAIT_BEAUTIFICATION_BLOCK}}

COMPOSITION & LIGHTING:
- Cinematic 35mm documentary interview close-up; subject positioned in the lower-right / center-right looking calmly and warmly into the lens, bathed in directional soft natural window light from the left.
- Deep matte charcoal-teal architectural shadow background with clean dark negative space in the upper-left for typography, subtle 35mm film grain.

TYPOGRAPHY (100% razor-sharp Simplified Chinese, ZERO typos):
- Upper-left negative space:
  - Line 1 (large ultra-bold pure white sans-serif with opening quote): `“{{LINE1}}`
  - Line 2 (solid vivid acid-lime #D4FF00 rectangular highlight block hugging ultra-bold jet-black #0A0B0C text, white closing quote outside): `{{LINE2}}` ”
  - Clean small warm-gray subtitle beneath: `{{SUBTITLE}}`
- One clean hand-drawn white curved chalk arrow pointing gracefully from the text toward the subject, with small casual handwritten note `{{HAND_NOTE}}`.
- Full-bleed photography, zero borders, keep bottom-right corner clean.
```

---

### 原型 3 · `split-5050`（50/50 强反差前后对比）
- **适用题材**：AI 改写去 AI 味、工作流提效对比、手机直出 vs 电影级、旧方案 vs 新方案。
- **核心视觉手法**：垂直中线 50/50 切分画面（可切同人左右对比，或左暗淡/凌乱痛点 vs 右明亮/高级结果）；跨越中缝底部放置 1 行超粗高对比大字（前半白字 + 后半酸橙绿字）。
- **Prompt 模板**：
```text
Generate a {{RATIO_DESC}} Higgsfield-style "50/50 Transformation Split" viral cover based on {{REF_IMAGE_PATH}}.

{{PORTRAIT_BEAUTIFICATION_BLOCK}}

SPLIT COMPOSITION:
- Clean crisp vertical 50/50 split down the exact center of the frame.
- Left half ("BEFORE"): {{LEFT_SCENE, e.g., flat cool-green fluorescent lighting, cluttered messy desk, tired frustrated expression}}.
- Right half ("AFTER"): {{RIGHT_SCENE, e.g., warm golden cinematic studio lighting, sleek minimal setup, relaxed confident smile}}.
- Bottom-center spanning across the split seam (85% width, instant 0.5s phone readability): bold white sans-serif `{{LINE1_WHITE}}` followed by vivid acid-lime (#CCFF00) `{{LINE1_LIME}}`.
- Zero borders, zero clutter, keep bottom-right corner clear.
```

---

### 原型 4 · `white-studio-proof`（浅灰/白底实证流 × 过程小图与弯箭头）
- **适用题材**：1 小时做出完整产品、一人公司工具栈、从 0 到 10 万实操复盘、商单成品展示。
- **核心视觉手法**：极干净浅灰白影棚底（`#F2F3F5`），人物居右微笑手持实物/成品或指向左侧；左侧放置 1–2 张带微圆角阴影的过程截图/增长曲线小卡片 + 极简手绘黑弯箭头指向成品；顶部超大深黑/墨绿紧凑无衬线主标题。
- **Prompt 模板**：
```text
Generate a {{RATIO_DESC}} Higgsfield-style "White-Studio Proof" editorial viral cover based on {{REF_IMAGE_PATH}} (and product/UI asset {{ASSET_PATH}}).

{{PORTRAIT_BEAUTIFICATION_BLOCK}}

COMPOSITION:
- Clean bright light-gray architectural studio backdrop (#F2F3F5) with soft natural directional daylight.
- Subject on the right half smiling naturally while holding/presenting {{PRODUCT_OR_RESULT}}.
- Upper-left ultra-bold condensed dark charcoal (#111418) headline: `{{LINE1}}` with single key number/word in sharp accent green or dark ink.
- Lower-left clean floating proof visual (1–2 crisp rounded inset thumbnails or minimal growth-chart card) connected to the subject's product by a sleek minimalist hand-drawn dark curved arrow.
- Zero messy slide clutter, razor-sharp edges, full-bleed framing.
```

---

### 原型 5 · `cinematic-spectacle`（电影级奇观/剧集感大片）
- **适用题材**：重磅新模型/新工具首发、AI 视频/短片演示、强脑洞选题、B站 4:3 与 YouTube 16:9 主图。
- **核心视觉手法**：35mm 电影胶片广角强冲击一镜（超现实反差或史诗光影），左下角放置 **标志性酸橙绿竖条（`#D4FF00`）+ 超粗纯白无衬线大字（1–2 行）**，右上角可选极简细框微标签（如 `实测` / `深度` / `NEW`），右下角留空避开时长角标。
- **Prompt 模板**：
```text
Generate a {{RATIO_DESC}} Higgsfield-style "Cinematic 35mm Spectacle" viral thumbnail based on {{REF_IMAGE_PATH}}.

{{PORTRAIT_BEAUTIFICATION_BLOCK}}

CINEMATIC SCENE:
- Full-bleed 35mm anamorphic film photography, dramatic natural golden-hour or moody volumetric lighting, authentic lens flare and subtle film grain.
- Visual spectacle: {{SPECTACLE_DESC, e.g., candid stunned or excited close-up amidst an unexpected high-contrast real-world AI spectacle}}.
- Lower-left typography anchor: one thick vertical vivid acid-lime (#D4FF00) accent bar immediately to the left of stacked ultra-bold pure white condensed sans-serif title `{{LINE1}}` / `{{LINE2}}`.
- Optional tiny crisp translucent pill in top-right corner (`{{BADGE_TEXT}}`); keep bottom-right corner completely clean for platform duration badges.
```

---

## 四、五平台尺寸与安全区速查

| 比例代号 | 文件名 | 尺寸 | 平台 | 关键安全区 |
|---|---|---|---|---|
| `3x4` | `cover_3x4.png` | `1080 × 1440` | 小红书 | 信息饱满、四周留白 ≥ 48px，双列缩略图 0.5 秒可读 |
| `9x16` | `cover_9x16.png` | `1080 × 1920` | 抖音 / 快手 | 所有文字与主体核心锁在正中 `y = 240..1680px`（上下各留 240px 纯背景延展），防主页 3:4 裁切与单列底部 UI 遮挡 |
| `6x7` | `cover_6x7.png` | `1080 × 1260` | 微信视频号 | 6:7 紧凑原生构图，核心居中偏上，兼顾朋友圈/群圆角卡片 |
| `4x3` | `cover_4x3.png` | `1200 × 900` | B站 | 原生横版重排（左文右人），核心锁居中 `16:9` 安全区（上下各留 ≥ 112px 出血，左右留 ≥ 60px），避开右下角时长标 |
| `16x9` | `cover_16x9.png` | `1280 × 720` | YouTube / 博客 | 16:9 原生横版，左下或左上大字，右下角严格留空避开时长角标 |
