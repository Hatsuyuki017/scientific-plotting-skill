#!/usr/bin/env python3
"""Machine QA and by-eye review images for one or more figure packages.

中文：对一个或多个图包做机检，并生成目视复核用的最终尺寸渲染图、600 dpi 放大切片和 PNG 对 SVG 对比图；全部通过机检时退出码为 0。

    python qa_figure.py PKG_DIR [PKG_DIR ...] [--review-dir DIR] [--json OUT.json]

For each package <dir>/<id>/ this checks the five files, PDF size and fonts (embedded, LaTeX set only, no Type 3,
real text), glyphs >= 5 pt, PNG/TIFF >= 600 dpi at the final size and pixel-identical, TIFF lossless, SVG text
elements with no unencoded code points and no external references, SVG vs PDF render agreement (headless Chrome),
and caption.txt as UTF-8. It then writes the final-size render, 600 dpi zoom tiles and a PNG-vs-SVG sheet for the
visual review, which must still be done by eye. Exit code 0 only if every package passes the machine checks.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("packages", nargs="+")
    ap.add_argument("--review-dir", default=None, help="where review images go (default <package parent>/_qa/<id>)")
    ap.add_argument("--json", default=None, help="write all QA records to this JSON file")
    args = ap.parse_args()
    import pubfig as pf
    records, ok = [], True
    for p in args.packages:
        pkg = Path(p)
        qa = pf.qa_package(pkg)
        rdir = Path(args.review_dir) / pkg.name if args.review_dir else pkg.parent / "_qa" / pkg.name
        qa["review_images"] = pf.visual_review_images(pkg, rdir) if all(qa["files_present"].values()) else []
        records.append(qa)
        ok = ok and qa["machine_pass"]
        print(f"{pkg.name}: {qa['machine_status']}")
    if args.json:
        pf.write_text_atomic(args.json, json.dumps(records, indent=1, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
