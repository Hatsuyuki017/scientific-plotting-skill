r"""Grouped circular stacked bar template (Krill ICES JMS Figure 6; Code/S16/S16_E19/figure6_ring.py).

中文：分组环状分位带条形图模版（Krill 投稿图 Fig 6）。每条按分位数分四段堆叠，零圆内外表示正负，半径可为带符号对数或线性，带组弧、组名、段宽数字与中心图例。

Grammar of the template:
  - each bar is one signed quantity drawn as stacked quantile bands (default 2.5-25, 25-50, 50-75, 75-97.5%), so the
    bar spans the 95% interval and the boundary between bands 2 and 3 is the median;
  - a grey zero circle; bars run outward for positive and inward for negative values on a signed logarithmic radius
    r = R0 + KD * sign(x) * log10(1 + |x| / c)   (or a linear radius r = R0 + KD * x when c is None);
  - dotted reference circles labelled in the top gap; bars are grouped (one arc and an inner-ring name per group),
    with a wider gap at the top for the scale;
  - band fills: the Figure 3-5 blue, purple and amber plus a light pink, semi-transparent with a solid outline of the
    same colour; each band labelled with its width where the label fits (one orientation per bar), on an opaque tint;
  - bar labels radial outside the bar (or the zero circle), flipped to stay upright; an optional dagger marks a flag;
  - centre key: band swatches with names, a key title and the scale title.

Usage:
    sc, drawn = ring_chart(bars, group_labels, log_c=0.1, mm_per_decade=10, scale_ticks=[-50, -10, -1, 1, 10])
    tikzscene.export_scene(sc, out_dir, figure_id, caption)
"""
from __future__ import annotations

import math

from tikzscene import PALETTE3, PINK, Scene, text_width_mm

BAND_HEX = PALETTE3 + [PINK]
BAND_OPACITY = [0.32, 0.42, 0.45, 0.50]
BAND_NAMES = [r"$2.5$--$25\%$", r"$25$--$50\%$", r"$50$--$75\%$", r"$75$--$97.5\%$"]
PROBS = [0.025, 0.25, 0.5, 0.75, 0.975]


def _tint(hexv: str, opacity: float) -> str:
    return "%02X%02X%02X" % tuple(round(255 - opacity * (255 - int(hexv[i:i + 2], 16))) for i in (0, 2, 4))


def _upright(angle: float) -> float:
    a = angle % 360
    return a - 180 if 90 < a < 270 else a


def ring_chart(bars: list[dict], group_labels: list[str], *, W: float = 183.0, H: float = 169.0,
               cx: float | None = None, cy: float | None = None, r0: float = 52.0, mm_per_decade: float = 10.0,
               log_c: float | None = 0.1, mm_per_unit: float | None = None, scale_ticks=(-50, -10, -1, 1, 10),
               gap_top: float = 16.0,
               gap_group: float = 4.0, bar_fraction: float = 0.80, cell_pt: float = 5.0, label_pt: float = 6.5,
               band_hex=None, band_opacity=None, band_names=None, key_title: str = "Quantile",
               scale_title: str = "", label_decimals=(1, 2), key_inner_mm: float = 18.0, max_outer_mm: float | None = None):
    """bars: [{"group": int, "label": str (LaTeX), "q": [5 band edges in display units, ascending], "flag": bool}]
    in drawing order (clockwise from the top gap). Radius: signed log with `log_c` and `mm_per_decade` (Fig. 6), or
    linear with log_c=None and `mm_per_unit` (for effects spanning tens of units, where the log radius would squeeze the
    largest bars). Returns (Scene, dict with drawn bars, geometry and unlabelled bands)."""
    band_hex = band_hex or BAND_HEX
    band_opacity = band_opacity or BAND_OPACITY
    band_names = band_names or BAND_NAMES
    nb = len(band_hex)
    cx = W / 2 if cx is None else cx
    cy = H / 2 + 5.5 if cy is None else cy
    sc = Scene(W, H)
    tex = [sc.c(h) for h in band_hex]
    tint = [sc.c(_tint(h, o)) for h, o in zip(band_hex, band_opacity)]
    P = lambda ang, r: (cx + r * math.cos(math.radians(ang)), cy + r * math.sin(math.radians(ang)))  # noqa: E731
    if log_c is None:
        k_lin = mm_per_unit if mm_per_unit is not None else mm_per_decade
        R = lambda v: r0 + k_lin * v  # noqa: E731
    else:
        R = lambda v: r0 + mm_per_decade * math.copysign(math.log10(1 + abs(v) / log_c), v)  # noqa: E731
    lo_all = min(b["q"][0] for b in bars)
    hi_all = max(b["q"][-1] for b in bars)
    max_outer = max_outer_mm if max_outer_mm is not None else min(W / 2, cy, H - cy) - 10.0
    if R(lo_all) <= key_inner_mm or R(hi_all) >= max_outer:
        raise ValueError(f"radius range {R(lo_all):.1f}-{R(hi_all):.1f} mm does not fit between the centre key "
                         f"({key_inner_mm} mm) and the labels ({max_outer:.1f} mm): adjust r0, mm_per_decade or log_c")
    ngroups = len(group_labels)
    slot = (360.0 - gap_top - gap_group * (ngroups - 1)) / len(bars)
    half = bar_fraction * slot / 2
    for v in scale_ticks:
        sc.add(fr"\draw[black!30,line width=0.4pt,dash pattern=on 0.6pt off 1.2pt] ({cx},{cy}) circle[radius={R(v):.3f}mm];")
    drawn, labels, group_nodes = [], [], []
    angle = 90 - gap_top / 2
    for g in range(ngroups):
        members = [b for b in bars if b["group"] == g]
        if not members:
            raise ValueError(f"group {g} has no bars")
        start = angle
        for b in members:
            mid = angle - slot / 2
            a0, a1 = mid + half, mid - half
            q = list(b["q"])
            if any(q[k] > q[k + 1] for k in range(len(q) - 1)):
                raise ValueError(f"band edges not ascending for bar {b['label']}")
            cells = []
            for k in range(nb):
                r1, r2 = R(q[k]), R(q[k + 1])
                path = (f"({P(a0, r1)[0]:.3f},{P(a0, r1)[1]:.3f}) -- ({P(a0, r2)[0]:.3f},{P(a0, r2)[1]:.3f}) "
                        f"arc[start angle={a0:.4f},end angle={a1:.4f},radius={r2:.3f}mm] -- "
                        f"({P(a1, r1)[0]:.3f},{P(a1, r1)[1]:.3f}) arc[start angle={a1:.4f},end angle={a0:.4f},radius={r1:.3f}mm] -- cycle")
                sc.add(fr"\fill[{tex[k]},fill opacity={band_opacity[k]}] {path};")
                sc.add(fr"\draw[{tex[k]},line width=0.45pt,line join=round] {path};")
                width = q[k + 1] - q[k]
                lab = f"{width:.{label_decimals[0]}f}" if width >= 1 else f"{width:.{label_decimals[1]}f}"
                rm = (r1 + r2) / 2
                tw, th = text_width_mm(lab, cell_pt), cell_pt * 0.72 * 25.4 / 72
                arc = 2 * rm * math.sin(math.radians(half))
                fit_across = (r2 - r1) >= th + 0.7 and arc >= tw + 1.0
                fit_along = (r2 - r1) >= tw + 0.9 and arc >= th + 1.0
                cells.append(dict(band=band_names[k], lower=q[k], upper=q[k + 1], width=width, label=None,
                                  orientation=None, _fit=dict(across=fit_across, along=fit_along), _pos=P(mid, rm), _lab=lab))
            pref = "across" if abs(math.sin(math.radians(mid))) >= math.sqrt(0.5) else "along"
            alt = "along" if pref == "across" else "across"
            n = {o: sum(c["_fit"][o] for c in cells) for o in (pref, alt)}
            orient = pref if n[pref] >= n[alt] else alt
            for k, c in enumerate(cells):
                if c["_fit"][orient]:
                    c["label"], c["orientation"] = c["_lab"], orient
                    labels.append((c["_pos"], c["_lab"], _upright(mid - 90) if orient == "across" else _upright(mid), tint[k]))
                for key_ in ("_fit", "_pos", "_lab"):
                    c.pop(key_)
            rlab = max(R(q[-1]), r0 + 1.0) + 1.6
            name = b["label"] + (r"$^{\dagger}$" if b.get("flag") else "")
            a = round(mid % 360, 6)
            flip = 90 < a < 270
            x, y = P(mid, rlab)
            rot = round(a - 180 if flip else a, 3)
            sc.add(fr"\node[anchor={'east' if flip else 'west'},rotate={rot},fill=white,inner sep=0.3mm,"
                   fr"font=\sffamily\fontsize{{{label_pt}}}{{{label_pt * 1.2:.2f}}}\selectfont] at ({x:.3f},{y:.3f}) {{{name}}};")
            sc.inv.append(dict(latex=name, role="bar_label", mm=[round(x, 3), round(y, 3)], pt=label_pt, rotate=rot))
            drawn.append(dict({k: v for k, v in b.items() if k != "q"}, q=q, angle_deg=round(mid, 4),
                              half_width_deg=round(half, 4), radii_mm=[round(R(v), 4) for v in q], cells=cells))
            angle -= slot
        end = angle
        rin = min(R(b["q"][0]) for b in members) - 1.4
        sc.add(fr"\draw[black!80,line width=0.5pt] ({P(start - 0.6, rin)[0]:.3f},{P(start - 0.6, rin)[1]:.3f}) "
               fr"arc[start angle={start - 0.6:.4f},end angle={end + 0.6:.4f},radius={rin:.3f}mm];")
        gm = (start + end) / 2
        x, y = P(gm, rin - 1.4)
        compass = ["east", "north east", "north", "north west", "west", "south west", "south", "south east"]
        anchor_ = compass[round((gm % 360) / 45) % 8]
        group_nodes.append(fr"\node[anchor={anchor_},fill=white,inner sep=0.3mm,font=\sffamily\fontsize{{{label_pt}}}{{{label_pt * 1.2:.2f}}}\selectfont] "
                           fr"at ({x:.3f},{y:.3f}) {{{group_labels[g]}}};")
        sc.inv.append(dict(latex=group_labels[g], role="group_label", mm=[round(x, 3), round(y, 3)], pt=label_pt, rotate=0))
        angle -= gap_group
    sc.add(fr"\draw[black!45,line width=0.9pt] ({cx},{cy}) circle[radius={r0}mm];")
    for node in group_nodes:      # group names above the zero circle, so the circle never runs through them
        sc.add(node)
    for (x, y), lab, rot, fillcol in labels:
        sc.add(fr"\node[rotate={rot:.3f},text=black,fill={fillcol},inner sep=0.25mm,"
               fr"font=\sffamily\fontsize{{{cell_pt}}}{{{cell_pt * 1.2:.2f}}}\selectfont] at ({x:.3f},{y:.3f}) {{${lab}$}};")
        sc.inv.append(dict(latex=f"${lab}$", role="band_width", mm=[round(x, 3), round(y, 3)], pt=cell_pt, rotate=rot))
    for v in list(scale_ticks) + [0]:
        s_ = f"${v:g}$"
        sc.add(fr"\node[fill=white,inner sep=0.35mm,font=\sffamily\fontsize{{6}}{{7.2}}\selectfont] at ({cx:.3f},{cy + R(v):.3f}) {{{s_}}};")
        sc.inv.append(dict(latex=s_, role="scale_tick", mm=[cx, round(cy + R(v), 3)], pt=6.0, rotate=0))
    top = cy + 7.0
    if scale_title:
        sc.text(cx, top - 3.6 * (nb - 1) - 5.2, scale_title, "scale_title", "base", 7.0)
    sc.text(cx - 7.4, top + 2.4, key_title, "legend_title", "base west", 6.5)
    for k in range(nb):
        y = top - 3.6 * k
        box = f"({cx - 7.4:.3f},{y - 1.1:.3f}) rectangle ({cx - 5.2:.3f},{y + 1.1:.3f})"
        sc.add(fr"\fill[{tex[k]},fill opacity={band_opacity[k]}] {box};")
        sc.add(fr"\draw[{tex[k]},line width=0.45pt] {box};")
        sc.text(cx - 4.2, y - 0.85, band_names[k], "legend", "base west", 6.5)
    geometry = dict(centre_mm=[cx, cy], zero_radius_mm=r0, mm_per_decade=mm_per_decade, signed_log_c=log_c,
                    mm_per_unit=mm_per_unit,
                    radius_rule=("R0 + KD*sign(x)*log10(1+|x|/c)" if log_c is not None else "R0 + k*x"),
                    gap_top_deg=gap_top, gap_group_deg=gap_group, bar_fraction=bar_fraction, band_label_pt=cell_pt,
                    slot_deg=round(slot, 4))
    return sc, dict(bars=drawn, geometry=geometry,
                    unlabelled=[(d["label"], c["band"]) for d in drawn for c in d["cells"] if c["label"] is None])
