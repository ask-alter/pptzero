# -*- coding: utf-8 -*-
"""按标题/标签做分桶筛选，**只输出聚合统计**——不把上千行清单打进对话。

这是长会话成本的第一杀手。实测：605 行 / 40KB 的标题对照表整份 print 进上下文，
约 13k token，且此后**每一轮都背着它**。改成聚合输出后是 3~5 行。

用法:
    # 1) 过滤：排除噪声、保留相关，产出候选清单
    python triage.py <rawdir> --exclude "车展|画师|皮肤" --include "FaZe|karrigan|Major" \
                     --out lists/keep.txt

    # 2) 只看聚合（不带 --out 就纯统计）
    python triage.py <rawdir> --exclude "..." --include "..."

    # 3) 需要看具体行时，只取一段窗口（代替整份打印）
    python triage.py <rawdir> --slice 300:340

    # 4) 看哪个来源文章贡献了多少图（定位噪声源）
    python triage.py <rawdir> --sources 15

数据来源：<rawdir>/manifest.json（harvest 产出），没有则退化为文件名。
"""
import os, sys, re, json, glob, argparse, collections

EXT = (".jpg", ".jpeg", ".png", ".webp", ".bmp")


def _is_tiny_placeholder(path, min_bytes, min_px=500):
    """文件小**且**像素尺寸也小，才算占位图。

    只按字节数判会误杀低细节的真实照片——纯黑舞台、夜景、剪影、纯色背景板，
    1080p 也可能只有几 KB。这类图在赛事/演出 deck 里恰恰常用来做章节页背景，
    剔掉就没得用了。故要求尺寸同时偏小才判废。
    """
    if not os.path.exists(path):
        return False
    if os.path.getsize(path) >= min_bytes:
        return False
    try:
        from PIL import Image
        with Image.open(path) as im:
            w, h = im.size
    except Exception:
        return True                      # 打不开的就是废图
    return max(w, h) < min_px


def load(rawdir):
    man = os.path.join(rawdir, "manifest.json")
    rows = []
    if os.path.exists(man):
        try:
            for r in json.load(open(man, encoding="utf-8")):
                p = os.path.join(rawdir, r.get("file", ""))
                rows.append({"path": os.path.abspath(p),
                             "file": r.get("file", ""),
                             "tag": r.get("tag", "") or "",
                             "title": r.get("title", "") or ""})
        except Exception as e:
            print("! manifest 读取失败，退化为文件名:", e)
    if not rows:
        for e in EXT:
            for p in glob.glob(os.path.join(rawdir, "*" + e)):
                rows.append({"path": os.path.abspath(p),
                             "file": os.path.basename(p), "tag": "", "title": ""})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rawdir")
    ap.add_argument("--include", default="", help="保留：命中任一即留（空=全留）")
    ap.add_argument("--exclude", default="", help="剔除：命中即丢，优先于 include")
    ap.add_argument("--out", help="把保留项写成清单文件（供 contact.py 用）")
    ap.add_argument("--slice", help="打印指定窗口，如 300:340（唯一会逐行输出的开关）")
    ap.add_argument("--sources", type=int, metavar="N", help="按来源统计 TopN")
    ap.add_argument("--group", default="auto", choices=["auto", "title", "tag"],
                    help="统计口径：专栏图按 title（文章名）更有用，"
                         "视频封面 title 每条唯一，应按 tag（关键词）聚合")
    ap.add_argument("--min-bytes", type=int, default=12000)
    a = ap.parse_args()

    rows = load(a.rawdir)
    for r in rows:
        try:
            r["bytes"] = os.path.getsize(r["path"]) if os.path.exists(r["path"]) else 0
        except OSError:
            r["bytes"] = 0

    # ---- 窗口模式：唯一允许逐行打印的路径 ----
    if a.slice:
        s, _, e = a.slice.partition(":")
        s, e = int(s), int(e)
        for i, r in enumerate(rows[s:e], start=s):
            print(f"{i:4d} {os.path.basename(r['path'])[:34]:36s} "
                  f"{r['title'][:44]} | {r['tag']}")
        print(f"-- slice {s}:{e} / total {len(rows)}")
        return

    # ---- 来源统计 ----
    if a.sources:
        g = a.group
        if g == "auto":
            # title 大量重复 -> 说明是"一篇文章多图"，按文章聚合才看得出噪声源；
            # title 基本唯一 -> 视频封面，按 tag（关键词）聚合
            titles = [r["title"] for r in rows if r["title"]]
            uniq = len(set(titles)) / max(len(titles), 1)
            g = "title" if uniq < 0.5 else "tag"
        c = collections.Counter((r[g] or r["file"]) for r in rows)
        print(f"来源 Top{a.sources}（口径={g}，共 {len(c)} 个来源 / {len(rows)} 张）：")
        for t, n in c.most_common(a.sources):
            print(f"  {n:4d}  {t[:60]}")
        return

    # ---- 过滤 ----
    ex = re.compile(a.exclude, re.I) if a.exclude else None
    inc = re.compile(a.include, re.I) if a.include else None
    keep, drop_reason = [], collections.Counter()
    for r in rows:
        hay = f"{r['title']} {r['tag']} {r['file']}"
        if _is_tiny_placeholder(r["path"], a.min_bytes):
            drop_reason["过小/占位图"] += 1
            continue
        if ex and ex.search(hay):
            drop_reason["命中排除词"] += 1
            continue
        if inc and not inc.search(hay):
            drop_reason["未命中保留词"] += 1
            continue
        keep.append(r)

    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)) or ".", exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as f:
            for r in keep:
                f.write(r["path"] + "\n")
        print(f"已写 {a.out}")

    # 聚合输出：永远只有几行
    print(f"总 {len(rows)} → 保留 {len(keep)} | 剔除 {len(rows) - len(keep)}")
    for k, v in drop_reason.most_common():
        print(f"  -{v:5d}  {k}")
    if keep and (a.include or a.exclude):
        print("保留样本（前 5）:")
        for r in keep[:5]:
            label = (r["title"] or "").strip() or r["file"]
            print("   ", label[:56])


if __name__ == "__main__":
    main()
