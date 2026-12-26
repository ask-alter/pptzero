# -*- coding: utf-8 -*-
"""把「联系表序号」翻译成「文件绝对路径」并登记成 picks.json。

**为什么不用序号直接驱动版面**：上次用 K:527 / S:8 这种「来源:序号」当键，
写错一个数字不会报错，只会**静默插入另一张图**——结果自查时才发现，
又得重建 + 重导出 + 重看图，一次返工约等于 10 次工具调用。
本脚本一律存绝对路径，且解析失败时抛错并给出最接近的键名。

用法:
    # 登记：把联系表上的 #312 存成 hero_trophy
    python picks.py add picks.json scan_index.json "#312" hero_trophy

    # 校验：所有登记项的文件是否都在
    python picks.py check picks.json

    # 列表：确认键名拼写（写完先跑这个，比事后 debug 便宜得多）
    python picks.py ls picks.json

在版面代码里这样用：
    import picks as P
    path = P.get(PICKS, "hero_trophy")   # 缺失会抛 KeyError + 拼写建议
"""
import os, sys, json, difflib, argparse


def _load(p):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def _save(p, d):
    os.makedirs(os.path.dirname(os.path.abspath(p)) or ".", exist_ok=True)
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def resolve_label(index_path, label):
    """'#312' / '312' -> index.json 里的绝对路径"""
    try:
        n = int(str(label).lstrip("#").strip())
    except ValueError as exc:
        raise ValueError(f"序号 label 必须是整数或 #整数（如 '#12'），收到 {label!r}") from exc
    idx = json.load(open(index_path, encoding="utf-8"))
    if not idx:
        raise KeyError(f"联系表索引为空（0 项）: {index_path}")
    for r in idx:
        if r["n"] == n:
            return r["path"]
    raise KeyError(f"联系表里没有 #{n}（该表共 {len(idx)} 项，最大 #{max(r['n'] for r in idx)}）")


def get(picks, key):
    """取路径；缺失时抛错并提示最相近的键名"""
    if key in picks:
        p = picks[key]
        if not os.path.isfile(p):
            raise FileNotFoundError(f"picks['{key}'] 指向的文件不存在: {p}")
        return p
    near = difflib.get_close_matches(key, list(picks), n=3, cutoff=0.5)
    tip = ("你是不是想写: " + " / ".join(near)) if near else \
          "可用键: " + ", ".join(sorted(picks)[:12])
    raise KeyError(f"picks 里没有键 '{key}'。{tip}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("add")
    a1.add_argument("picks"); a1.add_argument("index")
    a1.add_argument("label"); a1.add_argument("key")
    a2 = sub.add_parser("check")
    a2.add_argument("picks")
    a3 = sub.add_parser("ls")
    a3.add_argument("picks")
    a = ap.parse_args()

    if a.cmd != "add" and not os.path.isfile(a.picks):
        sys.exit(f"选图清单不存在: {a.picks}")
    if a.cmd == "add":
        d = _load(a.picks)
        p = resolve_label(a.index, a.label)
        if not os.path.isfile(p):
            sys.exit(f"解析出的路径不存在: {p}")
        d[a.key] = p
        _save(a.picks, d)
        print(f"{a.key:24s} <- {a.label:>6s}  {os.path.basename(p)}")
    elif a.cmd == "check":
        d = _load(a.picks)
        miss = {k: v for k, v in d.items() if not os.path.isfile(v)}
        print(f"picks {len(d)} 项，缺失 {len(miss)} 项")
        for k, v in miss.items():
            print("  MISS", k, v)
        if miss:
            raise SystemExit(1)
    else:
        for k, v in sorted(_load(a.picks).items()):
            print(f"{k:24s} {os.path.basename(v)}")


if __name__ == "__main__":
    main()
