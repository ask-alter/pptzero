# -*- coding: utf-8 -*-
"""生成带编号的联系表，用于人工审核图片。

**密度直接决定成本**：多模态"看图"是图片类任务最大的单项开销，
而 token 只跟**整张图的像素面积**成正比（≈ W*H/750），与表内塞了几张图无关。
所以：格子越小 → 单表越便宜 → 每张素材分摊的 token 越低。

实测（见 SKILL.md 成本表）：
    scan    96 张/表  150x110   1800x880 px   ~2100 tok  → 22 tok/素材
    mid     48 张/表  230x160   1840x960 px   ~2400 tok  → 49 tok/素材
    inspect 24 张/表  300x210   1800x840 px   ~2000 tok  → 84 tok/素材

用法:
    python contact.py <目录|清单文件> <输出前缀> [--mode scan|mid|inspect]
                      [--per N] [--cols N] [--no-dedupe]

产出:
    <前缀>_00.jpg ...        联系表
    <前缀>_index.json        [{"n":0,"sheet":0,"path":"...","file":"..."}]  ← 唯一的回查依据
    <前缀>_skipped.json      被剔除的小图/损坏图（附原因）

**序号 n 是"过滤后"的全局序号，不是原始清单行号。** 永远用 index.json 回查，
不要心算（SKILL.md「序号错位」一节记录过因此返工三次的事故）。
"""
import os, sys, math, json, glob, hashlib, argparse
from PIL import Image, ImageDraw, ImageFont

_FONT_CANDIDATES = (
    "C:/Windows/Fonts/msyhbd.ttc",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "/System/Library/Fonts/PingFang.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
)


def _pick_font():
    env = os.environ.get("CONTACT_FONT")
    if env and os.path.exists(env):
        return env
    for p in _FONT_CANDIDATES:
        if os.path.exists(p):
            return p
    return ""


FONT = _pick_font()
MIN_W, MIN_H = 300, 200      # 低于此尺寸多半是头像网格/截图/贴纸

PRESETS = {
    "scan":    dict(per=96, cols=12, cell=(150, 110)),
    "mid":     dict(per=48, cols=8,  cell=(230, 160)),
    "inspect": dict(per=24, cols=6,  cell=(300, 210)),
}
EXT = (".jpg", ".jpeg", ".png", ".webp", ".bmp")


def font(sz):
    try:
        return ImageFont.truetype(FONT, sz)
    except Exception:
        return ImageFont.load_default()


def collect(src):
    if os.path.isdir(src):
        out = []
        for e in EXT:
            out += glob.glob(os.path.join(src, "*" + e))
            out += glob.glob(os.path.join(src, "*" + e.upper()))
        return sorted(set(out))
    return [l.strip() for l in open(src, encoding="utf-8") if l.strip()]


def build(files, prefix, per, cols, cell, dedupe=True):
    os.makedirs(os.path.dirname(os.path.abspath(prefix)) or ".", exist_ok=True)
    items, skipped = [], []
    seen = set()
    for p in files:
        try:
            im = Image.open(p)
            if im.width < MIN_W or im.height < MIN_H:
                skipped.append({"path": p, "why": f"small {im.width}x{im.height}"})
                continue
            if dedupe:
                h = hashlib.md5(open(p, "rb").read()).hexdigest()
                if h in seen:
                    skipped.append({"path": p, "why": "duplicate"})
                    continue
                seen.add(h)
            im = im.convert("RGB")
            im.thumbnail((cell[0] - 8, cell[1] - 22), Image.LANCZOS)
            items.append((p, im))
        except Exception as e:
            skipped.append({"path": p, "why": f"unreadable: {e.__class__.__name__}"})

    n = len(items)
    rows = math.ceil(per / cols)
    W, H = cols * cell[0], rows * cell[1]
    f_i = font(13)
    out, index = [], []
    for s in range(math.ceil(n / per)):
        sheet = Image.new("RGB", (W, H), (22, 24, 30))
        d = ImageDraw.Draw(sheet)
        for i, (p, im) in enumerate(items[s * per:(s + 1) * per]):
            r, c = divmod(i, cols)
            x0, y0 = c * cell[0], r * cell[1]
            gid = s * per + i
            d.rectangle([x0, y0, x0 + cell[0] - 2, y0 + cell[1] - 2], fill=(40, 43, 52))
            sheet.paste(im, (x0 + (cell[0] - im.width) // 2, y0 + 2))
            d.rectangle([x0, y0 + cell[1] - 19, x0 + cell[0] - 2, y0 + cell[1] - 2],
                        fill=(0, 0, 0))
            d.text((x0 + 3, y0 + cell[1] - 17), f"#{gid}", font=f_i,
                   fill=(255, 214, 0))
            index.append({"n": gid, "sheet": s,
                          "path": os.path.abspath(p), "file": os.path.basename(p)})
        op = f"{prefix}_{s:02d}.jpg"
        sheet.save(op, quality=72, optimize=True)
        out.append(op)
        print("saved", os.path.basename(op), len(items[s * per:(s + 1) * per]))

    json.dump(index, open(prefix + "_index.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=0)
    if skipped:
        json.dump(skipped, open(prefix + "_skipped.json", "w", encoding="utf-8"),
                  ensure_ascii=False, indent=0)
    est = round(W * H / 750)
    print(f"TOTAL {n} images | sheets {len(out)} | skipped {len(skipped)} | "
          f"sheet {W}x{H}px ~{est} tok ({round(est / max(per, 1))} tok/img)")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("prefix")
    ap.add_argument("--mode", default="scan", choices=list(PRESETS))
    ap.add_argument("--per", type=int)
    ap.add_argument("--cols", type=int)
    ap.add_argument("--no-dedupe", action="store_true")
    a = ap.parse_args()
    cfg = dict(PRESETS[a.mode])
    if a.per:
        cfg["per"] = a.per
    if a.cols:
        cfg["cols"] = a.cols
    build(collect(a.src), a.prefix, dedupe=not a.no_dedupe, **cfg)


if __name__ == "__main__":
    main()
