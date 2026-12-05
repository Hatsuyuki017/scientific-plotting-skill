r"""Curves with bands and marginal densities (Krill ICES JMS Figure 3; Code/manuscript_glorys_published_templates_20261027/
figures/a_formal.py, whose marginals follow the authors' Dual_Cor template, Plotting Templates/Correlation/Dual_Cor).

中文：曲线加置信带与边缘密度模版（Krill 投稿图 Fig 3，边缘密度沿用 Dual_Cor 模版）。各组曲线叠加同时置信带，上方为自变量密度，右侧为拟合值密度，底部一行图例。

Grammar of the template:
  - k panels side by side, each a square main axes (default 40 mm) with a top margin strip (8 mm) and a right margin
    strip (8 mm); one curve per group overlaid, with a translucent band (alpha 0.20) behind a 1.1 pt line;
  - groups keep one colour and one line style across panels: blue solid, purple dashed (4.0, 1.6), amber dotted
    (1.0, 1.3) (Figure 3 after the amber recolour of package_p03_amber.py);
  - top margin: Gaussian KDE of the x values of the records of each group (filled at alpha 0.25 plus a 0.8 pt outline);
    right margin: KDE of the fitted curve evaluated at the records inside the curve domain; bandwidth Scott x 0.4 with
    a floor of 1% of the axis span; each density scaled to its own maximum;
  - a grey zero line; per-panel limits and ticks; y label only on the first panel; panel letter above the top strip;
  - one shared legend row at the bottom, each entry a band patch overlaid by the line.
The template can also show scattered records instead of, or beneath, the curves (Dual_Cor style) via `points`.
"""
from __future__ import annotations

import numpy as np
from matplotlib.legend_handler import HandlerTuple
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import pubfig as pf
from tikzscene import PALETTE3

GROUP_COLORS = ["#" + h for h in PALETTE3]
GROUP_LS = ["-", (0, (4.0, 1.6)), (0, (1.0, 1.3))]
BAND_ALPHA = 0.20
KDE_ALPHA = 0.25
KDE_BW_ADJUST = 0.4
KDE_FLOOR = 0.01
ZERO = "#9A9A9A"


def kde_margin(x, grid, span):
    """Gaussian KDE on `grid`: Scott bandwidth x KDE_BW_ADJUST, floored at KDE_FLOOR x axis span; scaled to max 1."""
    x = np.asarray(x, float)
    sd = x.std(ddof=1) if x.size > 1 else 0.0
    h = max(1.06 * sd * len(x) ** (-0.2) * KDE_BW_ADJUST, KDE_FLOOR * span)
    dens = np.zeros_like(grid)
    for i in range(0, len(x), 512):
        z = (grid[:, None] - x[None, i:i + 512]) / h
        dens += np.exp(-0.5 * z * z).sum(axis=1)
    return dens / dens.max(), float(h)


def curve_panels(panels: list[dict], groups: list[dict], *, width_mm: float = pf.WIDTH_DOUBLE_MM, left_mm: float = 14.0,
                 main_mm: float | None = None, marg_mm: float = 8.0, mgap_mm: float = 1.2, pgap_mm: float = 10.5,
                 ylabel: str = "", legend_labels: list[str] | None = None):
    """panels: [{"xlabel", "xlim": (lo, hi), "xticks", "xdec", "ylim": (lo, hi), "yticks", "ydec",
                 "curves": {group_key: {"x", "fit", "lower", "upper"}},   (lower/upper optional)
                 "records": {group_key: x values of the records}           (top margin and right-margin evaluation)
                 "points": {group_key: (x, y)} optional scatter}]
    groups: [{"key", "label", "color" (optional), "ls" (optional)}]
    Returns (fig, axes, plotted rows for _build, kde info)."""
    k = len(panels)
    if main_mm is None:
        main_mm = min(40.0, (width_mm - left_mm - 3.0 - (k - 1) * pgap_mm - k * (mgap_mm + marg_mm)) / k)
    W = width_mm
    leg_h = 6.5
    yb, top_gap = 11.0 + leg_h, 1.2
    H = yb + main_mm + top_gap + marg_mm + 5.0
    fig = pf.new_figure(W, H)
    mm = lambda x, y, w, h: fig.add_axes([x / W, y / H, w / W, h / H])  # noqa: E731
    style = {g["key"]: (g.get("color", GROUP_COLORS[i % 3]), g.get("ls", GROUP_LS[i % 3])) for i, g in enumerate(groups)}
    axes, rows, kinfo = [], [], {}
    for p_i, p in enumerate(panels):
        pid = "abcdefgh"[p_i]
        x0p = left_mm + p_i * (main_mm + mgap_mm + marg_mm + pgap_mm)
        ax = mm(x0p, yb, main_mm, main_mm)
        axt = mm(x0p, yb + main_mm + top_gap, main_mm, marg_mm)
        axr = mm(x0p + main_mm + mgap_mm, yb, marg_mm, main_mm)
        xl0, xl1 = p["xlim"]
        yl0, yl1 = p["ylim"]
        gx, gy = np.linspace(xl0, xl1, 400), np.linspace(yl0, yl1, 400)
        ax.axhline(0, color=ZERO, lw=0.5, zorder=1)
        for g in groups:
            key = g["key"]
            col, ls = style[key]
            pts = (p.get("points") or {}).get(key)
            if pts is not None:
                ax.scatter(pts[0], pts[1], s=4, color=col, alpha=0.45, lw=0, zorder=1.2)
            c = p["curves"].get(key)
            if c is not None:
                cxv, fit = np.asarray(c["x"], float), np.asarray(c["fit"], float)
                lo, hi = c.get("lower"), c.get("upper")
                if lo is not None:
                    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
                    if lo.min() < yl0 or hi.max() > yl1:
                        raise ValueError(f"panel {pid} group {key}: band outside the y limits; widen ylim")
                    ax.fill_between(cxv, lo, hi, color=col, alpha=BAND_ALPHA, lw=0, zorder=1.5)
                ax.plot(cxv, fit, color=col, ls=ls, lw=1.1, zorder=3)
            xr = np.asarray((p.get("records") or {}).get(key, []), float)
            if xr.size > 1:
                dx, hx = kde_margin(xr, gx, xl1 - xl0)
                axt.fill_between(gx, 0, dx, color=col, alpha=KDE_ALPHA, lw=0)
                axt.plot(gx, dx, color=col, lw=0.8)
                info = {"x_records": int(xr.size), "x_bandwidth": hx}
                if c is not None:
                    dom = (xr >= cxv[0]) & (xr <= cxv[-1])
                    yfit = np.interp(xr[dom], cxv, fit)
                    if yfit.size > 1:
                        dy, hy = kde_margin(yfit, gy, yl1 - yl0)
                        axr.fill_betweenx(gy, 0, dy, color=col, alpha=KDE_ALPHA, lw=0)
                        axr.plot(dy, gy, color=col, lw=0.8)
                        info.update(y_records_in_domain=int(dom.sum()), y_bandwidth=hy)
                kinfo[(pid, key)] = info
            if c is not None:
                rows.append(dict(panel=pid, group=key, x=list(map(float, cxv)), fit=list(map(float, fit)),
                                 lower=None if lo is None else list(map(float, lo)),
                                 upper=None if hi is None else list(map(float, hi))))
        ax.set_xlim(xl0, xl1)
        ax.set_xticks(p["xticks"])
        ax.xaxis.set_major_formatter(pf.fixed_math_formatter(p.get("xdec", 1)))
        ax.set_ylim(yl0, yl1)
        ax.set_yticks(p["yticks"])
        ax.yaxis.set_major_formatter(pf.fixed_math_formatter(p.get("ydec", 1)))
        ax.set_xlabel(p["xlabel"])
        if p_i == 0 and ylabel:
            ax.set_ylabel(ylabel)
        axt.set_xlim(xl0, xl1)
        axt.set_ylim(0, 1.08)
        axr.set_ylim(yl0, yl1)
        axr.set_xlim(0, 1.08)
        for a_, keep in ((axt, "bottom"), (axr, "left")):
            for sp in ("top", "right", "left", "bottom"):
                a_.spines[sp].set_visible(sp == keep)
            a_.tick_params(labelbottom=False, labelleft=False, bottom=(keep == "bottom"), left=(keep == "left"))
        axt.set_xticks(p["xticks"])
        axr.set_yticks(p["yticks"])
        pf.panel_label(axt, pid, x=0.0, y=1.02, fontsize=9.0)
        axes.append(ax)
    hs = [(Patch(fc=style[g["key"]][0], alpha=BAND_ALPHA, ec="none"),
           Line2D([], [], color=style[g["key"]][0], ls=style[g["key"]][1], lw=1.1)) for g in groups]
    fig.legend(hs, legend_labels or [g["label"] for g in groups], loc="lower center", ncol=len(groups),
               bbox_to_anchor=(0.5, 0.8 / H), frameon=False, handlelength=2.4, columnspacing=2.0,
               handler_map={tuple: HandlerTuple(ndivide=None, pad=0.0)}, borderaxespad=0.0)
    return fig, axes, rows, {f"{a}|{b}": v for (a, b), v in kinfo.items()}
