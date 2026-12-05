#!/usr/bin/env python3
"""Titanic demonstrations of the four workspace templates (Krill ICES JMS Figs 3, 4-5, 6 and the Cor-Mat-Clus figure).

中文：用 Titanic 数据演示四套工作区模版（小提琴图、环状分位带条形图、曲线加边缘密度、聚类相关矩阵），caption 为英中双语，数字全部由脚本计算，随机种子固定。

    titanic_violin_bootstrap   tpl_violin   (Fig. 4/5 grammar)   183 mm
    titanic_ring_contrasts     tpl_ring     (Fig. 6 grammar)     183 mm
    titanic_partial_effects    tpl_curves   (Fig. 3 grammar)     183 mm
    titanic_corr_matrix        tpl_corrmatrix (Cor-Mat-Clus)     183 mm

Input: Kaggle "Titanic - Machine Learning from Disaster" train.csv (891 passengers). Every number in the captions is
computed here. Bootstrap and coefficient-draw seeds are fixed, so a rerun reproduces the figures.

    python titanic_templates.py --csv train.csv --out OUTDIR [--only violin ring curves corr]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pubfig as pf  # noqa: E402
import tikzscene as ts  # noqa: E402
from tpl_corrmatrix import bh, cluster_order, corr_figure, group_means, pairwise_spearman  # noqa: E402
from tpl_curves import curve_panels  # noqa: E402
from tpl_ring import ring_chart  # noqa: E402
from tpl_violin import violin_panel  # noqa: E402

CLASSES = [1, 2, 3]
CLASS_LABEL = {1: "1st", 2: "2nd", 3: "3rd"}
B = 2000
DATA_NOTE = ("Data: Kaggle competition \"Titanic - Machine Learning from Disaster\", file train.csv (891 rows, 12 columns), "
             "read from the public copy datasciencedojo/datasets/titanic.csv on GitHub, which has the same rows and columns.")


CLASS_ZH = {1: "头等舱", 2: "二等舱", 3: "三等舱"}
SEX_ZH = {"female": "女性", "male": "男性"}
DATA_ZH = ("数据：Kaggle 竞赛 Titanic - Machine Learning from Disaster 的 train.csv（891 行，12 列），读取自 GitHub 上的"
           "公开副本 datasciencedojo/datasets/titanic.csv，其行列与原文件一致。")


def bilingual(en: str, zh: str) -> str:
    """English caption first, then a line reading 中文 and the Chinese caption (FIGURE_STANDARD section 5)."""
    return en.rstrip() + "\n\n中文\n" + zh.strip()


def load(csv: Path) -> pd.DataFrame:
    df = pd.read_csv(csv)
    assert len(df) == 891 and df.PassengerId.is_unique
    df["female"] = (df.Sex == "female").astype(int)
    df["child"] = np.where(df.Age.isna(), np.nan, (df.Age < 16).astype(float))
    df["family"] = df.SibSp + df.Parch + 1
    df["with_family"] = (df.family > 1).astype(int)
    df["alone"] = 1 - df.with_family
    df["cabin"] = df.Cabin.notna().astype(int)
    df["ticket_group"] = df.groupby("Ticket").Ticket.transform("size")
    for port in "CQS":
        df[f"emb_{port}"] = np.where(df.Embarked.isna(), np.nan, (df.Embarked == port).astype(float))
    df["log_fare"] = np.log10(1 + df.Fare)
    return df


def boot_mean(x: np.ndarray, rng, b=B) -> np.ndarray:
    x = np.asarray(x, float)
    return x[rng.integers(0, x.size, (b, x.size))].mean(1)


def fmt(v, nd=2):
    s = f"{v:.{nd}f}"
    return s.lstrip("-") if float(s) == 0 else s


def nice_lim(lo, hi, step):
    return np.floor(lo / step) * step, np.ceil(hi / step) * step


# ----------------------------------------------------------------------------- violin (Figs 4-5)
def fig_violin(df, out: Path) -> dict:
    rng = np.random.default_rng(20261205)
    sc = ts.Scene(183.0, 71.0)
    y0, h = 12.5, 44.5
    # a: survival proportion by class and sex, bootstrap of passengers within each cell
    ax = ts.Axis(sc, 18.0, y0, 70.0, h, (0.0, 1.0), [0.0, 0.2, 0.4, 0.6, 0.8, 1.0], 1)
    groups, stats_a = [], []
    for i, c in enumerate(CLASSES):
        items = []
        for sex, filled in (("female", True), ("male", False)):
            x = df.loc[(df.Pclass == c) & (df.Sex == sex), "Survived"].to_numpy(float)
            d = boot_mean(x, rng)
            lo, hi = np.quantile(d, [0.025, 0.975])
            items.append(dict(values=d, estimate=x.mean(), interval=(lo, hi), filled=filled, points=True,
                              seed=f"a|{c}|{sex}", tag=sex))
            stats_a.append(dict(cls=c, sex=sex, n=int(x.size), k=int(x.sum()), p=x.mean(), lo=lo, hi=hi))
        groups.append(dict(label=CLASS_LABEL[c], color=ts.PALETTE3[i], shape=ts.SHAPES3[i], items=items))
    drawn_a = violin_panel(sc, ax, groups, item_offset=5.0, half=4.0, zero=False)
    ax.frame("Survival proportion", 11.0, [(x, g["label"]) for x, g in zip(ax.centers(3), groups)], "Passenger class")
    sc.panel(ax.x0 - 16.0, y0 + h + 8.8, "a")
    sc.legend_row(ax.x0 + 2.0, y0 + h + 4.6, [dict(kind="violin", filled=True, label="Female", points=True),
                                              dict(kind="violin", filled=False, label="Male", points=True)])
    # b: difference in mean age, survivors minus non-survivors, stratified bootstrap within class
    aged = df.dropna(subset=["Age"])
    stats_b, items_b = [], []
    for c in CLASSES:
        s1 = aged.loc[(aged.Pclass == c) & (aged.Survived == 1), "Age"].to_numpy(float)
        s0 = aged.loc[(aged.Pclass == c) & (aged.Survived == 0), "Age"].to_numpy(float)
        d = boot_mean(s1, rng) - boot_mean(s0, rng)
        adj = np.quantile(d, [0.05 / 6, 1 - 0.05 / 6])
        pw = np.quantile(d, [0.025, 0.975])
        stats_b.append(dict(cls=c, n1=int(s1.size), n0=int(s0.size), est=s1.mean() - s0.mean(), adj=adj, pw=pw,
                            dmin=d.min(), dmax=d.max()))
        items_b.append((c, d, s1.mean() - s0.mean(), adj, pw))
    lo_b, hi_b = nice_lim(min(s["dmin"] for s in stats_b), max(max(s["dmax"] for s in stats_b), 0.0), 5.0)
    axb = ts.Axis(sc, 111.0, y0, 70.0, h, (lo_b, hi_b), list(np.arange(lo_b, hi_b + 0.1, 5.0)), 0)
    groups_b = [dict(label=CLASS_LABEL[c], color=ts.PALETTE3[i], shape=ts.SHAPES3[i],
                     items=[dict(values=d, estimate=e, interval=tuple(adj), inner=tuple(pw), interval_style="thick",
                                 filled=True, points=True, seed=f"b|{c}")])
                for i, (c, d, e, adj, pw) in enumerate(items_b)]
    drawn_b = violin_panel(sc, axb, groups_b, half=4.0)
    axb.frame("Age difference (years)", 10.0, [(x, g["label"]) for x, g in zip(axb.centers(3), groups_b)], "Passenger class")
    sc.panel(92.0, y0 + h + 8.8, "b")
    sa = "; ".join(f"{CLASS_LABEL[s['cls']]} class {s['sex']}s {s['k']} of {s['n']} (95% interval {fmt(s['lo'])} to {fmt(s['hi'])})" for s in stats_a)
    sb = "; ".join(f"{CLASS_LABEL[s['cls']]} class {fmt(s['est'], 1)} years ({s['n1']} survivors, {s['n0']} non-survivors; "
                   f"98.33% interval {fmt(s['adj'][0], 1)} to {fmt(s['adj'][1], 1)}, 95% interval {fmt(s['pw'][0], 1)} to {fmt(s['pw'][1], 1)})"
                   for s in stats_b)
    caption = (
        "FIGURE\n"
        "Bootstrap distributions of survival and age differences in the Kaggle Titanic training set, drawn with the violin "
        "template of the Krill manuscript (Figs 4 and 5). Colours and symbols identify passenger class (blue circles, 1st; "
        "purple triangles, 2nd; amber diamonds, 3rd). Violins show Gaussian kernel densities of the bootstrap replicates "
        "with Scott's bandwidth, each scaled to its own maximum width and cut at the extreme replicates; grey points behind "
        "the violins are the individual replicates, spread across a band as wide as the violin at its widest, so their "
        "crowding shows the distribution and their horizontal position carries no information.\n"
        f"(a) Proportion of passengers who survived, by class and sex. Filled violins are females and open violins males; "
        f"each holds {B:,} replicates of the cell proportion from resampling the passengers of that cell with replacement. "
        f"Symbols are the observed proportions (coloured for females, white for males) and bars the 95% percentile "
        f"intervals (solid for females, dashed for males). Survivors and passengers: {sa}.\n"
        f"(b) Difference in mean age, survivors minus non-survivors, within each class, for the {len(aged)} passengers with a "
        f"recorded age ({len(df) - len(aged)} without an age are excluded). Each violin holds {B:,} replicates from "
        "resampling survivors and non-survivors separately with replacement. Thick coloured bars are 98.33% percentile "
        "intervals, Bonferroni-adjusted for the three classes, and the white line inside each bar is the pointwise 95% "
        f"interval; the grey line marks zero. Estimates: {sb}.\n"
        "Intervals are bootstrap percentile intervals; the figure is descriptive and the comparisons are not adjusted for "
        "other passenger characteristics. Random seeds are fixed.\n" + DATA_NOTE)
    sa_zh = "；".join(f"{CLASS_ZH[s['cls']]}{SEX_ZH[s['sex']]} {s['n']} 人中 {s['k']} 人生还（95% 区间 {fmt(s['lo'])} 至 {fmt(s['hi'])}）"
                      for s in stats_a)
    sb_zh = "；".join(f"{CLASS_ZH[s['cls']]} {fmt(s['est'], 1)} 岁（生还 {s['n1']} 人，遇难 {s['n0']} 人；98.33% 区间 "
                      f"{fmt(s['adj'][0], 1)} 至 {fmt(s['adj'][1], 1)}，95% 区间 {fmt(s['pw'][0], 1)} 至 {fmt(s['pw'][1], 1)}）"
                      for s in stats_b)
    caption_zh = (
        "Kaggle Titanic 训练集中生还比例与年龄差的 bootstrap 分布，按 Krill 论文小提琴图模版（Fig 4、5）绘制。颜色与符号区分舱位"
        "（蓝色圆点为头等舱，紫色三角为二等舱，琥珀色菱形为三等舱）。小提琴为 bootstrap 重抽样值的高斯核密度，带宽按 Scott 规则，"
        "各自按最大宽度缩放并截止于最极端的重抽样值；小提琴后面的灰点为各次重抽样值，在与小提琴最宽处等宽的带内随机铺开，"
        "疏密反映分布，水平位置不含信息。\n"
        f"(a) 按舱位与性别的生还比例。实心小提琴为女性，空心为男性；每把包含 {B:,} 个重抽样比例，由在该格乘客中有放回抽样得到。"
        "符号为观测比例（女性着色，男性为白色），误差线为 95% 百分位区间（女性实线，男性虚线）。生还人数与乘客数：" + sa_zh + "。\n"
        f"(b) 各舱位内生还者与遇难者的平均年龄之差（生还者减遇难者），基于 {len(aged)} 名有年龄记录的乘客"
        f"（{len(df) - len(aged)} 名无年龄记录者剔除）。每把小提琴包含 {B:,} 个重抽样值，生还者与遇难者分别有放回抽样。"
        "粗色条为按三个舱位做 Bonferroni 调整的 98.33% 百分位区间，色条内的白线为逐点 95% 区间；灰色水平线为零。估计值：" + sb_zh + "。\n"
        "区间均为 bootstrap 百分位区间；本图为描述性结果，比较未对其他乘客特征做调整。随机种子固定。\n" + DATA_ZH)
    return ts.export_scene(sc, out, "titanic_violin_bootstrap", bilingual(caption, caption_zh),
                           extra_meta={"template": "tpl_violin (Krill Figs 4-5)", "drawn": [drawn_a, drawn_b]})


# ----------------------------------------------------------------------------- ring (Fig. 6)
CONTRASTS = [("female", 1, 0, "Female $-$ male"), ("child", 1, 0, "Child $-$ adult"),
             ("with_family", 1, 0, "With family $-$ alone"), ("cabin", 1, 0, "Cabin recorded $-$ not"),
             ("emb_C", 1, 0, "Cherbourg $-$ Southampton")]
FLAG_N = 20


def fig_ring(df, out: Path) -> dict:
    rng = np.random.default_rng(20261206)
    bars, rows = [], []
    for g, (var, a, b_, label) in enumerate(CONTRASTS):
        for c in CLASSES:
            sub = df[df.Pclass == c]
            if var == "emb_C":
                sub = sub[sub.Embarked.isin(["C", "S"])]
            sub = sub.dropna(subset=[var])
            x1 = sub.loc[sub[var] == a, "Survived"].to_numpy(float)
            x0 = sub.loc[sub[var] == b_, "Survived"].to_numpy(float)
            d = 100 * (boot_mean(x1, rng) - boot_mean(x0, rng))
            q = np.quantile(d, [0.025, 0.25, 0.5, 0.75, 0.975])
            flag = min(x1.size, x0.size) < FLAG_N
            bars.append(dict(group=g, label=CLASS_LABEL[c], q=[float(v) for v in q], flag=bool(flag)))
            rows.append(dict(group=label, cls=c, n1=int(x1.size), n0=int(x0.size), est=100 * (x1.mean() - x0.mean()),
                             q=[float(v) for v in q], flag=bool(flag)))
    sc, info = ring_chart(bars, [r[3] for r in CONTRASTS], W=183.0, H=163.0, cy=85.0, r0=42.0, log_c=None,
                          mm_per_unit=0.38, max_outer_mm=76.0, scale_ticks=(-20, 20, 40, 60, 80), key_title="Bootstrap quantile",
                          scale_title=r"$\Delta$ survival (percentage points)", key_inner_mm=22.0)
    nl = len(info["unlabelled"])
    vals = "; ".join(f"{r['group'].replace('$-$', 'minus')}, {CLASS_LABEL[r['cls']]} class: {fmt(r['est'], 1)} "
                     f"(n = {r['n1']} vs {r['n0']}; quantiles {'/'.join(fmt(v, 1) for v in r['q'])})" for r in rows)
    flagged = [f"{r['group'].replace('$-$', 'minus')} in {CLASS_LABEL[r['cls']]} class" for r in rows if r["flag"]]
    caption = (
        "FIGURE\n"
        "Within-class differences in the proportion of passengers who survived, Kaggle Titanic training set, drawn with the "
        "grouped circular stacked bar template of the Krill manuscript (Fig. 6). Each bar is one difference in percentage "
        f"points between two groups of passengers of the same class, shown as four stacked bands of its {B:,} bootstrap "
        "replicates: 2.5-25% (blue), 25-50% (purple), 50-75% (amber) and 75-97.5% (light pink). Each bar therefore spans the "
        "95% percentile interval, and the boundary between purple and amber is the bootstrap median. Replicates resample the "
        "two compared groups separately with replacement. Bars run outward from the grey zero circle for positive and "
        "inward for negative differences. The differences reach tens of percentage points, so the radius is linear "
        "(0.38 mm per percentage point) instead of the signed logarithmic radius of the original template, which would "
        "compress the largest bars; dotted circles mark -20, +20, +40, +60 and +80 percentage points. Numbers give the "
        "width of each band in percentage points" + (f"; {nl} bands too narrow to number are left blank" if nl else "") +
        ". Band-width numbers are set at 5 pt, below the 6 pt default, as in the original template. The inner ring names the "
        "comparison and the three bars of each group are the 1st, 2nd and 3rd class. Child means a recorded age below 16 "
        "years (passengers without an age are excluded from that comparison); with family means at least one sibling, "
        "spouse, parent or child aboard; cabin recorded means a non-empty Cabin field; the port comparison uses passengers "
        f"who embarked at Cherbourg or Southampton. Daggers mark bars in which the smaller group has fewer than {FLAG_N} "
        f"passengers ({'; '.join(flagged)}); their intervals are wide and their quantiles coarse. Only radial position "
        "encodes the difference; band areas also grow with radius. The comparisons are descriptive and unadjusted.\n"
        f"Values, observed difference (groups compared; bootstrap quantiles 2.5/25/50/75/97.5%): {vals}.\n" + DATA_NOTE)
    gzh = {"female": "女性减男性", "child": "儿童减成人", "with_family": "有家人同行减独自出行",
           "cabin": "有舱位记录减无记录", "emb_C": "瑟堡登船减南安普敦登船"}
    gkey = {label: var for var, _, _, label in CONTRASTS}
    vals_zh = "；".join(f"{gzh[gkey[r['group']]]}，{CLASS_ZH[r['cls']]}：{fmt(r['est'], 1)}（n = {r['n1']} 对 {r['n0']}；分位数 "
                        f"{'/'.join(fmt(v, 1) for v in r['q'])}）" for r in rows)
    flagged_zh = "；".join(f"{CLASS_ZH[r['cls']]}的{gzh[gkey[r['group']]]}" for r in rows if r["flag"])
    caption_zh = (
        "Kaggle Titanic 训练集中同一舱位内不同乘客组的生还比例之差，按 Krill 论文分组环状分位带条形图模版（Fig 6）绘制。"
        f"每根条表示同舱位两组乘客生还比例之差（百分点），由其 {B:,} 个 bootstrap 重抽样值的四段分位带堆叠而成："
        "2.5–25%（蓝）、25–50%（紫）、50–75%（琥珀）、75–97.5%（浅粉）。因此每根条覆盖 95% 百分位区间，紫与琥珀的分界为 "
        "bootstrap 中位数。重抽样时两组分别有放回抽样。正差值从灰色零圆向外画，负差值向内画。这些差值达到数十个百分点，"
        "因此半径取线性（每百分点 0.38 mm），未用原模版的带符号对数半径，以免最大的条被压缩；点线圆标出 −20、+20、+40、"
        "+60 与 +80 个百分点。数字为各分位带的宽度（百分点）" + (f"，{nl} 段过窄未标注" if nl else "") +
        "。段宽数字为 5 pt，与原模版相同，低于 6 pt 的默认下限。内圈标出比较名称，每组的三根条依次为头等舱、二等舱与三等舱。"
        "儿童指记录年龄小于 16 岁（无年龄记录者不参与该比较）；有家人同行指船上至少有一名兄弟姐妹、配偶、父母或子女；"
        "有舱位记录指 Cabin 字段非空；港口比较只用在瑟堡或南安普敦登船的乘客。"
        f"匕首号标出较小一组不足 {FLAG_N} 人的条（{flagged_zh}），其区间较宽、分位数较粗。只有径向位置表示差值，"
        "分位带面积还随半径增大。所有比较均为描述性，未做调整。\n"
        "数值，观测差值（比较组人数；bootstrap 分位数 2.5/25/50/75/97.5%）：" + vals_zh + "。\n" + DATA_ZH)
    return ts.export_scene(sc, out, "titanic_ring_contrasts", bilingual(caption, caption_zh),
                           extra_meta={"template": "tpl_ring (Krill Fig. 6)", "ring": info, "rows": rows})


# ----------------------------------------------------------------------------- curves (Fig. 3)
def irls_logit(X, y, iters=50):
    beta = np.zeros(X.shape[1])
    for _ in range(iters):
        eta = X @ beta
        p = 1 / (1 + np.exp(-eta))
        w = p * (1 - p)
        H = X.T @ (X * w[:, None])
        step = np.linalg.solve(H, X.T @ (y - p))
        beta += step
        if np.abs(step).max() < 1e-10:
            break
    p = 1 / (1 + np.exp(-(X @ beta)))
    H = X.T @ (X * (p * (1 - p))[:, None])
    return beta, np.linalg.inv(H)


VARS = [("Age", "Age (years)", 0), ("log_fare", r"Fare, $\log_{10}(1 + \mathrm{fare})$", 1),
        ("family", "Family members aboard", 0)]


def fig_curves(df, out: Path) -> dict:
    rng = np.random.default_rng(20261207)
    aged = df.dropna(subset=["Age"]).copy()
    res, fits = {}, {}
    for c in CLASSES:
        d = aged[aged.Pclass == c]
        cols, centre = [np.ones(len(d)), d.female.to_numpy(float)], {}
        for v, _, _ in VARS:
            x = d[v].to_numpy(float)
            m, s = x.mean(), x.std(ddof=1)
            centre[v] = (m, s)
            z = (x - m) / s
            cols += [z, z ** 2]
        X = np.column_stack(cols)
        beta, V = irls_logit(X, d.Survived.to_numpy(float))
        draws = rng.multivariate_normal(beta, V, 10000)
        fits[c] = dict(n=len(d), k=int(d.Survived.sum()), beta=beta)
        for j, (v, _, _) in enumerate(VARS):
            x = d[v].to_numpy(float)
            m, s = centre[v]
            q10, q90 = np.quantile(x, [0.1, 0.9])
            grid = np.linspace(q10, q90, 101)
            zg, zr = (grid - m) / s, (x - m) / s
            idx = [2 + 2 * j, 3 + 2 * j]
            f = lambda b: (b[:, idx[0], None] * zg + b[:, idx[1], None] * zg ** 2) - \
                (b[:, idx[0], None] * zr + b[:, idx[1], None] * zr ** 2).mean(1, keepdims=True)  # noqa: E731
            fit = f(beta[None, :])[0]
            fd = f(draws)
            sd = fd.std(0, ddof=1)
            crit = np.quantile(np.abs((fd - fit) / sd).max(1), 0.95)
            res[(c, v)] = dict(x=grid, fit=fit, lower=fit - crit * sd, upper=fit + crit * sd, crit=float(crit),
                               records=x, q10=float(q10), q90=float(q90))
    panels = []
    for v, xlab, xdec in VARS:
        allx = np.concatenate([res[(c, v)]["records"] for c in CLASSES])
        lo_y = min(res[(c, v)]["lower"].min() for c in CLASSES)
        hi_y = max(res[(c, v)]["upper"].max() for c in CLASSES)
        ystep = 1.0 if hi_y - lo_y <= 6 else 2.0
        ylo, yhi = nice_lim(lo_y, hi_y, ystep)
        xstep = {"Age": 20.0, "log_fare": 0.5, "family": 2.0}[v]
        xlo, xhi = nice_lim(allx.min(), allx.max(), xstep)
        panels.append(dict(xlabel=xlab, xlim=(xlo, xhi), xticks=list(np.arange(xlo, xhi + 1e-9, xstep)), xdec=xdec,
                           ylim=(ylo, yhi), yticks=list(np.arange(ylo, yhi + 1e-9, ystep)), ydec=0,
                           curves={c: dict(x=res[(c, v)]["x"], fit=res[(c, v)]["fit"], lower=res[(c, v)]["lower"],
                                           upper=res[(c, v)]["upper"]) for c in CLASSES},
                           records={c: res[(c, v)]["records"] for c in CLASSES}))
    groups = [dict(key=c, label=f"{CLASS_LABEL[c]} class") for c in CLASSES]
    fig, axes, rows, kinfo = curve_panels(panels, groups, ylabel="Partial effect (logit)")
    crit = "; ".join(f"{CLASS_LABEL[c]} class " + ", ".join(f"{fmt(res[(c, v)]['crit'], 2)}" for v, _, _ in VARS) for c in CLASSES)
    dom = "; ".join(f"{CLASS_LABEL[c]} class age {fmt(res[(c, 'Age')]['q10'], 1)} to {fmt(res[(c, 'Age')]['q90'], 1)} years, "
                    f"fare index {fmt(res[(c, 'log_fare')]['q10'], 2)} to {fmt(res[(c, 'log_fare')]['q90'], 2)}, family "
                    f"{fmt(res[(c, 'family')]['q10'], 0)} to {fmt(res[(c, 'family')]['q90'], 0)}" for c in CLASSES)
    nn = "; ".join(f"{CLASS_LABEL[c]} class {fits[c]['n']} passengers ({fits[c]['k']} survived)" for c in CLASSES)
    caption = (
        "FIGURE\n"
        "Partial effects of age, fare and family size on survival in the Kaggle Titanic training set, by passenger class, "
        "drawn with the curve-and-margin template of the Krill manuscript (Fig. 3). For each class a logistic regression "
        "of survival on sex and on quadratic terms of (a) age, (b) fare, as log10(1 + fare in pounds), and (c) the number "
        "of family members aboard including the passenger was fitted by maximum likelihood to the passengers with a "
        f"recorded age ({nn}; the {len(df) - len(aged)} passengers without an age are excluded). Lines show the centred "
        "partial effect of each variable on the logit scale (blue solid, 1st class; purple dashed, 2nd; amber dotted, 3rd), "
        "centred to average zero over the passengers of that class, over each class's 10th to 90th percentile range "
        f"({dom}). Shading gives simultaneous 95% bands over the 101-point grid of each curve, from 10,000 draws of the "
        "coefficients from their estimated normal sampling distribution with a sup-t critical value (by class, for age, "
        f"fare and family: {crit}). The grey line marks zero.\n"
        "Top margins: Gaussian kernel densities of each variable over the passengers of each class; right margins: densities "
        "of the fitted partial effect at the passengers inside the curve range. Bandwidth is Scott's rule times 0.4 with a "
        "floor of 1% of the axis range, and each density is scaled to its own maximum, so heights show shape and not sample "
        "size. Family size takes integer values, so its densities have separate peaks. Each passenger is one observation; "
        "the models are descriptive, quadratic terms are a simple choice of shape, and the curves of different classes come "
        "from separate models and are not tests of class differences.\n" + DATA_NOTE)
    crit_zh = "；".join(f"{CLASS_ZH[c]} " + "、".join(f"{fmt(res[(c, v)]['crit'], 2)}" for v, _, _ in VARS) for c in CLASSES)
    dom_zh = "；".join(f"{CLASS_ZH[c]}年龄 {fmt(res[(c, 'Age')]['q10'], 1)} 至 {fmt(res[(c, 'Age')]['q90'], 1)} 岁，票价指数 "
                       f"{fmt(res[(c, 'log_fare')]['q10'], 2)} 至 {fmt(res[(c, 'log_fare')]['q90'], 2)}，家庭人数 "
                       f"{fmt(res[(c, 'family')]['q10'], 0)} 至 {fmt(res[(c, 'family')]['q90'], 0)}" for c in CLASSES)
    nn_zh = "；".join(f"{CLASS_ZH[c]} {fits[c]['n']} 名乘客，其中 {fits[c]['k']} 人生还" for c in CLASSES)
    caption_zh = (
        "Kaggle Titanic 训练集中年龄、票价与家庭人数对生还的偏效应，按舱位分别给出，按 Krill 论文曲线加边缘密度模版（Fig 3）绘制。"
        "每个舱位用最大似然拟合一个 logistic 回归：生还对性别以及 (a) 年龄、(b) 票价（以 log10(1 + 英镑票价) 表示）、"
        "(c) 含本人在内的同船家庭人数的二次项回归，只用有年龄记录的乘客"
        f"（{nn_zh}；无年龄记录的 {len(df) - len(aged)} 名乘客剔除）。曲线为各变量在 logit 尺度上的中心化偏效应"
        "（蓝色实线为头等舱，紫色虚线为二等舱，琥珀色点线为三等舱），在该舱位乘客上平均为零，范围为该舱位的第 10 至第 90 百分位"
        f"（{dom_zh}）。阴影为每条曲线 101 个格点上的同时 95% 置信带，由系数估计的正态抽样分布抽取 10,000 组系数并取 sup-t "
        f"临界值得到（按舱位依次为年龄、票价、家庭人数的临界值：{crit_zh}）。灰色水平线为零。\n"
        "上方边缘为各变量在该舱位乘客中的高斯核密度；右侧边缘为曲线范围内乘客处拟合偏效应的密度。带宽为 Scott 规则乘以 0.4，"
        "下限为轴跨度的 1%，各密度按自身最大值缩放，因此高度只反映形状，不反映样本量。家庭人数取整数值，其密度呈多个分离的峰。"
        "每名乘客为一个观测；模型为描述性，二次项只是一种简单的形状设定，不同舱位的曲线来自不同模型，不构成舱位差异的检验。\n"
        + DATA_ZH)
    return pf.export_package(fig, out, "titanic_partial_effects", bilingual(caption, caption_zh),
                             extra_meta={"template": "tpl_curves (Krill Fig. 3)", "curves": rows, "kde": kinfo})


# ----------------------------------------------------------------------------- correlation matrix (Cor-Mat-Clus)
CORR_VARS = {"Survived": "Survived", "Pclass": "Passenger class", "Fare": "Fare", "cabin": "Cabin recorded",
             "ticket_group": "Ticket group size", "female": "Female", "Age": "Age", "child": r"Child (age $< 16$)",
             "SibSp": "Siblings or spouses", "Parch": "Parents or children", "family": "Family size",
             "alone": "Travelling alone", "emb_C": "Embarked Cherbourg", "emb_Q": "Embarked Queenstown",
             "emb_S": "Embarked Southampton"}
CORR_GROUPS = {"Outcome": ["Survived"], "Socio-economic": ["Pclass", "Fare", "cabin", "ticket_group"],
               "Demographic": ["female", "Age", "child"], "Family": ["SibSp", "Parch", "family", "alone"],
               "Embarkation": ["emb_C", "emb_Q", "emb_S"]}


def fig_corr(df, out: Path) -> dict:
    data = df[list(CORR_VARS)].astype(float)
    rho, p, n = pairwise_spearman(data)
    order = cluster_order(rho)
    rho_o, n_o = rho.loc[order, order], n.loc[order, order]
    gm = group_means(rho, CORR_GROUPS)
    fig, geo = corr_figure(rho_o, n_o, "Survived", CORR_VARS, gm, n_ticks=[0, 200, 400, 600, 800],
                           n_label=r"Pairwise complete $n$ (passengers)", bar_label=r"Spearman $\rho$ with survival")
    fac = [c for c in CORR_VARS if c != "Survived"]
    q = bh(p.loc[fac, "Survived"].to_numpy(float))
    tq = pd.DataFrame({"rho": rho.loc[fac, "Survived"], "q": q, "n": n.loc[fac, "Survived"]}, index=fac)
    def lvl(qv):
        return "q < 0.001" if qv < 0.001 else "0.001 <= q < 0.01" if qv < 0.01 else "0.01 <= q < 0.05" if qv < 0.05 else "q >= 0.05"
    plain = lambda c: CORR_VARS[c].replace(r"$< 16$", "< 16")  # noqa: E731
    levels = {}
    for c, r in tq.iterrows():
        levels.setdefault(lvl(r.q), []).append(f"{plain(c)} ({fmt(r.rho)})")
    LEVEL_ORDER = ["q < 0.001", "0.001 <= q < 0.01", "0.01 <= q < 0.05", "q >= 0.05"]
    lv_txt = "; ".join(f"{k}: {', '.join(levels[k])}" for k in LEVEL_ORDER if k in levels)
    nmin = {c: int(n.loc[c, "Survived"]) for c in fac if int(n.loc[c, "Survived"]) < len(df)}
    grp_txt = "; ".join(f"{g}: {', '.join(plain(c) for c in cs)}" for g, cs in CORR_GROUPS.items())
    caption = (
        "FIGURE\n"
        f"Exploratory rank-correlation structure of passenger characteristics and their association with survival in the "
        f"Kaggle Titanic training set (n = {len(df)} passengers), drawn with the Cor-Mat-Clus template as used for the "
        "Krill catch correlation figure. All coefficients are Spearman rank correlations rho on pairwise-complete "
        "passengers; missing values were not imputed. Binary variables are coded 0/1 (female = 1; child = recorded age below "
        "16 years; cabin recorded = non-empty Cabin field; travelling alone = no sibling, spouse, parent or child aboard; "
        "embarkation indicators per port), passenger class is coded 1-3, family size counts the passenger plus SibSp and "
        "Parch, and ticket group size counts the passengers sharing a ticket number in this file.\n"
        f"(a) Correlation matrix of {len(CORR_VARS)} variables in the same row and column order, obtained by average-linkage "
        "hierarchical clustering of the distance 1 - rho with survival included. Bubble colour gives rho on a diverging "
        "scale from -1 (blue) through 0 (white) to +1 (red) (colour key below b), and bubble area increases linearly with "
        "|rho| from a small minimum at rho = 0; the diagonal shows rho = 1. Black frames mark the row and the column of "
        "survival, whose labels are bold. (b) Spearman rho between each variable and survival (coloured bars, bottom axis, "
        "colour scale as in a; rows aligned with a) and the number of pairwise-complete passengers n (thin grey bars, top "
        f"axis). n = {len(df)} except for " + ", ".join(f"{plain(c)} ({v})" for c, v in nmin.items()) + ", which exclude "
        "passengers without a recorded age or port of embarkation. Benjamini-Hochberg false-discovery-rate q values over the "
        f"{len(fac)} correlations with survival (rho in brackets): {lv_txt}. (c) Mean of the signed rho over all pairs of "
        "distinct variables in the row and column groups, printed to two decimals; diagonal cells average the pairs "
        "within a group, a dash marks the single-variable outcome group, and cells with |mean| of at least 0.3 are tinted "
        f"(red positive, blue negative). Groups: {grp_txt}.\n"
        "Some variables are defined from others (family size from SibSp and Parch, travelling alone from family size, the "
        "three port indicators from one field), so parts of the structure are built in. Each passenger is treated as an "
        "independent observation; the correlations are exploratory and not causal evidence.\n" + DATA_NOTE)
    tables = {"rho": rho_o.round(6).to_dict(), "n": n_o.to_dict(), "group_means": gm.round(6).to_dict(),
              "target": tq.round(6).to_dict()}
    vzh = {"Survived": "生还", "Pclass": "舱位等级", "Fare": "票价", "cabin": "有舱位记录", "ticket_group": "同票人数",
           "female": "女性", "Age": "年龄", "child": "儿童（年龄 < 16）", "SibSp": "兄弟姐妹或配偶数",
           "Parch": "父母或子女数", "family": "家庭人数", "alone": "独自出行", "emb_C": "瑟堡登船",
           "emb_Q": "皇后镇登船", "emb_S": "南安普敦登船"}
    gzh = {"Outcome": "结局", "Socio-economic": "社会经济", "Demographic": "人口特征", "Family": "家庭", "Embarkation": "登船港口"}
    levels_zh = {}
    for c, r in tq.iterrows():
        levels_zh.setdefault(lvl(r.q), []).append(f"{vzh[c]}（{fmt(r.rho)}）")
    lv_zh = "；".join(f"{k}：{'、'.join(levels_zh[k])}" for k in LEVEL_ORDER if k in levels_zh)
    grp_zh = "；".join(f"{gzh[g]}：{'、'.join(vzh[c] for c in cs)}" for g, cs in CORR_GROUPS.items())
    caption_zh = (
        f"Kaggle Titanic 训练集（共 {len(df)} 名乘客）中乘客特征之间的秩相关结构及其与生还的关联，探索性分析，按 Krill 渔获相关性图"
        "所用的 Cor-Mat-Clus 模版绘制。所有系数为成对完整样本上的 Spearman 秩相关 rho，缺失值未插补。二值变量编码为 0/1"
        "（女性 = 1；儿童为记录年龄小于 16 岁；有舱位记录为 Cabin 字段非空；独自出行为船上无兄弟姐妹、配偶、父母或子女；"
        "各登船港口为指示变量），舱位等级编码为 1 至 3，家庭人数为本人加 SibSp 与 Parch，同票人数为本文件中共用同一票号的乘客数。\n"
        f"(a) {len(CORR_VARS)} 个变量的相关矩阵，行列顺序相同，由对距离 1 − rho 做平均连接层次聚类得到，聚类时包含生还。"
        "气泡颜色按 −1（蓝）经 0（白）至 +1（红）的发散色标表示 rho（色标见 b 下方），气泡面积随 |rho| 线性增大，rho = 0 时取较小的"
        "最小面积；对角线为 rho = 1。黑框标出生还所在的行与列，其标签加粗。(b) 各变量与生还的 Spearman rho（彩色条，下轴，色标同 a；"
        f"行与 a 对齐）及成对完整的乘客数 n（细灰条，上轴）。除" +
        "、".join(f"{vzh[c]}（{v}）" for c, v in nmin.items()) +
        f"因剔除无年龄或无登船港口记录的乘客而较少外，n = {len(df)}。对 {len(fac)} 个与生还的相关做 Benjamini-Hochberg "
        f"错误发现率校正，q 值分级如下（括号内为 rho）：{lv_zh}。(c) 行组与列组中所有不同变量对的有符号 rho 的平均值，保留两位小数；"
        "对角格为组内变量对的平均，单变量的结局组对角为短横，|均值| 不小于 0.3 的格子着色（正为红，负为蓝）。"
        f"分组：{grp_zh}。\n"
        "部分变量由其他变量定义（家庭人数来自 SibSp 与 Parch，独自出行来自家庭人数，三个港口指示变量来自同一字段），"
        "因此相关结构中有一部分是定义带来的。每名乘客视为独立观测；这些相关为探索性结果，不构成因果证据。\n" + DATA_ZH)
    return pf.export_package(fig, out, "titanic_corr_matrix", bilingual(caption, caption_zh),
                             extra_meta={"template": "tpl_corrmatrix (Cor-Mat-Clus)", "geometry": geo, "tables": tables,
                                         "cluster_order": order})


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", nargs="*", default=["violin", "ring", "curves", "corr"])
    a = ap.parse_args()
    csv, out = Path(a.csv), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    fonts = pf.use_style()
    df = load(csv)
    fn = {"violin": fig_violin, "ring": fig_ring, "curves": fig_curves, "corr": fig_corr}
    metas = [fn[k](df, out) for k in a.only]
    print(json.dumps({"input_sha256": hashlib.sha256(csv.read_bytes()).hexdigest(), "fonts": fonts["text"],
                      "figures": {m["figure_id"]: {"pdf_page_mm": m["pdf_page_mm"], "text_audit": m.get("text_audit"),
                                                   "layout_check": m.get("layout_check")} for m in metas}},
                     indent=1, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
