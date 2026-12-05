r"""Millimetre TikZ scene for figures drawn directly from data (violins, ring charts, schematics).

中文：以毫米为坐标的 TikZ 场景，用于直接由数据生成的图（小提琴图、环状图、示意图）。几何、配色、线宽、符号、重抽样点与图例画法取自 Krill 投稿图 Fig 4–6 的脚本，导出走 pubfig 的 XeLaTeX 四格式链。

Generalised from the Krill workspace script Code/S16/S16_E19/figure45_violin.py (Scene, Axis, kde; ICES JMS
Figures 4-5) and Code/S16/S16_E19/figure6_ring.py (Figure 6). The geometry, colours, line widths, marker shapes,
replicate stipple and legend glyphs are those of the submitted figures; only the data binding was removed.

Every string is a TikZ node typeset by XeLaTeX with the pubfig preamble (text font and unicode-math), so all numbers
and symbols are real LaTeX. Export goes through pubfig.export_tikz_package (PDF via xdvipdfmx, SVG via dvisvgm with
editable text, PNG/TIFF at 600 dpi from the PDF).
"""
from __future__ import annotations

import re
import zlib

import numpy as np

import pubfig as pf

# Krill Figures 3-6 palette: blue and purple from Figure 3, muted amber E08E2B for the third layer (CIELAB dE >= 86
# from the other two, >= 46 under simulated deuteranopia, protanopia and tritanopia; L* 66), pink for a fourth band.
PALETTE3 = ["2C7FB8", "A184BC", "E08E2B"]
PINK = "E48AA0"
# Fill opacities chosen so that the filled tints have similar lightness (relative luminance about 0.6-0.65); filled vs
# open then stays readable in greyscale.
FILL_OPACITY = {"2C7FB8": 0.32, "A184BC": 0.42, "E08E2B": 0.45, "E48AA0": 0.50}
DEFAULT_FILL_OPACITY = 0.32
SHAPES3 = ["o", "^", "D"]
POINT_HEX = "8C8C8C"       # grey replicate points, semi-transparent so density shows as crowding
POINT_OPACITY = 0.6
POINT_R = 0.08             # mm
POINT_SPREAD = 0.96        # constant-width band: this share of the violin's widest half-width
POINT_CHUNK = 250
ZERO_HEX = "9A9A9A"
GRID = 240
SMALL_VIOLIN_MM = 5.0      # estimate symbols shrink on violins shorter than this, so the shape stays visible

_HEX = re.compile(r"^#?[0-9A-Fa-f]{6}$")
# Arial advance widths (1/1000 em) for an approximate text width; used only for spacing legends and fitting labels.
_AW = dict(zip(" !\"#$%&'()*+,-./0123456789:;<=>?", [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278,
                                                       333, 278, 278] + [556] * 10 + [278, 278, 584, 584, 584, 556]))
_AW.update({c: 667 for c in "ABEKPSVXY"}, **{c: 722 for c in "CDHNRUw"}, **{c: 778 for c in "GOQ"},
           **{c: 611 for c in "FTZ"}, **{"I": 278, "J": 500, "L": 556, "M": 833, "W": 944, "m": 833},
           **{c: 556 for c in "abdeghnopqu"}, **{c: 500 for c in "cksvxyz"}, **{c: 222 for c in "ijl"},
           **{"f": 278, "r": 333, "t": 278})


def text_width_mm(latex: str, pt: float) -> float:
    """Approximate rendered width of a short LaTeX label (Arial metrics)."""
    s = re.sub(r"\\(mathrm|text|textbf|mathbf|mathit)\{([^}]*)\}", r"\2", latex)
    s = re.sub(r"\\[a-zA-Z]+", "x", s)
    s = re.sub(r"[{}$^_]", "", s).replace("--", "-")
    return sum(_AW.get(ch, 556) for ch in s) / 1000 * pt * 25.4 / 72


def kde_scott(values, grid: int = GRID):
    """Gaussian kernel density, Scott bandwidth (SD * n^-1/5), on `grid` points from min to max, scaled to max 1.
    Densities are not extended beyond the value range (violins are cut at the extreme values)."""
    v = np.sort(np.asarray(values, float))
    n = v.size
    sd = v.std(ddof=1) if n > 1 else 0.0
    if n < 2 or sd == 0:
        return np.array([v[0], v[-1]]), np.array([1.0, 1.0]), dict(n=int(n), kernel="none (constant values)",
                                                                   min=float(v[0]), max=float(v[-1]))
    bw = sd * n ** (-0.2)
    y = np.linspace(v[0], v[-1], grid)
    dens = np.zeros(grid)
    for chunk in np.array_split(v, max(1, n // 2000)):
        z = (y[:, None] - chunk[None, :]) / bw
        dens += np.exp(-0.5 * z * z).sum(1)
    dens /= n * bw * np.sqrt(2 * np.pi)
    return y, dens / dens.max(), dict(n=int(n), kernel="gaussian", bandwidth=float(bw), bandwidth_rule="Scott (SD * n^-1/5)",
                                      min=float(v[0]), max=float(v[-1]), mean=float(v.mean()),
                                      median=float(np.median(v)), grid_points=grid, truncation="value range")


def num(v: float, nd: int) -> str:
    s = f"{v:.{nd}f}"
    if float(s) == 0:
        s = s.lstrip("-")
    return f"${s}$"


class Scene:
    """A W x H mm TikZ picture with a text inventory (every node's LaTeX source, role, size)."""

    def __init__(self, W: float, H: float):
        self.W, self.H, self.tex, self.inv, self.colors = W, H, [], [], {}

    # colours: 6-digit hex is registered as \definecolor; any other string is used as an xcolor expression
    def c(self, col: str) -> str:
        if _HEX.match(col):
            h = col.lstrip("#").upper()
            self.colors.setdefault("c" + h, h)
            return "c" + h
        return col

    def opacity(self, col: str) -> float:
        return FILL_OPACITY.get(col.lstrip("#").upper(), DEFAULT_FILL_OPACITY) if _HEX.match(col) else DEFAULT_FILL_OPACITY

    def add(self, s: str) -> None:
        self.tex.append(s)

    def text(self, x, y, s, role, anchor="center", size=7.0, bold=False, rotate=0, color=None, fill=None, inner=None):
        font = r"\sffamily" + (r"\bfseries" if bold else "") + r"\fontsize{%g}{%g}\selectfont" % (size, round(size * 1.2, 2))
        opts = f"anchor={anchor}" + (f",rotate={rotate:.3f}" if rotate else "") + (",align=center" if r"\\" in s else "")
        if color:
            opts += f",text={self.c(color)}"
        if fill:
            opts += f",fill={self.c(fill)}"
        if inner is not None:
            opts += f",inner sep={inner}mm"
        self.add(fr"\node[{opts},font={font}] at ({x:.3f},{y:.3f}) {{{s}}};")
        self.inv.append(dict(latex=s, role=role, mm=[round(x, 3), round(y, 3)], pt=size, bold=bold, rotate=rotate))

    def marker(self, x, y, shape, fill, r=1.0, lw=0.5, draw="black"):
        if shape == "o":
            path = f"({x:.3f},{y:.3f}) circle[radius={r:.3f}mm]"
        elif shape == "^":
            path = f"({x:.3f},{y + 1.25 * r:.3f})--({x + 1.15 * r:.3f},{y - 0.8 * r:.3f})--({x - 1.15 * r:.3f},{y - 0.8 * r:.3f})--cycle"
        elif shape == "s":
            path = f"({x - 0.88 * r:.3f},{y - 0.88 * r:.3f}) rectangle ({x + 0.88 * r:.3f},{y + 0.88 * r:.3f})"
        else:  # 'D'
            path = f"({x:.3f},{y + 1.25 * r:.3f})--({x + 1.05 * r:.3f},{y:.3f})--({x:.3f},{y - 1.25 * r:.3f})--({x - 1.05 * r:.3f},{y:.3f})--cycle"
        self.add(fr"\draw[draw={self.c(draw)},fill={self.c(fill)},line width={lw}pt,line join=round] {path};")

    def ibar(self, x, lo, hi, dashed=False, cap=0.75, lw=0.65):
        """Black interval bar with end caps (solid, or dashed for the secondary condition)."""
        dash = ",dash pattern=on 1.5pt off 1.0pt" if dashed else ""
        self.add(fr"\draw[black,line width={lw}pt{dash}] ({x:.3f},{lo:.3f})--({x:.3f},{hi:.3f});")
        if cap:
            for y in (lo, hi):
                self.add(fr"\draw[black,line width=0.55pt] ({x - cap:.3f},{y:.3f})--({x + cap:.3f},{y:.3f});")

    def thick_bar(self, x, lo, hi, col, inner=None):
        """Thick full-colour bar (e.g. adjusted interval) with an optional white line inside (e.g. pointwise 95%)."""
        self.add(fr"\draw[{self.c(col)},line width=2.4pt] ({x:.3f},{lo:.3f})--({x:.3f},{hi:.3f});")
        if inner is not None:
            self.add(fr"\draw[white,line width=0.7pt] ({x:.3f},{inner[0]:.3f})--({x:.3f},{inner[1]:.3f});")

    def stipple(self, coords):
        """Grey replicate points as zero-length round-capped strokes (painted as filled circles in PDF and SVG)."""
        for k in range(0, len(coords), POINT_CHUNK):
            self.add(fr"\draw[{self.c(POINT_HEX)},draw opacity={POINT_OPACITY},line width={2 * POINT_R}mm,line cap=round] " +
                     " ".join(f"({a:.2f},{b:.2f})--({a:.2f},{b:.2f})" for a, b in coords[k:k + POINT_CHUNK]) + ";")

    # legend glyphs: labels share one baseline; key glyphs are centred 0.85 mm above it (7 pt cap middle)
    def legend_text(self, x, y, label, size=7.0):
        self.text(x, y - 0.85, label, "legend", "base west", size)

    def legend_violin(self, x, y, filled, label, col="black!70", points=False):
        t = np.linspace(-1, 1, 41)
        f = np.exp(-0.5 * (t / 0.45) ** 2)
        pts = [(x + 1.25 * fi, y + 1.7 * ti) for ti, fi in zip(t, f)] + [(x - 1.25 * fi, y + 1.7 * ti) for ti, fi in zip(t[::-1], f[::-1])]
        path = "--".join(f"({a:.3f},{b:.3f})" for a, b in pts) + "--cycle"
        if points:
            rng = np.random.default_rng(7)
            a_, b_ = rng.uniform(-1, 1, 70), np.clip(rng.normal(0, 0.42, 70), -1, 1)
            self.stipple([(x + POINT_SPREAD * 1.25 * a, y + 1.7 * b) for a, b in zip(a_, b_)])
        if filled:
            self.add(fr"\fill[{self.c(col)},fill opacity={self.opacity(col)}] {path};")
        self.add(fr"\draw[{self.c(col)},line width=0.6pt] {path};")
        self.legend_text(x + 2.2, y, label)
        return x + 2.2 + text_width_mm(label, 7.0)

    def legend_bar(self, x, y, filled, label, col="black!70"):
        box = f"({x - 1.2:.3f},{y - 1.2:.3f}) rectangle ({x + 1.2:.3f},{y + 1.2:.3f})"
        if filled:
            self.add(fr"\fill[{self.c(col)},fill opacity={self.opacity(col)}] {box};")
        self.add(fr"\draw[{self.c(col)},line width=0.6pt] {box};")
        self.legend_text(x + 2.2, y, label)
        return x + 2.2 + text_width_mm(label, 7.0)

    def legend_markers(self, x, y, items, label):
        """Small symbols side by side (e.g. filled and open fold markers) followed by one label."""
        for j, (shape, fill) in enumerate(items):
            self.marker(x + 1.6 * j, y, shape, fill, r=0.5, lw=0.4)
        x2 = x + 1.6 * (len(items) - 1) + 1.4
        self.legend_text(x2, y, label)
        return x2 + text_width_mm(label, 7.0)

    def legend_row(self, x, y, entries, gap=4.0):
        """entries: dicts with kind 'violin' (filled, label, points, col), 'bar' (filled, label, col) or 'markers'
        (items, label). Glyphs are placed left to right with `gap` mm between entries."""
        for e in entries:
            if e["kind"] == "violin":
                end = self.legend_violin(x, y, e.get("filled", True), e["label"], e.get("col", "black!70"), e.get("points", False))
            elif e["kind"] == "bar":
                end = self.legend_bar(x, y, e.get("filled", True), e["label"], e.get("col", "black!70"))
            else:
                end = self.legend_markers(x, y, e["items"], e["label"])
            x = end + gap + 1.25
        return x

    def panel(self, x, baseline, letter):
        self.text(x, baseline, letter, "panel", "base west", 9.5, True)

    def body(self) -> str:
        # the trailing % matters: a line end after \definecolor is a space token that widens the page by ~1 mm
        cols = "".join(r"\definecolor{%s}{HTML}{%s}" % (k, v) for k, v in sorted(self.colors.items())) + "%"
        head = [cols, r"\begin{tikzpicture}[x=1mm,y=1mm,inner sep=0,outer sep=0,text=black!90]%",
                fr"\path[use as bounding box] (0,0) rectangle ({self.W},{self.H});"]
        return "\n".join(head + self.tex + [r"\end{tikzpicture}"]) + "\n"

    def inventory(self) -> list[dict]:
        return [{"text": t["latex"], "fontsize": t["pt"], "role": t["role"]} for t in self.inv]


class Axis:
    """Vertical value axis with category positions (x in mm, y in data units)."""

    def __init__(self, sc: Scene, x0, y0, w, h, lim, ticks, nd):
        self.sc, self.x0, self.y0, self.w, self.h, self.lim, self.ticks, self.nd = sc, x0, y0, w, h, lim, ticks, nd

    def Y(self, v):
        lo, hi = self.lim
        if not (lo - 1e-12 <= v <= hi + 1e-12):
            raise ValueError(f"value {v} outside axis limits {self.lim}: widen the limits, never clip data silently")
        return self.y0 + (v - lo) / (hi - lo) * self.h

    def centers(self, k=3):
        return [self.x0 + self.w * (2 * i + 1) / (2 * k) for i in range(k)]

    def zero(self):
        y = self.Y(0.0)
        self.sc.add(fr"\draw[{self.sc.c(ZERO_HEX)},line width=0.5pt] ({self.x0:.3f},{y:.3f})--({self.x0 + self.w:.3f},{y:.3f});")

    def frame(self, ylabel, ylabel_dx, cats, xtitle=None):
        sc, x0, y0, w, h = self.sc, self.x0, self.y0, self.w, self.h
        sc.add(fr"\draw[black!85,line width=0.6pt] ({x0:.3f},{y0 + h:.3f})--({x0:.3f},{y0:.3f})--({x0 + w:.3f},{y0:.3f});")
        for t in self.ticks:
            y = self.Y(t)
            sc.add(fr"\draw[black!85,line width=0.55pt] ({x0:.3f},{y:.3f})--({x0 - 1.0:.3f},{y:.3f});")
            sc.text(x0 - 1.6, y, num(t, self.nd), "ytick", "east")
        for x, s in cats:
            sc.add(fr"\draw[black!85,line width=0.55pt] ({x:.3f},{y0:.3f})--({x:.3f},{y0 - 0.9:.3f});")
            sc.text(x, y0 - 1.6, s, "xcategory", "north")
        if xtitle:
            sc.text(x0 + w / 2, y0 - 5.6, xtitle, "xaxis", "north", 7.5)
        sc.text(x0 - ylabel_dx, y0 + h / 2, ylabel, "yaxis", "center", 7.5, rotate=90)

    def violin(self, xc, values, half, col, filled, points_seed=None):
        """Violin scaled to its own maximum half-width `half` (mm), cut at the extreme values; optional grey
        replicate stipple across a constant band (density shows as crowding; horizontal position carries nothing)."""
        sc = self.sc
        y, f, info = kde_scott(values)
        if points_seed is not None:
            v = np.asarray(values, float)
            seed = zlib.crc32(str(points_seed).encode())
            u = np.random.default_rng(seed).uniform(-1.0, 1.0, v.size)
            sc.stipple([(a, self.Y(b)) for a, b in zip(xc + u * POINT_SPREAD * half, v)])
            info["points"] = dict(n=int(v.size), seed_key=str(points_seed), seed=int(seed), colour="#" + POINT_HEX,
                                  opacity=POINT_OPACITY, radius_mm=POINT_R, spread=POINT_SPREAD)
        pts = [(xc + half * fi, self.Y(yi)) for yi, fi in zip(y, f)] + [(xc - half * fi, self.Y(yi)) for yi, fi in zip(y[::-1], f[::-1])]
        path = "--".join(f"({a:.3f},{b:.3f})" for a, b in pts) + "--cycle"
        if filled:
            sc.add(fr"\fill[{sc.c(col)},fill opacity={sc.opacity(col)}] {path};")
        sc.add(fr"\draw[{sc.c(col)},line width=0.6pt,line join=round] {path};")
        height = self.Y(info["max"]) - self.Y(info["min"])
        info.update(x_mm=round(xc, 3), half_width_mm=half, colour=col, filled=filled,
                    height_mm=round(height, 3), marker_radius_mm=0.6 if height < SMALL_VIOLIN_MM else 1.0)
        return info

    def bar(self, xc, value, half, col, filled):
        sc = self.sc
        xa, xb, ya, yb = xc - half, xc + half, self.Y(0.0), self.Y(value)
        if filled:
            sc.add(fr"\fill[{sc.c(col)},fill opacity={sc.opacity(col)}] ({xa:.3f},{ya:.3f}) rectangle ({xb:.3f},{yb:.3f});")
        sc.add(fr"\draw[{sc.c(col)},line width=0.6pt] ({xa:.3f},{ya:.3f}) rectangle ({xb:.3f},{yb:.3f});")


def export_scene(sc: Scene, out_dir, figure_id: str, caption: str, extra_meta: dict | None = None) -> dict:
    """Four-format package from the scene (exact W x H mm page) through pubfig's XeLaTeX chain."""
    return pf.export_tikz_package(sc.body(), out_dir, figure_id, caption, border_pt=0.0,
                                  extra_meta={"scene_mm": [sc.W, sc.H], **(extra_meta or {})},
                                  text_inventory=sc.inventory())
