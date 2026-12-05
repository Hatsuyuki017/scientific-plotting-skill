r"""Clustered correlation-matrix template (Krill workspace Code/figure_standard/entries/catch_cor_mat_clus.py, redrawn
from Code/Catch-Cor-Mat-Clus.py after the authors' template Plotting Templates/Correlation/Cor-Mat-Clus).

中文：聚类相关矩阵模版（Cor-Mat-Clus，Krill 渔获相关性图）。a 为按聚类排序的气泡矩阵，b 为与目标变量的相关与成对样本量，c 为变量组间平均相关表；附成对 Spearman、BH 校正、平均连接聚类与组均值函数。

Grammar of the template:
  (a) bubble matrix of pairwise rank correlations, rows and columns in the average-linkage cluster order of 1 - rho;
      bubble colour = rho on a diverging blue-white-red scale (#2166ac, #f7f7f7, #b2182b; -1 to 1), bubble area grows
      linearly with |rho| (s = (200|rho| + 20) x (cell / 17.008 pt)^2); light grid; grey crosses where no coefficient;
      black frames around the row and the column of the target variable, whose labels are bold;
  (b) rows aligned with (a): coloured bars of rho with the target (bottom axis, -1 to 1, edge #444444) and thin grey
      bars of the pairwise-complete n (top axis);
  (c) mean signed rho between variable groups printed in a table, cells tinted when |mean| >= 0.3, a dash where a
      group has a single variable (no within-group pair);
  horizontal colour key under (b) with the symbol legend; significance stars are not drawn (q values go to caption).
Statistics helpers reproduce the original computations: pairwise-complete Spearman with a minimum of 30 pairs,
Benjamini-Hochberg q over the target correlations, average linkage with undefined coefficients set to 0 for the
clustering only, and group means over pairs of distinct variables.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap, to_hex
from matplotlib.legend_handler import HandlerTuple
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle

import pubfig as pf
from tikzscene import text_width_mm

CMAP = LinearSegmentedColormap.from_list("cor_cmap", ["#2166ac", "#f7f7f7", "#b2182b"])
ORIG_CELL_PT = 17.008
TINT_THRESHOLD = 0.3
MIN_PAIRS = 30


def _over_white(hex_colour: str, alpha: float = 0.35) -> str:
    rgb = np.array([int(hex_colour[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return to_hex(alpha * rgb + (1 - alpha) * 1.0)


TINT_POS, TINT_NEG, TINT_NAN = _over_white("#b2182b"), _over_white("#2166ac"), _over_white("#f2f2f2")
N_BAR_GREY = _over_white("#9a9a9a", 0.5)
RHO_BAR_EDGE = "#444444"
CELL_EDGE = "#D0D0D0"
MISSING_GREY = pf.NEUTRAL["mid"]


# ----------------------------------------------------------------------------- statistics
def pairwise_spearman(df: pd.DataFrame, min_pairs: int = MIN_PAIRS):
    """rho, unadjusted p and pairwise-complete n for every pair of columns (rho NaN if n < min_pairs or constant)."""
    from scipy import stats
    cols = list(df.columns)
    k = len(cols)
    R = np.full((k, k), np.nan)
    Pm = np.full((k, k), np.nan)
    N = np.zeros((k, k), int)
    for i in range(k):
        for j in range(i, k):
            m = df[cols[i]].notna() & df[cols[j]].notna()
            n = int(m.sum())
            N[i, j] = N[j, i] = n
            if n >= min_pairs and df.loc[m, cols[i]].nunique() > 1 and df.loc[m, cols[j]].nunique() > 1:
                r, p = stats.spearmanr(df.loc[m, cols[i]], df.loc[m, cols[j]])
                R[i, j] = R[j, i] = r
                Pm[i, j] = Pm[j, i] = p
    f = lambda a: pd.DataFrame(a, index=cols, columns=cols)  # noqa: E731
    return f(R), f(Pm), f(N)


def bh(p: np.ndarray) -> np.ndarray:
    """Benjamini-Hochberg adjusted q values (NaN kept)."""
    p = np.asarray(p, float)
    q = np.full_like(p, np.nan)
    ok = ~np.isnan(p)
    pv = p[ok]
    m = pv.size
    order = np.argsort(pv)
    ranked = pv[order] * m / np.arange(1, m + 1)
    ranked = np.minimum.accumulate(ranked[::-1])[::-1]
    out = np.empty(m)
    out[order] = np.minimum(ranked, 1.0)
    q[ok] = out
    return q


def cluster_order(rho: pd.DataFrame) -> list[str]:
    """Average-linkage leaf order on the distance 1 - rho (undefined coefficients count as rho = 0)."""
    from scipy.cluster.hierarchy import leaves_list, linkage
    from scipy.spatial.distance import squareform
    D = 1 - rho.fillna(0.0).to_numpy()
    np.fill_diagonal(D, 0.0)
    D = (D + D.T) / 2
    return [rho.index[i] for i in leaves_list(linkage(squareform(D, checks=False), method="average"))]


def group_means(rho: pd.DataFrame, groups: dict[str, list[str]]) -> pd.DataFrame:
    """Mean signed rho over pairs of distinct variables between (or within) groups; NaN where no pair exists."""
    names = list(groups)
    M = pd.DataFrame(np.nan, index=names, columns=names)
    for a in names:
        for b in names:
            vals = [rho.loc[i, j] for i in groups[a] for j in groups[b] if i != j and not np.isnan(rho.loc[i, j])]
            M.loc[a, b] = float(np.mean(vals)) if vals else np.nan
    return M


# ----------------------------------------------------------------------------- figure
def corr_figure(rho: pd.DataFrame, n: pd.DataFrame, target: str, labels: dict[str, str], gmeans: pd.DataFrame | None = None,
                *, W: float = pf.WIDTH_DOUBLE_MM, cell_mm: float | None = None, fs: float = 7.0, n_ticks=None,
                n_label: str = r"Pairwise complete $n$", rho_label: str = r"Spearman $\rho$",
                target_label: str | None = None, group_labels: dict[str, str] | None = None, bar_label: str | None = None):
    """rho, n: square DataFrames already in plotting (cluster) order; labels: column -> LaTeX label.
    Returns (fig, geometry dict)."""
    order = list(rho.index)
    k_t = order.index(target)
    nv = len(order)
    lab = [labels.get(c, pf.tex_escape(c)) for c in order]
    longest = max(text_width_mm(s, fs) for s in lab)
    A_X0 = longest + 3.0
    B_GAP, B_MIN = 4.0, 50.0
    CELL = cell_mm or min(5.0, (W - 2.0 - A_X0 - B_GAP - B_MIN) / nv)
    A = nv * CELL
    TOP, LAB_A, GAP, BOT = 10.5, longest + 3.5, 1.5, 0.5
    ng = 0 if gmeans is None else len(gmeans)
    glab = [] if gmeans is None else [(group_labels or {}).get(g, pf.tex_escape(g)) for g in gmeans.index]
    C_CW, C_CH = 7.4, 3.8
    glong = max((text_width_mm(s, fs) for s in glab), default=0.0)
    LAB_C = (glong * 0.71 + 4.0) if ng else 0.0
    C_X0 = glong + 3.0
    H = TOP + A + LAB_A + (GAP + ng * C_CH + LAB_C if ng else 12.0) + BOT
    fig = pf.new_figure(W, H)
    mm = lambda x, y, w, h: fig.add_axes([x / W, y / H, w / W, h / H])  # noqa: E731
    a_y0 = H - TOP - A
    C = rho.to_numpy(float)

    ax = mm(A_X0, a_y0, A, A)
    seg = [[(x - 0.5, -0.5), (x - 0.5, nv - 0.5)] for x in range(nv + 1)] + [[(-0.5, y - 0.5), (nv - 0.5, y - 0.5)] for y in range(nv + 1)]
    ax.add_collection(LineCollection(seg, colors="#E5E5E5", linewidths=0.25, zorder=0))
    rr, cc = np.meshgrid(np.arange(nv), np.arange(nv), indexing="ij")
    ok = ~np.isnan(C)
    scale = (CELL / 25.4 * 72 / ORIG_CELL_PT) ** 2
    sc = ax.scatter(cc[ok], rr[ok], s=(np.abs(C[ok]) * 200 + 20) * scale, c=C[ok], cmap=CMAP, vmin=-1, vmax=1,
                    edgecolors="white", linewidths=0.15, zorder=5)
    if (~ok).any():
        ax.scatter(cc[~ok], rr[~ok], s=7.0, marker="x", color=MISSING_GREY, linewidths=0.5, zorder=5)
    ax.add_patch(Rectangle((-0.5, k_t - 0.5), nv, 1, fill=False, edgecolor="#111111", linewidth=0.8, zorder=8))
    ax.add_patch(Rectangle((k_t - 0.5, -0.5), 1, nv, fill=False, edgecolor="#111111", linewidth=0.8, zorder=8))
    ax.set_xlim(-0.5, nv - 0.5)
    ax.set_ylim(nv - 0.5, -0.5)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(True)
    bold = [r"\textbf{%s}" % s if c == target else s for s, c in zip(lab, order)]
    ax.set_xticks(range(nv))
    ax.set_yticks(range(nv))
    ax.set_xticklabels(bold, rotation=90, ha="right", va="center", rotation_mode="anchor", fontsize=fs)
    ax.set_yticklabels(bold, fontsize=fs)
    ax.tick_params(length=1.5, width=0.45, pad=2.4)
    pf.panel_label(ax, "a", x=0.6 / W, y=(H - 3.6) / H, transform=fig.transFigure)

    b_x0 = A_X0 + A + B_GAP
    b_w = W - 2.0 - b_x0
    axb = mm(b_x0, a_y0, b_w, A)
    r_t = C[k_t]
    nn = n.iloc[k_t].to_numpy(float)
    y = np.arange(nv)
    rt = np.nan_to_num(r_t)
    axb.barh(y - 0.12, rt, height=0.52, color=CMAP((rt + 1) / 2), edgecolor=RHO_BAR_EDGE, linewidth=0.3, zorder=3)
    axb.axvline(0, color="#333333", linewidth=0.6, zorder=4)
    axb.set_xlim(-1.05, 1.05)
    axb.set_xticks([-1, -0.5, 0, 0.5, 1])
    axb.xaxis.set_major_formatter(pf.fixed_math_formatter(1))
    axb.set_ylim(nv - 0.5, -0.5)
    axb.set_yticks(y)
    axb.set_yticklabels([])
    axb.tick_params(axis="y", length=1.5, width=0.45)
    bar_label = bar_label or (rho_label + " with " + (target_label or labels.get(target, target)))
    axb.set_xlabel(bar_label)
    axn = axb.twiny()
    axn.barh(y + 0.30, nn, height=0.20, color=N_BAR_GREY, linewidth=0, zorder=2)
    axn.set_xlim(0, nn.max() * 1.05)
    axn.set_ylim(nv - 0.5, -0.5)
    if n_ticks is not None:
        axn.set_xticks(n_ticks)
    axn.xaxis.set_major_formatter(pf.integer_math_formatter())
    axn.spines["top"].set_visible(True)
    for sp in ("right", "bottom", "left"):
        axn.spines[sp].set_visible(False)
    axn.set_xlabel(n_label)
    pf.panel_label(axb, "b", x=(b_x0 - 3.6) / W, y=(H - 3.6) / H, transform=fig.transFigure)
    h_rho = (Patch(facecolor=CMAP(0.2), edgecolor=RHO_BAR_EDGE, linewidth=0.3), Patch(facecolor=CMAP(0.8), edgecolor=RHO_BAR_EDGE, linewidth=0.3))
    fig.legend([h_rho, Patch(facecolor=N_BAR_GREY, edgecolor="none")], [axb.get_xlabel(), n_label], loc="upper left",
               bbox_to_anchor=(b_x0 / W, (a_y0 - 8.4) / H), ncol=1, handlelength=1.8, handleheight=0.8, borderaxespad=0.0,
               handler_map={tuple: HandlerTuple(ndivide=None, pad=0.0)})

    geo = dict(H=round(H, 2), cell_mm=round(CELL, 3), matrix_mm=round(A, 2), bar_panel_mm=[round(b_x0, 2), round(b_w, 2)],
               bubble_area_scale=round(scale, 5), fs_pt=fs)
    key_x0 = b_x0
    key_w = W - 6.0 - key_x0
    if ng:
        c_h = ng * C_CH
        c_y0 = LAB_C + BOT
        axc = mm(C_X0, c_y0, ng * C_CW, c_h)
        T = gmeans.to_numpy(float)
        for i in range(ng):
            for j in range(ng):
                v = T[i, j]
                if np.isnan(v):
                    face, txt = TINT_NAN, r"\vphantom{0}\textendash{}"
                else:
                    face = "white" if abs(v) < TINT_THRESHOLD else (TINT_POS if v > 0 else TINT_NEG)
                    txt = f"${v:.2f}$"
                axc.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor=face, edgecolor=CELL_EDGE, linewidth=0.3, zorder=0))
                axc.text(j, i, txt, ha="center", va="center", fontsize=fs, color="#111111", zorder=5)
        axc.set_xlim(-0.5, ng - 0.5)
        axc.set_ylim(ng - 0.5, -0.5)
        for sp in ("top", "right"):
            axc.spines[sp].set_visible(True)
        axc.set_xticks(range(ng))
        axc.set_yticks(range(ng))
        axc.set_xticklabels(glab, rotation=45, ha="right", va="center", rotation_mode="anchor")
        axc.set_yticklabels(glab)
        axc.tick_params(length=1.5, width=0.45, pad=2.4)
        pf.panel_label(axc, "c", x=0.6 / W, y=(c_y0 + c_h + 1.2) / H, transform=fig.transFigure)
        cb_y = c_y0 + c_h / 2 + 5.0
        geo.update(inset_cell_mm=(C_CW, C_CH))
    else:
        cb_y = BOT + 8.0
    cax = mm(key_x0, cb_y, key_w, 2.4)
    cb = pf.vector_colorbar(fig, sc, cax=cax, orientation="horizontal")
    cb.set_ticks([-1, -0.5, 0, 0.5, 1])
    cb.ax.xaxis.set_major_formatter(pf.fixed_math_formatter(1))
    cb.ax.tick_params(length=2.0, width=0.5)
    cb.set_label(rho_label)
    handles, names = [], []
    if (~ok).any():
        handles.append(Line2D([], [], ls="", marker="x", ms=2.6, mew=0.5, color=MISSING_GREY))
        names.append("No coefficient")
    if ng:
        T = gmeans.to_numpy(float)
        neg = bool(np.nanmin(T) <= -TINT_THRESHOLD) if np.isfinite(T).any() else False
        pos_patch = Patch(facecolor=TINT_POS, edgecolor=CELL_EDGE, linewidth=0.3)
        if neg:
            handles.append((Patch(facecolor=TINT_NEG, edgecolor=CELL_EDGE, linewidth=0.3), pos_patch))
            names.append(r"Group mean $|\rho| \geq %.1f$" % TINT_THRESHOLD)
        else:
            handles.append(pos_patch)
            names.append(r"Group mean $\rho \geq %.1f$" % TINT_THRESHOLD)
    if handles:
        fig.legend(handles, names, loc="upper left", bbox_to_anchor=(key_x0 / W, (cb_y - 9.6) / H), handlelength=1.8,
                   handleheight=0.8, borderaxespad=0.0, handler_map={tuple: HandlerTuple(ndivide=None, pad=0.0)})
    return fig, geo
