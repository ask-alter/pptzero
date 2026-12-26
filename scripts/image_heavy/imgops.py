# -*- coding: utf-8 -*-
"""图像处理工具：等比裁剪、圆角、暗角渐变蒙版、模糊、降饱和。"""
import os
from PIL import Image, ImageDraw, ImageFilter

CACHE = {}


def load(path):
    if path in CACHE:
        return CACHE[path].copy()
    im = Image.open(path).convert("RGBA")
    CACHE[path] = im.copy()
    return im.copy()


def cover(im, tw, th, anchor=(0.5, 0.42)):
    """等比放大填满目标框并居中裁剪"""
    imw, imh = im.size
    sr = tw / th
    ir = imw / imh
    if ir > sr:
        nw = int(imh * sr)
        x = int((imw - nw) * anchor[0])
        im = im.crop((x, 0, x + nw, imh))
    else:
        nh = int(imw / sr)
        y = int((imh - nh) * anchor[1])
        im = im.crop((0, y, imw, y + nh))
    return im.resize((tw, th), Image.LANCZOS)


def contain(im, tw, th, bg=(0, 0, 0, 0)):
    im2 = Image.new("RGBA", (tw, th), bg)
    im2.paste(im, ((tw - im.width) // 2, (th - im.height) // 2), im)
    return im2


def rounded(im, r):
    w, h = im.size
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    im.putalpha(m)
    return im


def rounded_flat(im, r, bg=(8, 10, 14)):
    """圆角**烤进纯色底**后返回 RGB。

    页面底色已知时优先用这个：省掉 alpha 通道即可存 JPEG。
    实测 300x300 圆角缩略图：PNG(alpha) 125KB → JPEG 15KB，
    一面墙 40 个缩略图能省 4 MB 以上。
    """
    w, h = im.size
    out = Image.new("RGB", (w, h), tuple(bg[:3]))
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    out.paste(im.convert("RGB"), (0, 0), mask)
    return out


def letterbox_square(im, size, bg=(14, 15, 19, 255)):
    return cover(im, size, size)


def _lin(color=(0, 0, 0), top=0.0, bottom=0.0, steps=None):
    """返回从上到下的线性遮罩"""
    h = steps or 256
    m = Image.new("L", (1, h))
    px = m.load()
    for y in range(h):
        t = y / (h - 1)
        a = int(top * 255 * (1 - t) + bottom * 255 * t)
        px[0, y] = max(0, min(255, a))
    return m


def scrim(im, mode="bottom", strength=0.72, color=(6, 7, 10), start_frac=0.42):
    """在图上叠一层方向性渐变，保证文字可读。
    mode: bottom | top | left | right | full | radial
    """
    w, h = im.size
    steps = max(h, w)
    base = Image.new("L", (1, steps))
    p = base.load()
    for i in range(steps):
        t = i / (steps - 1)
        if mode == "bottom":      a = 0.0 if t < start_frac else (t - start_frac) / (1 - start_frac)
        elif mode == "top":       a = 1.0 if t < 1 - start_frac else max(0.0, (1 - t) / start_frac)
        elif mode == "left":      a = 1.0 if t < start_frac else max(0.0, (1 - t) / (1 - start_frac))
        elif mode == "right":     a = 0.0 if t < start_frac else (t - start_frac) / (1 - start_frac)
        else:                     a = 1.0
        p[0, i] = int(255 * strength * a)

    if mode in ("bottom", "top"):
        mask = base.resize((1, h)).resize((w, h))
    elif mode in ("left", "right"):
        m2 = base.resize((w, 1))
        mask = m2.resize((w, h)) if mode == "left" else m2.transpose(Image.FLIP_LEFT_RIGHT).resize((w, h))
    elif mode == "radial":
        m = Image.new("L", (w, h), 0)
        dd = ImageDraw.Draw(m)
        cx, cy = w / 2, h / 2
        rmax = (w * w + h * h) ** 0.5 / 2
        for i in range(120, 0, -1):
            t = i / 120
            r = rmax * (1 - t * 0.55)
            dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=int(255 * strength * (t ** 1.5)))
        m = m.filter(ImageFilter.GaussianBlur(w / 60))
        mask = m
    else:
        mask = Image.new("L", (w, h), int(255 * strength))

    layer = Image.new("RGBA", (w, h), tuple(color) + (255,))
    layer.putalpha(mask)
    return Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB")


def vignette(im, strength=0.45):
    w, h = im.size
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    layers = 90
    for i in range(layers):
        t = i / layers
        pad_x = int(t * w * 0.42)
        pad_y = int(t * h * 0.42)
        a = int(255 * strength * ((1 - t) ** 1.2) * 0.16)
        d.rectangle([pad_x, pad_y, w - pad_x - 1, h - pad_y - 1], outline=a)
    layer = Image.new("RGBA", (w, h), (4, 5, 8))
    layer.putalpha(m)
    return Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB")


def grain(im, amount=8):
    import random
    w, h = im.size
    n = Image.new("L", (w, h))
    px = n.load()
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            v = 128 + random.randint(-amount, amount) * 4
            px[x, y] = v
            if x + 1 < w:
                px[x + 1, y] = v
            if y + 1 < h:
                px[x, y + 1] = v
                if x + 1 < w:
                    px[x + 1, y + 1] = v
    n = n.filter(ImageFilter.GaussianBlur(0.4))
    layer = Image.new("RGBA", (w, h), (255, 255, 255))
    layer.putalpha(n.point(lambda v: min(255, max(0, v - 110))))
    return Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB")


def boost(im, contrast=1.12, sat=1.06, bright=1.0):
    from PIL import ImageEnhance
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Brightness(im).enhance(bright)
    return im


def save(im, path, quality=92):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if path.lower().endswith(".png"):
        im.convert("RGBA").save(path, optimize=True)
    else:
        im.convert("RGB").save(path, quality=quality, optimize=True)
    return path
