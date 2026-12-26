# -*- coding: utf-8 -*-
"""用 PowerPoint COM 把幻灯片导出为 PNG（兼容包装）。

内部委托给 `${SKILL_DIR}/scripts/export_pptx_png.py --backend powerpoint`，
修复了旧版 `--dpi` 被忽略、`--only` 硬编码 1600x900 拉伸比例、越界页码误报数量的问题。
"""
from __future__ import annotations
import runpy
import sys
from pathlib import Path

TARGET = Path(__file__).resolve().parent.parent / "export_pptx_png.py"


def main() -> int:
    # Ensure legacy default --dpi=96 is passed when caller omits --dpi, preserving fast preview size
    argv = list(sys.argv[1:])
    if not any(x == "--dpi" or x.startswith("--dpi=") for x in argv):
        argv.extend(["--dpi", "96"])
    sys.argv = [str(TARGET)] + argv
    try:
        runpy.run_path(str(TARGET), run_name="__main__")
    except SystemExit as e:
        return int(e.code or 0)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
