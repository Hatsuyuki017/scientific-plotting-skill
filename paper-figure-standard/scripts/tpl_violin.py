r"""Violin template (Krill ICES JMS Figures 4 and 5; Code/S16/S16_E19/figure45_violin.py).

中文：小提琴图模版（Krill 投稿图 Fig 4、5）。按类别分组，实心与空心区分两种条件，灰色重抽样点，估计值符号，端帽区间或粗色条加白线的双层区间。

Grammar of the template:
  - categories on x (e.g. layer pairs), each with one colour (PALETTE3) and one marker shape (o, ^, D);
  - within a category, one violin per condition, side by side: filled = primary condition, open = secondary;
  - violins are Gaussian KDEs with Scott's bandwidth, scaled to their own maximum width and cut at the extreme values;
  - grey replicate points behind a violin, spread over a constant band (density shows as crowding);
  - the full-data estimate as a marker (coloured for filled, white for open), drawn smaller on violins shorter than 5 mm;
  - the reported interval either as a black bar with caps (solid for filled, dashed for open; Fig. 4) or as a thick
    coloured bar with a white inner line (two interval levels, e.g. adjusted and pointwise; Fig. 5c-d);
  - optional small extra points on a violin (e.g. 7 block means as small open circles; Fig. 4a) and a column of small
    markers beside it (e.g. per-fold values; Fig. 5a);
  - a grey zero line, open L-shaped axes, category labels under ticks, a two-line y label allowed;
  - legend row above the panel with violin glyphs (filled or open, with or without stipple), bold panel letter.

Usage:
    sc = Scene(183, 71)
    ax = Axis(sc, x0=17.5, y0=12.5, w=39.5, h=44.5, lim=(-0.03, 0.03), ticks=[...], nd=2)
    drawn = violin_panel(sc, ax, groups, item_offset=3.1, half=2.6)
    ax.frame(r"Velocity difference\\($\mathrm{m\,s^{-1}}$)", 12.6, [(x, g["label"]) for x, g in zip(ax.centers(3), groups)],
             "Layer pair (m)")
    sc.panel(ax.x0 - 16.0, ax.y0 + ax.h + 8.8, "a")
    sc.legend_row(ax.x0 + 2.0, ax.y0 + ax.h + 4.6, [dict(kind="violin", filled=True, label="2019/20", points=True), ...])
    tikzscene.export_scene(sc, out_dir, figure_id, caption)
"""
from __future__ import annotations

from tikzscene import Axis, Scene  # noqa: F401  (re-exported for convenience)


def violin_panel(sc: Scene, ax: Axis, groups: list[dict], *, item_offset: float = 3.1, half: float = 2.6,
                 zero: bool = True) -> list[dict]:
    """Draw grouped violins on `ax`.

    groups: [{"label": str, "color": hex, "shape": "o"|"^"|"D"|"s", "items": [item, ...]}, ...]
    item:   {"values": array (replicates or observations, required),
             "estimate": float or None (marker),
             "interval": (lo, hi) or None,
             "interval_style": "bar" (default) or "thick",
             "inner": (lo, hi) for the white inner line of the thick style,
             "filled": bool (default True), "dashed": bool (default: not filled), "points": bool (grey stipple),
             "seed": str (stipple seed key; default label/index),
             "overlay": [values] small open circles on the violin, "side": [values] small markers beside it,
             "side_dx": mm offset of the side markers (default -1.6 for filled, +1.6 for open), "tag": any}
    Items of a group sit symmetrically around the category centre, `2 * item_offset` mm apart.
    Returns one record per item with the violin geometry and the plotted numbers (for _build metadata)."""
    if zero:
        ax.zero()
    cx = ax.centers(len(groups))
    drawn = []
    for gi, (g, xc) in enumerate(zip(groups, cx)):
        items = g["items"]
        n = len(items)
        for j, it in enumerate(items):
            x = xc + (j - (n - 1) / 2) * 2 * item_offset
            filled = it.get("filled", True)
            col, shape = g["color"], g.get("shape", "o")
            seed = it.get("seed", f"{g['label']}|{j}") if it.get("points") else None
            info = ax.violin(x, it["values"], it.get("half", half), col, filled, points_seed=seed)
            iv = it.get("interval")
            if iv is not None:
                if it.get("interval_style", "bar") == "thick":
                    inner = it.get("inner")
                    sc.thick_bar(x, ax.Y(iv[0]), ax.Y(iv[1]), col,
                                 inner=(ax.Y(inner[0]), ax.Y(inner[1])) if inner is not None else None)
                else:
                    sc.ibar(x, ax.Y(iv[0]), ax.Y(iv[1]), dashed=it.get("dashed", not filled))
            if it.get("estimate") is not None:
                sc.marker(x, ax.Y(it["estimate"]), shape, col if filled else "white", r=info["marker_radius_mm"])
            for v in it.get("overlay", []) or []:
                sc.marker(x, ax.Y(v), "o", "white", r=0.36, lw=0.35, draw="black!75")
            side = it.get("side") or []
            sdx = it.get("side_dx", -1.6 if filled else 1.6)
            for k, v in enumerate(side):
                sc.marker(x + sdx + (k - (len(side) - 1) / 2) * 0.55, ax.Y(v), shape, col if filled else "white", r=0.5, lw=0.4)
            drawn.append(dict(group=g["label"], item=j, tag=it.get("tag"), filled=filled, estimate=it.get("estimate"),
                              interval=list(iv) if iv is not None else None,
                              inner=list(it["inner"]) if it.get("inner") is not None else None,
                              overlay=list(map(float, it.get("overlay", []) or [])), side=list(map(float, side)),
                              violin=info))
    return drawn
