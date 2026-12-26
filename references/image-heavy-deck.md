> 与 [`image-searcher.md`](./image-searcher.md) 是**互斥关系**：那条路走开放许可图库，本文件走用户自采素材。二者不叠加，按 §0 选一条。
> 与 [`image-base.md`](./image-base.md) 共用图像处理框架；版式约束仍受 [`shared-standards-core.md`](./shared-standards-core.md) 管辖。

# Image-Heavy Deck Lane

**Role definition for the photo-dense deck path**: 当路由 §3 选中实拍相册时——用 python-pptx 按物理尺寸直接摆图位，**不经 SVG 管线**。

**Trigger**：优先执行 [路由 §3](../workflows/routing.md) 的编辑、模板和学术证据判定，再同时检查三项条件。
1. 页数 ≥ 30，或图位（picture placeholder）≥ 40；
2. 主体内容是真实照片，不能由 AI 生图替代（涉及真实人物/事件/器物）；
3. 图源可由用户提供、或可从公开站点批量采集并逐张核对。

任一条不满足 → 回到 [`generate-pptx.md`](../workflows/generate-pptx.md) 或 [`image-searcher.md`](./image-searcher.md)，本文件不适用。

> 来源：2026-10-26 FaZe Clan CS 分部 74 页 deck 实战（1865 张采集 → 654 张候选 → 85 个图位）。下文每个数字都是实测值，不是估计。

---

## 0. 与 SVG 管线的边界（先读这一节）

pptzero 的主链路是 **手写 SVG → `svg_to_pptx.py` → PPTX**，它的质量门、批处理闸、版式闸都挂在 SVG 上。本旁路**整条绕过**它们：

| 维度 | 主链路（SVG） | 本旁路（python-pptx） |
|---|---|---|
| 版式载体 | SVG 页面 | python-pptx 形状与图片框 |
| 质量门 | `svg_quality_checker.py` 等 | 导出图片、检查文字边界并复核 |
| 适合 | 图文混排、图表、可编辑性优先 | 大图满铺、图位密度高、裁切精度要求高 |
| 不适合 | 40+ 图位的巨型图墙（SVG 手写成本爆炸） | 需要逐字可编辑、需要模板复用 |

**铁律**：同一份 deck 不许两条链路混用。选了本旁路，就不要再加载 SVG 侧的执行器与检查器；反过来，已在 SVG 管线中的项目不要中途改道。

`deck.py` 提供的设计令牌与版式基元（背景、卡片、标签、页码、中文字体双轴）与主链路的设计语言保持一致，视觉上不冲突——冲突的只是构建方式。

### 可选配色：`academic-light`

本旁路默认仍为深色照片墙主题（电竞/活动照片风格）。若确需在本旁路内做浅色页面，必须在导入 `deck.py` **之前**设置环境变量：

```sh
export IHP_THEME=academic-light   # Windows 环境请在设置该环境变量后再运行 builder 脚本
python your_builder.py
```

6.7.6 起，`academic-light` 不仅切换色板，还同步修正了以下渲染行为（均有 PowerPoint 实渲回归测试）：

- **背景与卡片可区分**：`BG=FFFFFF`、`CARD=F4F6F9`，默认不带边框的 `rect(fill=CARD)` 在白底上可见（旧版 CARD 与 BG 同为 FFFFFF，卡片整块隐形）。
- **文字对比度达标**：`GOLD` 改为 `A6521D`、`ICE` 改为 `1D5C8F`、`DIM` 改为 `5C697A`，白字配深强调色、`DIM` 文字在白底上均满足 WCAG AA（≥4.5:1）。
- **字体无衬线化**：`F_EN`/`F_M` 由深色主题的 `Impact`/`Consolas` 切为 `Arial`，更适合浅色清爽页面；`kicker` 中文仍走 `微软雅黑`（ea 轴）。
- **胶囊标签 `tag()` 修复**：按中英文全/半角宽度估算宽度、左右等内边距、垂直居中且**单行不折行**（旧版中文 4 字标签会折两行掉到胶囊外）；`tc` 默认 `None` 时自动选白字或深色字使对比度最高（也修复了深色主题下 `GOLD`/`ICE` 白字对比度仅 1.8/1.6 的问题）。
- **页码 `page_num()` 修复**：现在真正使用传入的 `color` 参数，并在传入 `total` 时显示 `NN / TT`（旧版忽略这两个参数）。
- **图片 `pic()` 不拉伸**：默认保持原图纵横比在框内居中；传 `round_px` 时按目标框 cover 裁剪并预烘焙透明圆角 PNG（旧版直接拉伸变形且忽略 `round_px`）。
- **RGBA 预处理 `prep()` 修复**：透明像素先合成到背景色（`alpha_bg` 或 `bg_flat` 或默认白色）再转 JPEG，不再因丢 alpha 通道变成实心红/黑色块。

**边界提醒**：这只是本照片旁路的浅色配色与基元修正，不改变 §0 的触发条件，也不把电竞旁路变成完整学术模板；正式的学术会议、国自然预演或博士答辩默认优先走主 SVG 路线 + `academic-research` Style（含原生公式、原生图表/表格和质量门）。

## 1. 版权与署名边界（比 license tier 更严）

主链路 `image-searcher.md` 的三档许可制度**不适用于本旁路**。本旁路的图源通常是：

- 用户直接提供的图片；
- 赛事/媒体/社交平台的公开图片（**版权归原权利人，非开放许可**）；
- 视频封面与专栏配图（含平台与 UP 主权益）。

因此：

1. **不得**把本旁路的素材登记成 `image_sources.json` 里的 `no-attribution` 或 `attribution-required` 档——那套枚举不描述这类素材。
2. 每张图必须在交付物里保留来源线索：图注写来源类型（如「赛事官方图，B 站专栏配图」），或在 `image_sources.json` 里以 `manual` 档记录 `source_url`。
3. **认不准的人脸绝不标人名**。缩略图认脸是本流程最容易出错的一步（见 §5 坑表第一条）。宁可写「现场图，来源：XXX」，不要写错名字。
4. 商用或公开发布前，署名与授权需由用户确认；技能只负责把来源记清楚，不代替授权判断。

---

## 2. 成本结构（决定后面所有取舍）

**结论：机器时间可忽略，成本几乎全在「看图次数 × 上下文长度」。**

| 事实 | 实测值 | 含义 |
|---|---|---|
| 74 页 / 85 图位 的 python-pptx 保存耗时 | **1.1 秒** | 重建本身不贵，贵的是重建后导出+看图验证 |
| 视频封面通道采集效率 | **40 张 / 19 秒 / 关键词** | 素材采集不是瓶颈 |
| 一份 605 行标题清单打进对话 | **40 KB ≈ 13k token，且此后每轮都背着** | 这才是长会话变贵的主因 |

token 只跟**整张图的像素面积**成正比（≈ `W×H/750`），跟一张联系表里塞了几张图无关。所以联系表**越密越便宜**——反直觉但最有用：

| 模式 | 张数/表 | 单格 | 表尺寸 | 整表 token | **每张素材分摊** |
|---|---|---|---|---|---|
| `scan` | 96 | 150×110 | 1800×880 | ~2100 | **22 tok** |
| `mid` | 48 | 230×160 | 1840×960 | ~2400 | **49 tok** |
| `inspect` | 24 | 300×210 | 1800×840 | ~2000 | **84 tok** |
| 反面做法 | 48 | 300×210 | 2400×1260 | ~4000 | 84 tok，且容易下标错位 |

实测 150×110 的格子**足够分辨**：捧杯 / 人物特写 / 纯文字封面 / 比分板 / 黑图废图。
**但不足够认脸。** 这就是 §4 分两轮看图的由来。

---

## 3. 预算确认（开工前只问一次）

问清 4 件事，中途改需求的代价是整份重建 + 重新导出 + 重新看图：

1. 页数区间；
2. 图位密度（每页几图 / 多少满铺页）；
3. 是否要讲稿；
4. 生图张数上限（本旁路通常为 0，纯真实照片）。

---

## 4. 五阶段流水线

### 阶段 1 — 取素材（交给 `bili-media-harvest` 技能）

**本旁路不做采集。** 图源连通性、通道选择、接口封禁判定这些会随时间变化的知识，
全部维护在 `bili-media-harvest` 技能里；本技能只消费它产出的
`<rawdir>/manifest.json` + 图片文件。**不要在 ppt-master 内重写采集逻辑** ——
那样同一份平台知识会有两个真相，且随官方更新丢失。

| 素材来源 | 走哪条路 |
|---|---|
| 用户直接提供（本地目录 / 压缩包 / 网盘） | 直接用；最好顺手写一份 `manifest.json` 记来源 |
| B 站专栏图、视频封面（赛事、选手、现场） | 调 `bili-media-harvest` 技能，完成后回到本文件阶段 2 |
| 开放许可图库（CC0 / CC-BY） | 主链路 [`image-searcher.md`](./image-searcher.md)，本旁路不用 |

**输入契约**（本旁路唯一要求）：

- `<rawdir>/` 下有一批图片文件（jpg/png/webp/bmp）；
- 可选 `<rawdir>/manifest.json`，每条含 `file` / `tag` / `title`；
- 没有 manifest 也能跑，`triage.py` 会退化为按文件名过滤——能用，但精度低得多。

素材凑不齐就改版式，别硬编：缺人像就换成现场图或数据页，缺某场赛事就跳过那一节。
**宁缺一张，不编一张。**

### 阶段 2 — 聚合筛选（唯一允许产生大输出的地方是文件）

```bash
# stdout 只出 3~5 行统计；清单落文件
python "${SKILL_DIR}/scripts/image_heavy/triage.py" <rawdir> \
  --exclude "车展|画师|皮肤|英雄联盟|手游" \
  --include "FaZe|karrigan|Major|上海|安特卫普" \
  --out lists/keep.txt
```

**不要 `cat` 清单、不要 `print` 全表。** 需要看具体行时用窗口：

```bash
python "${SKILL_DIR}/scripts/image_heavy/triage.py" <rawdir> --slice 300:340   # 只看 40 行
python "${SKILL_DIR}/scripts/image_heavy/triage.py" <rawdir> --sources 12      # 定位噪声来源
```

`--sources` 自动选口径：标题大量重复 → 按文章聚（专栏图）；基本唯一 → 按关键词聚（视频封面）。

### 阶段 3 — 两轮看图（本流程的核心）

| 轮次 | 目的 | 命令 | 判断粒度 |
|---|---|---|---|
| **A. scan** | 杀噪声、分类 | `contact.py keep.txt sheets/a --mode scan` | 能看出「是人是景是字」即可 |
| **B. inspect** | 认人、判断能否上大图位 | 对幸存者 `--mode inspect` | 必须看清脸、裁切、画质 |

**铁律：绝不能用 scan 的缩略图认定「这是谁」。** 实战中靠缩略图认人认错两次，最后只能把图注改成「B 站专栏配图」兜底。
好消息：scan 一轮能砍掉 70~80%（黑图、比分板、纯文字封面、无关游戏截图）。

### 阶段 4 — 装机（键必须是语义名，不能是序号）

```bash
python "${SKILL_DIR}/scripts/image_heavy/picks.py" add picks.json sheets/a_index.json "#312" hero_trophy
python "${SKILL_DIR}/scripts/image_heavy/picks.py" ls    picks.json   # 核对键名拼写
python "${SKILL_DIR}/scripts/image_heavy/picks.py" check picks.json   # 确认文件都在
```

版面代码里用 `picks.get(PICKS, "hero_trophy")`——**键名拼错会抛错并给出最相近的键**。
反面做法：用 `K:527` 这种「来源:序号」当键，写错不报错、静默插错图，自查才发现 → 重建 → 重导出 → 重看图，一次返工 ≈ 10 次工具调用。

### 阶段 5 — 先 3 张样板页，再全量，最后定点自查

```bash
# ① 只出封面 / 章节页 / 内容页 3 张，确认视觉方向（新版按 --dpi 和原幻灯片比例计算像素）
python "${SKILL_DIR}/scripts/export_pptx_png.py" out.pptx preview --only 1,4,6 --dpi 96
# 兼容旧入口：scripts/image_heavy/export_png.py 已改为委托上面的共享脚本，同样支持 --only/--dpi 和真实退出码
```

Windows 交付前用 `python "${SKILL_DIR}/scripts/export_pptx_png.py" 稿件.pptx 检查目录 --backend powerpoint --check-text --json` 检查全稿。退出码 5 表示发现文本超框或超出页面，按页码和对象名修复后重新导出。旋转文字、组合、母版和表格须看渲染图。

无 PowerPoint/pywin32 但有 LibreOffice 的环境，可加 `--backend pdf`（走 `soffice --headless` 转 PDF + PyMuPDF 出 PNG）；无 PowerPoint 时也可手工 `soffice --headless --convert-to pdf` 后自行转图。越界页码会导致非零退出码（2）并在 stderr 列出缺失页号，不再虚报“已导出全部”。

---

## 5. 图像预处理（两个体积陷阱）

```python
import sys; sys.path.insert(0, SKILL_DIR + "/scripts")
from image_heavy import prep

prep.configure(proc="images/proc", dpi=150)   # 缓存落在项目内，绝不落 Skill 包目录
prep.prep(src, 7.4, 4.2, scrim="bottom", strength=0.7, anchor=(0.5, 0.3))
prep.prep(src, 2.0, 2.0, round_in=0.08, bg_flat=(8, 10, 14))   # 圆角烤底色
```

1. **一律 JPEG（q=88）**。全用 PNG 时 74 页 85 图位 > 100 MB；换 JPEG 后 33 MB。
2. **圆角不要用 alpha PNG**。页面底色已知时用 `bg_flat=` 把圆角烤进底色再存 JPEG：
   实测 300×300 缩略图 **125 KB → 25 KB（省 79%）**，一面墙 40 张省 4 MB 以上。
   只有要叠在照片上、底色未知时，才用 alpha PNG。

---

## 6. 坑表（全部实战踩过）

| 症状 | 根因 | 处理 |
|---|---|---|
| 图注写错人 | 靠缩略图认脸 | 认人必须 `--mode inspect`；认不准就写来源，不编人名 |
| 联系表序号对不上清单行号 | 小图/重复图被过滤，序号整体前移 | 永远用 `*_index.json` 回查；`_skipped.json` 记录被剔除项 |
| 改了 picks 但 deck 没变 | 键名拼错，静默取到默认图 | `picks.get()` 会抛错；改完先 `picks.py check` |
| 不同目录的同名图串了 | 缓存键只用 basename | 已修：`prep` 缓存键改用绝对路径 |
| 运行时缓存写进 Skill 包 | `prep.PROC` 默认值取了 cwd | 已修：未 `configure()` 时直接报错 |
| 采集空跑一小时只有 20 张 | 用了被封的 `/x/article/view`，还在按限流退避 | 改走搜索接口 `image_urls`；`-352` 是封禁，别重试 |
| 关键词拉进同形异义噪声 | `faze` 也会命中 SAT 词汇视频 | `--include` 收紧 + inspect 轮兜底 |
| 全量做完又返工 3~4 次 | 没有样板页确认 | 先出 3 张样板页；改动只导 `--only` |
| 后期每轮都变贵 | 大清单/长脚本进上下文 | 清单落文件，stdout 只给计数，用 `--slice` 回读 |

---

## 7. 脚本速查

模块位于 `${SKILL_DIR}/scripts/image_heavy/`。带 CLI 的脚本（`triage`、`contact`、`picks`、`export_png`）可直接 `python <脚本>` 运行；**纯库模块**（`deck`、`prep`、`imgops`）只通过 `from image_heavy import <模块>` 调用，直接执行它们或传 `--help` 只会正常退出 0 而无输出（库模块无 CLI main，这是设计行为）。

| 脚本 | 作用 | 关键点 |
|---|---|---|
| `triage.py` | 按标题过滤 + 聚合统计 | `--out` / `--slice` / `--sources` |
| `contact.py` | 联系表 + 索引 | `--mode scan/mid/inspect`，必出 `_index.json` |
| `picks.py` | 序号→路径→语义键 | 拼错报错并给建议 |
| `prep.py` | 按物理尺寸预处理 | 缓存、JPEG、`bg_flat` 圆角；须先 `configure()` |
| `imgops.py` | cover / scrim / rounded / boost | `rounded_flat()` 烤底 |
| `deck.py` | 渲染内核（设计令牌 + 版式基元） | 中文字体双轴、`rPr` 合法顺序 |
| `export_png.py` | 导出幻灯片图片（委托 `scripts/export_pptx_png.py`） | `--only` 定点导出，真实页数与退出码 |
| `../export_pptx_png.py` | 共享 PPTX→PNG 导出 | `--dpi`、`--only 1,3-5`、`--backend auto/powerpoint/pdf` |

依赖：`triage`/`contact`/`picks`/`imgops` 只需 Pillow；`prep` 需 Pillow（`deck` 额外需要 python-pptx，圆角/等比处理用 Pillow）；PowerPoint COM 导出（`export_png` 或 `export_pptx_png.py --backend powerpoint`）需本机 PowerPoint + `pywin32`，`pdf` 后端需 LibreOffice + PyMuPDF。B 站采集脚本不在本包内，统一由 `bili-media-harvest` 技能提供。

---

## 8. 验收清单

- [ ] `picks.py check` 零缺失
- [ ] 全篇图注没有编造的人名/赛事名；不确定的一律写来源（§1.3）
- [ ] 无纯色块、无黑图、无重复图（`contact.py` 默认按 md5 去重）
- [ ] 大图位的人脸没被裁掉（`anchor` 上移到 0.2~0.3）
- [ ] 封面/章节页文字对比度足够（`scrim strength ≥ 0.86`）
- [ ] 体积 < 40 MB / 80 页量级
- [ ] 交付说明里列出生图张数（本旁路通常 0）与未满足项
