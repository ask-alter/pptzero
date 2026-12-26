# -*- coding: utf-8 -*-
"""图像预处理：按目标尺寸封面裁剪 + 压暗/模糊/圆角，带磁盘缓存。

要点（都吃过亏）：
1. **必须按最终物理尺寸裁**（英寸 × DPI），插进 PPT 时不再缩放——
   否则同一张图被 PowerPoint 拉伸，糊且文件大。
2. **输出一律 JPEG（q=88）**，只有需要透明圆角时才用 PNG。
   上次全用 PNG，74 页 85 个图位做出 100+ MB；改 JPEG 后 33 MB。
3. **缓存键含全部参数**，改参数自动重算；同一张图复用到多页只存一份。

配置：
    export IHP_PROC=<缓存目录>        # 必填（或先调用 prep.configure）；未配置则报错，绝不写入 Skill 目录
    export IHP_DPI=150               # 默认 150，够 2K 屏放映
"""
import hashlib, os
from PIL import Image, ImageFilter

try:                       # 作为 image_heavy 包导入
    from . import imgops as IO
except ImportError:        # 作为独立脚本/python prep.py 直接运行
    import imgops as IO

# 未配置时留空：缓存目录属于调用方项目，绝不默认写进 Skill 包目录
PROC = os.environ.get("IHP_PROC", "")
DPI = int(os.environ.get("IHP_DPI", "150"))


def configure(proc=None, dpi=None):
    global PROC, DPI
    if proc:
        PROC = proc
    if dpi:
        DPI = int(dpi)


def prep(src, w_in, h_in, scrim=None, strength=0.72, blur=0, round_in=0,
         anchor=(0.5, 0.42), bright=1.0, sat=1.0, contrast=1.0,
         color=(6, 7, 10), start=0.42, quality=88, bg_flat=None, alpha_bg=None):
    """返回处理后的图片路径（同参数命中缓存直接复用）

    round_in  >0 且 bg_flat 给了颜色 -> 圆角烤进底色存 JPEG（体积小得多）
    round_in  >0 且 bg_flat is None -> 圆角存 PNG（带 alpha，用于叠在照片上）
    """
    if not PROC:
        raise RuntimeError(
            "image_heavy.prep 输出目录未配置。先调用 prep.configure(proc=<项目缓存目录>) "
            "或设置环境变量 IHP_PROC。缓存属于调用方项目，不写入 Skill 包目录。"
        )
    tw, th = int(w_in * DPI), int(h_in * DPI)
    # 缓存键必须用绝对路径：只用 basename 时，不同目录的同名文件（0001.jpg
    # 这类批量下载名极常见）会命中同一缓存，静默插错图且看不出异常。
    key = "|".join(map(str, [os.path.abspath(src), tw, th, scrim, strength,
                             blur, round_in, anchor, bright, sat, contrast,
                             color, start, quality, bg_flat, alpha_bg]))
    h = hashlib.md5(key.encode()).hexdigest()[:10]
    alpha_png = bool(round_in) and bg_flat is None
    ext = "png" if alpha_png else "jpg"
    out = os.path.join(PROC, f"{h}.{ext}")
    if os.path.exists(out):
        return out
    os.makedirs(PROC, exist_ok=True)
    try:
        raw = Image.open(src)
        # Composite alpha over an explicit background instead of dropping alpha
        # (dropping alpha turned transparent (255,0,0,0) pixels into solid red).
        if raw.mode in ("RGBA", "LA") or (raw.mode == "P" and "transparency" in raw.info):
            rgba = raw.convert("RGBA")
            abg = alpha_bg if alpha_bg is not None else (bg_flat if isinstance(bg_flat, (tuple, list)) else (255, 255, 255))
            base = Image.new("RGBA", rgba.size, tuple(abg[:3]) + (255,))
            base.alpha_composite(rgba)
            im = base.convert("RGB")
        else:
            im = raw.convert("RGB")
    except Exception:
        im = Image.new("RGB", (tw, th), (10, 11, 15))
    im = IO.cover(im, tw, th, anchor)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    if contrast != 1.0 or sat != 1.0 or bright != 1.0:
        im = IO.boost(im, contrast, sat, bright)
    if scrim:
        im = IO.scrim(im, scrim, strength, color, start)
    if round_in and bg_flat is None:
        im = IO.rounded(im.convert("RGBA"), int(round_in * DPI))
        im.convert("RGBA").save(out, optimize=True)
    elif round_in:
        im = IO.rounded_flat(im, int(round_in * DPI), bg_flat)
        im.convert("RGB").save(out, quality=quality, optimize=True)
    else:
        im.convert("RGB").save(out, quality=quality, optimize=True)
    return out
