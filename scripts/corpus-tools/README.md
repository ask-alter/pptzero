# Corpus Reproduction Tools (v4)

本目录把上一轮“只有统计结果、没有可复核测量脚本”的缺口补齐。三个脚本使用 `python-pptx` + `PyMuPDF` 与 Python 标准库：

1. **`extract_features.py`** — 并行、可断点续跑的特征提取（单形状/单页级容错，已移除旧版把普通词“模板”当占位符的误判正则）。
   ```bash
   python extract_features.py --manifest manifest.jsonl --out features.jsonl --workers 6
   ```
   `manifest.jsonl` 每行至少含 `id`、`path`（本地 PDF/PPTX 绝对路径）、`category_hint`，可选 `origin`/`repo`/`owner`/`source_url`/`license`/`description`/`repo_path`/`orig_path` 等来源字段（本包目录 CSV 含 `id`、`source_url`、`sha256` 与这些来源字段，可按来源重新下载核对哈希后构造 manifest）。
2. **`select_and_analyze.py`** — 结构门、体裁核验、内置人工复核覆盖表（完全自包含）、SHA256/导出对/正文 shingle 去重与独立性上限，输出 `catalog_full.csv` 与 `stats.json`。
   ```bash
   python select_and_analyze.py features.jsonl out_dir
   ```
   注意：它的 `id` 与内置人工复核表绑定；重新下载时若保持目录中的 `id`，即可精确复现同一人工标定结果。辅助桶与正式核心分别输出到独立列表与统计。
3. **`compute_overlay.py`** — 计算 PDF 相邻页文字重叠（Beamer 分步动画代理指标）与估计非分步页数。
   ```bash
   python compute_overlay.py features.jsonl overlay.json --workers 6
   ```
   本包已将 overlay 汇总写进随附 `stats.json` 与 `catalog.csv`；重跑时可将 overlay 结果按文件路径合并回目录列并汇总进各组 `pdf_overlay_analysis`。

**许可边界**：不要把这些脚本抓到的第三方原始文件塞进公开技能压缩包再分发。本包只分发目录元数据、哈希、派生统计与带 ID 的证据笔记。
