---
description: Verified provenance and authority boundaries for the v4 academic corpus and NSFC current-year rules.
---

# Academic Source Registry — v4 (checked 2026-12-25)

## 1. Authority order

1. Current application-year official sponsor notices, the live grant system form,
   institutional templates, venue/ethics rules and the user's verified facts.
2. Publicly inspectable real decks: descriptive evidence of what practitioners did.
3. Design recommendations in this skill: reasoned defaults, not official rules.

**Public accessibility ≠ open licence.** In the 410 core files, only **33**
carry a verified explicit open licence; the other **377** are
publicly accessible with no explicit licence or `NO_LICENSE` (GitHub repos without
a LICENSE default to all rights reserved). **Raw third-party PPT/PDF files are NOT
redistributed in this package.** We ship source URLs, SHA-256, licence tiers,
derived aggregate statistics and short attributed evidence notes.

## 2. Official NSFC sources verified for rules (2026 baseline + 2027 rollover warning)

Always fetch the current year's official page before stating formal submission rules:

- [关于2026年度国家自然科学基金项目申请与结题等有关事项的通告](https://www.nsfc.gov.cn/p1/3381/2824/99667.html)
  （国科金发计〔2026〕2号，日期 **2026-01-14**，页面发布日期已直接抓取核验）。核验要点：
  - 集中接收期 **2026年3月1日开始、3月20日16时截止**；1月15日以后登录系统；
  - 青年科学基金项目 **（A、B、C类）** 与试点青年学生基础研究项目包干制、**申请时无需编制预算**；
    其余类型预算制（目标相关性、政策相符性、经济合理性；合作研究转拨双方分别编预算）；
  - 面上/青年 C 研究属性（自由探索类 vs 目标导向类基础研究）分类评审；研究期限系统生成不可改；
    面上/青年 C 申请书结构 2026 年调整，须用系统最新版；
  - 代表作如实列全部作者并注明本人贡献，不得虚假标注第一/通讯作者；
  - **不得使用由生成式人工智能直接生成的申请书、项目进展报告或结题/成果报告，不得使用未经核实的生成内容**；
    借助 AI 跟踪动态/整理文献须人工核实、对内容负责、全面如实声明使用情况并按《人工智能生成合成内容标识办法》等标识。
- 《2026年度国家自然科学基金项目指南·申请规定》（15 页官方 PDF，已下载核读首页与正文）：
  [官方 PDF 链接](https://www.nsfc.gov.cn/u/cms/www/202601/190844586k0w.pdf)。
  明确“**申请书应当由申请人本人撰写**”、包干制无须编制预算、限项与科研诚信条款。
  另有镜像链接 `https://www.nsfc.gov.cn/u/cms/www/202601/161125020ts3.pdf`（同为 2026 申请规定）。
- [关注！！！2026年申请书改版](https://www.nsfc.gov.cn/p1/3381/2821/99242.html) — NSFC 官网 2026
  “申请书瘦身提质”专题：面上与青年 C 正文改为 **立项依据、研究内容、研究基础** 三部分，研究内容
  不再预设固定提纲，正文原则上不超过 **30 页**（反对套路化/八股文）。注：直接脚本裸请求可能遇 WAF
  拦截（403），内容与官方通告第(二)6条一致，可正常浏览器访问或检索核验。
- [如何填报项目申请书（项目申请人、负责人使用手册）](https://grants.nsfc.gov.cn/egrantres/handbook/tianbaoxiangmushenqingshu_fzr.pdf)
  （14 页官方系统手册；系统弹窗亦提示“申请书应当由申请人本人撰写”）。
- **2027 年度时间窗口证据（2026-12-25 实测）**：NSFC 2026 通告写明《指南》拟于 1 月中旬公布；
  2027 年度部分国际合作指南已发布（如 [NSFC–波兰 NCN 2027 合作指南，2026-12-15](https://www.nsfc.gov.cn/p1/3381/2824/147575.html)、
  [NSFC–UKRI 2027 合作指南，2026-12-17](https://www.nsfc.gov.cn/p1/3381/2824/147745.html)），但截至 2026-12-25
  集中接收 2027 年度申请的总通告/总体指南尚未发布，部分高校 2027 前期通知亦注明“指南待发布，暂按 2026 指南撰写”。

## 3. Chinese NSFC public lecture decks in corpus (18 slide files + 1 auxiliary manual)

Per-file URLs and SHA-256 are in `academic-corpus-catalog.csv` (filter `group` = `nsfc_experience`
or `nsfc_policy_training`; official manual `prior-0179` is auxiliary `nsfc_official_manual`).

**Eight experience/method lectures (`nsfc_experience`, verified by title/filename/manual review)**
- 北大公卫 2020-12-09 交流会（学校页面注明经讲者同意分享幻灯片）：
  [活动页](https://sph.pku.edu.cn/info/1014/5429.htm) — 陈大方（11 pp）与王斌（40 pp）。
- 北师大互联网教育智能技术及应用国家工程研究中心 F0701 研讨会公开附件直链（已从页面直接抓取 PDF 核读）：
  [高明 NSFC 基金申请经验交流页面](https://cit.bnu.edu.cn/syscg/67682.html)
  （PDF 直链 `https://cit.bnu.edu.cn/docs/2019-01/20190128190257738988.pdf`，20 pp），
  [陈鹏鹤 青年项目选题讨论来源页](https://cit.bnu.edu.cn/syscg/67956.html)（12 pp），
  [黄昌勤 申报体会页面](https://cit.bnu.edu.cn/syscg/67638.html)
  （PDF 直链 `https://cit.bnu.edu.cn/docs/2019-01/20190126193753668472.pdf`，55 pp）。
  注：这三份课件首页共用模板标题“人工智能与教育”，故旧自动规则容易漏判，已人工核正。
- 清华大学电子工程系戴凌龙公开文件：
  [How to write a good project proposal / 申请心得 PDF](https://oa.ee.tsinghua.edu.cn/dailinglong/resources/ppt/How%20to%20right%20a%20good%20project%20proposal.pdf)（16 pp）。
- 东南大学公开经验材料：傅大伟 20 pp native PPTX（种子文件）、倪振华 11 pp PDF（种子文件），精确 URL 见目录。

**Ten policy/training decks (`nsfc_policy_training`, historical — do not cite their policy as current)**
- 东南大学 2025 培训材料（122 pp PDF，直链直接可下）：
  `https://kjc.seu.edu.cn/_upload/article/files/b2/96/c24d2a344cff9a49cd1d4d4b4b01/6b4b8f75-45e2-4098-8ee7-c5f26a839ed9.pdf`。
- 同济大学科研管理部 [2025 年申请注意事项](https://see.tongji.edu.cn/dxxyx20260922/guojiazirankexuejijinxiangmu2025nianshenqingzhuyishixiang.pdf)（33 pp）。
- 中科院微电子所 [2021 申请布置会](http://ic.cas.cn/kjcnw/xmgl/xmgl1/202101/P020210121365788118047.pdf)（35 pp）。
- 其余来自高校/科研院所公开种子库（2006 海南联络网、2011 浙大、2015 东南、2016 浙大、2018 中国农大、2019 中科院广州地化所、中科大政策说明），逐份 URL 见目录。

**Provenance boundaries for NSFC**
- 部分高校博达 CMS 附件（如 `kyc.tynu.edu.cn` 等 18 个 `download.jsp` 链接）返回图形验证码页。
  采集器**未绕过验证码**并直接放弃这些下载，以免把验证页 HTML 当 PDF 或绕过访问控制。
- **未核实到任何公开的真实国自然会评/现场答辩原件**。商业模板站（1ppt、人人文库“稻壳”模板等）
  和国自然 LaTeX **正文申请书模板**（如 `andy123t/nsfc-latex` 竖版 PDF）均被明确排除。
- 国际基金 pitch（NSF/ERC/grant pitch，2 份非中文或非 NSFC 文件）单列 `grant_pitch_intl` 辅助桶，绝不混入国自然统计。

## 4. Large-scale academic conference and doctoral defense sources

- **USENIX 官方会议 slides（公开 PDF）**：抓取 ATC 23/24/25、OSDI 23/24/25、NSDI 24/25、Security 24/25 技术议程页
  （如 `https://www.usenix.org/conference/atc25/technical-sessions`），从报告页提取官方 slides PDF 链接，共下载 246 份。
  为防单一会场主导统计，最终保留施加每届最多 20 份的上限（86 份候选仅因该独立性上限被限额排除，非质量问题）。
  USENIX slides 版权归 USENIX/作者，无统一开放许可证，故不分发原文件。
- **GitHub（两波搜索 + codeload 归档扫描）**：第一波 48 条检索式（会议/答辩/NSFC）+ 第二波 17 条宽词检索式
  （避免 `博士答辩 PPT` 多词 AND 过窄问题）。归档下载用 `codeload.github.com`（不占 REST core 配额），
  仅抽取文件名含 slides/talk/defense/main/答辩/汇报 等线索或非模板 `.pptx`，跳过 `figures/`/`logos/` 目录、
  模板仓库与生成工具仓库；最终施加每仓库≤2、每账号≤3 的独立性上限。许可证从 GitHub API `license.spdx_id` 记录，
  `NO_LICENSE` 不算开放许可。语料包括 `0phoff/phd-defense`、`breezedeus/thesis_CF_at_Netflix_Prize`、
  `zhangxh-math/phd-thesis-defense` 等真实答辩源。
- **OSF 实时 API**：通过 `https://api.osf.io/v2/nodes/?filter[title][icontains]=...` 与实时文件列表/许可证关系获取，
  不信任旧目录缓存标题；处理了 250 个公开节点后因大量命中课堂练习/非目标讲座且下载缓慢而主动停止，统计以冻结的 1047 份快照为准（保证完全可复算）。
- **历史种子与 v3 复验**：本机前序目录已下载的 188 份唯一文件（含 v3 100 份保留集的种子、OSF、GitHub 和 NSFC 件）
  通过硬链接汇入候选池，与新增下载一起**重新运行同一提取器、去重和筛选**，避免了旧新统计口径不一致。
- **Zenodo**：存在一份 1500 条候选目录 CSV（含直链与许可证字段），但本机沙箱网络白名单对 `zenodo.org`
  代理返回 502（直连无 DNS），故未下载 Zenodo 文件、也未将其计入任何样本数。如实披露此边界，不虚报 Zenodo 覆盖。

## 5. Withdrawn claims

旧版“112/155/267 份”“结论标题占比”“官方固定 16–17 页答辩骨架”“国自然只有 A/B 类”或“A/B/C 也要做申请预算表”
等错误/过时说法均已撤回。`academic-corpus-calibration.md` 与 `academic-corpus-stats.json` 是历史样本数量口径，增量单列在 `academic-supplement.csv`。
