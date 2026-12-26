"""image_heavy — 图片密集型 PPT 的素材流水线与版式内核。

本包不走 pptzero 的 SVG 管线，是**旁路**：用 python-pptx 直接按物理尺寸
摆图位，适合 30 页以上、主体为真实照片的deck。选路规则见
`references/image-heavy-deck.md`。

为什么不做 eager import：各模块依赖不同。`triage`/`contact`/`picks`/`prep`/
`imgops` 只需要 Pillow；`deck` 需要 python-pptx（并可选 Pillow 做图片等比/圆角处理）；
`export_png` 需要 Windows PowerPoint（COM）与 pywin32。按需导入，缺依赖时只影响真正用到的那一个。

**素材采集不在本包内**：B 站专栏图与视频封面由 `bili-media-harvest` 技能负责，
本包只消费它产出的 `<rawdir>/manifest.json` 与图片文件。两边的分工见
`references/image-heavy-deck.md` §4。

用法（库）::

    import sys; sys.path.insert(0, SKILL_DIR + "/scripts")
    from image_heavy import prep, picks, triage
    prep.configure(proc="images/proc", dpi=150)

用法（命令行）::

    python "${SKILL_DIR}/scripts/image_heavy/triage.py" <rawdir> --out lists/keep.txt

跨脚本依赖只有一处：`prep` 需要 `imgops`，已在模块内做相对/绝对双路导入。
"""

__all__ = [
    "triage",
    "contact",
    "picks",
    "prep",
    "imgops",
    "deck",
    "export_png",
]
