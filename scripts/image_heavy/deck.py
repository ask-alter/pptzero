# -*- coding: utf-8 -*-
"""PPT 渲染内核：设计令牌、排版基元、中文字体处理。"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement

# ---------- 设计令牌 ----------
# 主题必须在函数默认参数绑定之前解析：set_run_font/para/kicker 等都以
# TEXT、RED、LINE 作为默认值。仅提供一个返回字典的 theme() 不会改变它们。
_DARK_THEME = {
    "BG": "080A0E", "BG2": "0D1017", "CARD": "141821", "CARD2": "1B202B",
    "RED": "FF1E3C", "RED_DEEP": "B01026", "GOLD": "E9B95B", "ICE": "57D9FF",
    "TEXT": "F2F4F8", "MUTED": "98A2B3", "DIM": "6B7484", "LINE": "232935",
}
_ACADEMIC_LIGHT_THEME = {
    # CARD differs from BG so default borderless cards stay visible on white slides;
    # GOLD/ICE/DIM adjusted so white tag text and DIM text meet WCAG AA (>=4.5:1).
    "BG": "FFFFFF", "BG2": "EAEFF5", "CARD": "F4F6F9", "CARD2": "EEF2F7",
    "RED": "1F4E79", "RED_DEEP": "163A5C", "GOLD": "A6521D", "ICE": "1D5C8F",
    "TEXT": "1C2530", "MUTED": "4A5666", "DIM": "5C697A", "LINE": "D6DEE8",
}


def theme():
    """Return the active palette. Set IHP_THEME=academic-light before import."""
    if os.environ.get("IHP_THEME", "").strip().lower() == "academic-light":
        return dict(_ACADEMIC_LIGHT_THEME)
    return dict(_DARK_THEME)


_ACTIVE_THEME = theme()
W, H = 13.333, 7.5                 # 16:9 英寸
BG        = _ACTIVE_THEME["BG"]
BG2       = _ACTIVE_THEME["BG2"]
CARD      = _ACTIVE_THEME["CARD"]
CARD2     = _ACTIVE_THEME["CARD2"]
RED       = _ACTIVE_THEME["RED"]
RED_DEEP  = _ACTIVE_THEME["RED_DEEP"]
GOLD      = _ACTIVE_THEME["GOLD"]
ICE       = _ACTIVE_THEME["ICE"]
TEXT      = _ACTIVE_THEME["TEXT"]
MUTED     = _ACTIVE_THEME["MUTED"]
DIM       = _ACTIVE_THEME["DIM"]
LINE      = _ACTIVE_THEME["LINE"]

_IS_ACADEMIC_LIGHT = os.environ.get("IHP_THEME", "").strip().lower() == "academic-light"

F_H   = "微软雅黑"      # 中文标题/正文
F_B   = "微软雅黑"
F_EN  = "Arial" if _IS_ACADEMIC_LIGHT else "Impact"     # 大号数字（学术浅色主题用无衬线）
F_M   = "Arial" if _IS_ACADEMIC_LIGHT else "Consolas"   # 数据/英文标记（学术浅色主题用无衬线）

MARGIN = 0.62


def rgb(s):
    return RGBColor.from_string(str(s).lstrip("#").upper())


# ---------- 字体 ----------
# rPr 子元素 canonical order 尾段，latin/ea/cs 必须排在其之前
_TAIL_TAGS = ("a:sym", "a:hlinkClick", "a:hlinkMouseOver", "a:rtl", "a:extLst")


def _place(parent, el):
    tail = tuple(qn(t) for t in _TAIL_TAGS)
    idx = None
    for i, ch in enumerate(parent):
        if ch.tag in tail:
            idx = i
            break
    if idx is None:
        parent.append(el)
    else:
        parent.insert(idx, el)


def set_run_font(run, latin=F_B, ea=F_H, size=14, bold=False, italic=False,
                 color=TEXT, spacing=None, convert=1.0):
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    if color:
        f.color.rgb = rgb(color)
    rPr = run._r.get_or_add_rPr()
    for t in ("a:latin", "a:ea", "a:cs"):
        for old in rPr.findall(qn(t)):
            rPr.remove(old)
    if spacing is not None:
        rPr.set("spc", str(round(spacing * 100)))
    for tag, font_name in (("a:latin", latin), ("a:ea", ea), ("a:cs", latin)):
        el = OxmlElement(tag)
        el.set("typeface", font_name)
        _place(rPr, el)
    return run


def txbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP, wrap=True):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    return tf


def para(tf, text="", size=14, color=TEXT, bold=False, latin=F_B, ea=F_H,
         align=PP_ALIGN.LEFT, space_before=0, space_after=0, line=None,
         first=False, italic=False, spacing=None):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    if space_before:
        p.space_before = Pt(space_before)
    if space_after:
        p.space_after = Pt(space_after)
    if line:
        p.line_spacing = line
    if text or True:
        r = p.add_run()
        r.text = text
        set_run_font(r, latin=latin, ea=ea, size=size, bold=bold,
                     color=color, italic=italic, spacing=spacing)
    return p


def rich(tf, segments, size=14, color=TEXT, align=PP_ALIGN.LEFT, bold=False,
         line=None, space_after=0, first=False):
    """segments: [(text, {size,color,bold,latin,ea,italic}), ...]"""
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    if line:
        p.line_spacing = line
    if space_after:
        p.space_after = Pt(space_after)
    for seg in segments:
        t = seg[0] if isinstance(seg, (tuple, list)) else seg
        o = seg[1] if isinstance(seg, (tuple, list)) else {}
        r = p.add_run()
        r.text = t
        set_run_font(r,
                     latin=o.get("latin", F_B), ea=o.get("ea", F_H),
                     size=o.get("size", size), bold=o.get("bold", bold),
                     color=o.get("color", color), italic=o.get("italic", False),
                     spacing=o.get("spacing"))
    return p


# ---------- 图形 ----------
def rect(slide, x, y, w, h, fill=None, line=None, lw=1.0, radius=None,
         shape=MSO_SHAPE.RECTANGLE):
    sp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.shadow.inherit = False
    if fill:
        sp.fill.solid()
        sp.fill.fore_color.rgb = rgb(fill)
    else:
        sp.fill.background()
    if line:
        sp.line.color.rgb = rgb(line)
        sp.line.width = Pt(lw)
    else:
        sp.line.fill.background()
    if sp.has_text_frame:
        tf = sp.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        m = min(w, h)
        sp.adjustments[0] = min(0.5, radius / m)
    return sp


def _rel_lum(hexs):
    h = str(hexs).lstrip("#")
    vals = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in vals]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast_ratio(a, b):
    la, lb = sorted((_rel_lum(a), _rel_lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _auto_text_on(bg_hex):
    """Pick white or dark text with higher contrast against bg_hex."""
    dark_c = contrast_ratio(bg_hex, "141821")
    white_c = contrast_ratio(bg_hex, "FFFFFF")
    return "FFFFFF" if white_c >= dark_c else "141821"


def pic(slide, path, x, y, w, h, round_px=None):
    """Insert picture without stretching.

    - round_px is None: preserve aspect ratio and center inside (x, y, w, h).
    - round_px given: cover-crop to (w, h) and bake rounded corners of radius
      `round_px` pixels (at 150 DPI) into an in-memory PNG with transparent alpha.
    """
    from PIL import Image, ImageChops, ImageDraw, ImageOps
    from io import BytesIO
    src = os.path.abspath(str(path))
    if round_px:
        tw, th = max(8, round(w * 150)), max(8, round(h * 150))
        with Image.open(src) as photo:
            rgba = ImageOps.exif_transpose(photo).convert("RGBA")
            im = ImageOps.fit(rgba, (tw, th), method=Image.Resampling.LANCZOS)
        mask = Image.new("L", (tw, th), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, tw - 1, th - 1),
                                               radius=max(1, int(round_px)), fill=255)
        im.putalpha(ImageChops.multiply(im.getchannel("A"), mask))
        out = BytesIO()
        im.save(out, format="PNG")
        out.seek(0)
        return slide.shapes.add_picture(out, Inches(x), Inches(y), Inches(w), Inches(h))
    with Image.open(src) as im:
        iw, ih = im.size
    box_ratio = float(w) / float(h)
    img_ratio = float(iw) / float(ih)
    if abs(box_ratio - img_ratio) / box_ratio < 0.005:
        return slide.shapes.add_picture(src, Inches(x), Inches(y), Inches(w), Inches(h))
    if img_ratio > box_ratio:  # image wider than box -> fit width
        nw, nh = w, w / img_ratio
    else:                      # image taller than box -> fit height
        nh, nw = h, h * img_ratio
    nx, ny = x + (w - nw) / 2.0, y + (h - nh) / 2.0
    return slide.shapes.add_picture(src, Inches(nx), Inches(ny), Inches(nw), Inches(nh))


def line_v(slide, x, y, h, color=LINE, lw=1.0):
    return rect(slide, x, y, lw / 72.0, h, fill=color)


def line_h(slide, x, y, w, color=LINE, lw=1.0):
    return rect(slide, x, y, w, lw / 72.0, fill=color)


def oval(slide, x, y, d, fill=None, line=None, lw=1.0):
    return rect(slide, x, y, d, d, fill=fill, line=line, lw=lw,
                shape=MSO_SHAPE.OVAL)


def chevron(slide, x, y, w, h, fill=RED):
    return rect(slide, x, y, w, h, fill=fill, shape=MSO_SHAPE.CHEVRON)


# ---------- 复合元件 ----------
def kicker(slide, x, y, text, color=RED, size=11, spacing=None):
    """小标题条：色块 + 全大写英文/中文标签"""
    tf = txbox(slide, x, y, 8.0, 0.3)
    rich(tf, [(text, {"size": size, "color": color, "bold": True,
                      "latin": F_M, "spacing": 2.0 if spacing is None else spacing})], first=True)
    return tf


def bar(slide, x, y, w=0.9, h=0.055, color=RED):
    return rect(slide, x, y, w, h, fill=color)


def tag(slide, x, y, text, color=RED, tc=None, size=9.5, pad=0.1, h=0.24):
    """单行胶囊标签（按 CJK 全角宽度估宽、不折行、默认文字色按对比度自适应）。

    返回胶囊外框总宽度（含两侧 pad），便于多个标签横向排布。
    """
    units = 0.0
    for ch in str(text):
        if ("\u2e80" <= ch <= "\u9fff") or ("\uf900" <= ch <= "\ufaff") or ch in "，。、：；！？（）【】—":
            units += 1.02
        elif ch.isupper():
            units += 0.68
        else:
            units += 0.58
    text_w = max(0.22, units * size / 72.0 + 0.02)
    box_w = text_w + pad * 2
    text_col = tc if tc is not None else _auto_text_on(color)
    rect(slide, x, y, box_w, h, fill=color,
         radius=h * 0.35, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    tf = txbox(slide, x, y, box_w, h, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    set_run_font(r, size=size, bold=True, color=text_col,
                 latin=F_M if str(text).isascii() else F_B, ea=F_H)
    return box_w


def page_num(slide, n, total=None, color=DIM):
    """页码：使用传入的 color；给定 total 时显示 NN / TT，否则显示 NN。"""
    label = f"{int(n):02d} / {int(total):02d}" if total else f"{int(n):02d}"
    tf = txbox(slide, W - 2.0, H - 0.46, 1.38, 0.3)
    rich(tf, [(label, {"size": 11, "color": color, "bold": True,
                       "latin": F_M})],
         align=PP_ALIGN.RIGHT, first=True)
    return tf


def new_deck():
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    return prs


def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def bg(slide, color=BG):
    return rect(slide, 0, 0, W, H, fill=color)
