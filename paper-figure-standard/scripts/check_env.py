#!/usr/bin/env python3
"""Minimal LaTeX export test, required before any real figure work.

中文：正式出图前必须运行的最小 LaTeX 导出测试，覆盖刻度、负数、科学计数、经纬度、单位上下标、混合图例与对数色条；退出码 0 通过，1 机检未过，2 缺依赖（blocked_latex_dependency）。

Builds one small two-panel figure that exercises automatic ticks, negative numbers, a scientific-notation offset,
longitude/latitude labels, units with exponents and subscripts, a mixed text/number legend, a log axis and a
colorbar; exports the four-format package and runs the machine QA. Prints a JSON summary.

Exit codes: 0 pass; 1 package written but machine QA failed; 2 blocked_latex_dependency.

    python check_env.py [--out DIR]
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(tempfile.gettempdir()) / "pubfig_envcheck"))
    args = ap.parse_args()
    tools = {b: shutil.which(b) for b in ("xelatex", "xdvipdfmx", "dvisvgm")}
    missing = [b for b, p in tools.items() if p is None]
    try:
        import pymupdf  # noqa: F401
    except ImportError:
        missing.append("python package pymupdf")
    if missing:
        print(json.dumps({"status": "blocked_latex_dependency", "missing": missing, "tools": tools}, indent=1))
        return 2
    import numpy as np
    import pubfig as pf
    try:
        fonts = pf.use_style()
    except RuntimeError as e:
        print(json.dumps({"status": "blocked_latex_dependency", "error": str(e)[:2000]}, indent=1))
        return 2

    fig = pf.new_figure(pf.WIDTH_SINGLE_MM, 62)
    ax1 = fig.add_axes([0.16, 0.58, 0.80, 0.36])
    x = np.linspace(-3, 3, 50)
    ax1.plot(x, 2.5e-4 * x, color=pf.OKABE_ITO["blue"], label=r"Series 1 ($k = 2.5$)")
    ax1.plot(x, -1.2e-4 * x ** 2, color=pf.OKABE_ITO["vermillion"], ls="--", label=r"$\alpha_{2}x^{2}$")
    ax1.set_xlabel(r"Velocity ($\mathrm{m\,s^{-1}}$)")
    ax1.set_ylabel(r"$\Delta T$ ($^{\circ}\mathrm{C}$)")
    ax1.legend(loc="lower right")
    pf.panel_label(ax1, "a", x=-0.2)
    ax2 = fig.add_axes([0.16, 0.12, 0.62, 0.30])
    lon, lat = np.meshgrid(np.linspace(-60, -40, 21), np.linspace(-65, -58, 8))
    z = 10 ** (1 + 2 * np.exp(-((lon + 50) ** 2 / 40 + (lat + 61) ** 2 / 4)))
    from matplotlib.colors import LogNorm
    m = ax2.pcolormesh(lon, lat, z, norm=LogNorm(10, 1000), shading="auto")
    ax2.xaxis.set_major_formatter(pf.lon_formatter())
    ax2.yaxis.set_major_formatter(pf.lat_formatter())
    for s in ("top", "right"):
        ax2.spines[s].set_visible(True)
    cax = fig.add_axes([0.81, 0.12, 0.025, 0.30])
    cb = pf.vector_colorbar(fig, m, cax=cax)
    cb.set_label(pf.UNITS["nasc"])
    pf.panel_label(ax2, "b", x=-0.24)
    caption = ("Environment check figure. (a) Two synthetic curves with a scientific-notation offset, negative "
               "values and a mixed legend. (b) Synthetic log-scaled field on a longitude-latitude grid with a "
               "vector colorbar. The figure only tests the LaTeX export chain and carries no data.")
    meta = pf.export_package(fig, args.out, "pubfig_envcheck", caption)
    qa = pf.qa_package(Path(args.out) / "pubfig_envcheck")
    summary = {"status": "pass" if qa["machine_pass"] else qa["machine_status"], "out": args.out,
               "fonts": fonts, "tools": meta["tools"], "text_audit": meta["text_audit"],
               "layout_check": meta["layout_check"],
               "qa": {k: qa[k] for k in ("pdf_mm", "png_px", "png_dpi_effective", "pdf_fonts", "pdf_fonts_all_embedded",
                                         "pdf_fonts_only_latex_set", "pdf_min_glyph_bp", "svg_text_elements",
                                         "svg_text_odd_codepoints", "svg_render_checked", "machine_status")}}
    print(json.dumps(summary, indent=1, ensure_ascii=False))
    return 0 if qa["machine_pass"] or qa["machine_status"] == "pass_without_svg_render" else 1


if __name__ == "__main__":
    sys.exit(main())
