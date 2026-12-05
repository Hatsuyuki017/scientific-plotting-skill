#!/usr/bin/env python3
"""Demonstration of the paper-figure-standard skill on the Kaggle Titanic training set.

中文：用 Kaggle Titanic 训练集演示本 skill 的基础用法，生成双栏三面板图与单栏热图两个图包，caption 为英中双语且数字全部由脚本计算。

Input: train.csv of the Kaggle competition "Titanic - Machine Learning from Disaster" (891 passengers, 12 columns;
a public copy with the same rows and columns is datasciencedojo/datasets titanic.csv on GitHub).

Output, one folder per complete figure, each with <id>.pdf/.tiff/.png/.svg and caption.txt:
    titanic_survival_by_group/   double column (183 mm), panels a-c
    titanic_survival_heatmap/    single column (89 mm)
LaTeX sources, logs, export metadata and the plotted source tables go to <out>/_build/<id>/.

    python titanic_demo.py --csv train.csv --out OUTDIR

Every number in the captions is computed here from the CSV; nothing is typed in by hand.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pubfig as pf  # noqa: E402

Z95 = stats.norm.ppf(0.975)
SEX = {"female": {"color": pf.OKABE_ITO["vermillion"], "marker": "o", "label": "Female"},
       "male": {"color": pf.OKABE_ITO["blue"], "marker": "s", "label": "Male"}}
OUTCOME = {1: {"face": pf.NEUTRAL["dark"], "edge": pf.NEUTRAL["dark"], "label": "Survived"},
           0: {"face": "none", "edge": pf.NEUTRAL["mid"], "label": "Died"}}
CLASS_LABEL = {1: "1st", 2: "2nd", 3: "3rd"}
AGE_BINS = [0, 10, 20, 30, 40, 50, 81]
AGE_LABELS = [r"0--9", r"10--19", r"20--29", r"30--39", r"40--49", r"$\geq 50$"]
AGE_TEXT = ["0-9", "10-19", "20-29", "30-39", "40-49", "50+"]
FAM_EDGES = [0, 1, 2, 3, 4, 99]
FAM_LABELS = [r"$1$", r"$2$", r"$3$", r"$4$", r"$\geq 5$"]
FAM_TEXT = ["1", "2", "3", "4", "5+"]
EXPECTED_COLUMNS = ["PassengerId", "Survived", "Pclass", "Name", "Sex", "Age", "SibSp", "Parch", "Ticket", "Fare",
                    "Cabin", "Embarked"]


def wilson(k: np.ndarray, n: np.ndarray, z: float = Z95):
    """Wilson score interval for a binomial proportion."""
    k, n = np.asarray(k, float), np.asarray(n, float)
    p = k / n
    den = 1 + z ** 2 / n
    centre = (p + z ** 2 / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / den
    return p, centre - half, centre + half


def load(csv: Path) -> pd.DataFrame:
    df = pd.read_csv(csv)
    if list(df.columns) != EXPECTED_COLUMNS or len(df) != 891 or not df["PassengerId"].is_unique:
        raise ValueError(f"unexpected input: {df.shape}, {list(df.columns)}")
    df["family"] = df["SibSp"] + df["Parch"] + 1
    df["age_group"] = pd.cut(df["Age"], AGE_BINS, right=False, labels=AGE_TEXT)
    df["family_group"] = pd.cut(df["family"], FAM_EDGES, labels=FAM_TEXT)
    return df


CLASS_ZH = {1: "头等舱", 2: "二等舱", 3: "三等舱"}
SEX_ZH = {"female": "女性", "male": "男性"}
DATA_ZH = ("数据：Kaggle 竞赛 Titanic - Machine Learning from Disaster 的 train.csv（891 行，12 列），读取自 GitHub 上的"
           "公开副本 datasciencedojo/datasets/titanic.csv，其行列与原文件一致。")


def bilingual(en: str, zh: str) -> str:
    """English caption first, then a line reading 中文 and the Chinese caption (FIGURE_STANDARD section 5)."""
    return en.rstrip() + "\n\n中文\n" + zh.strip()


def fmt_p(p: float) -> str:
    return "$p < 0.001$" if p < 0.001 else f"$p = {p:.3f}$"


def summarise(df: pd.DataFrame) -> dict:
    g_cs = df.groupby(["Pclass", "Sex"])["Survived"].agg(k="sum", n="count").reset_index()
    g_cs["p"], g_cs["lo"], g_cs["hi"] = wilson(g_cs["k"], g_cs["n"])
    aged = df.dropna(subset=["Age"])
    g_as = aged.groupby(["Sex", "age_group"], observed=False)["Survived"].agg(k="sum", n="count").reset_index()
    g_as["p"], g_as["lo"], g_as["hi"] = wilson(g_as["k"], g_as["n"])
    g_cf = df.groupby(["Pclass", "family_group"], observed=False)["Survived"].agg(k="sum", n="count").reset_index()
    g_cf["p"] = g_cf["k"] / g_cf["n"]
    chi_class = stats.chi2_contingency(pd.crosstab(df["Pclass"], df["Survived"]), correction=False)
    chi_sex = stats.chi2_contingency(pd.crosstab(df["Sex"], df["Survived"]), correction=False)
    fare_med = df.groupby(["Pclass", "Survived"])["Fare"].agg(n="count", median="median").reset_index()
    return {"class_sex": g_cs, "age_sex": g_as, "class_family": g_cf, "fare_median": fare_med,
            "chi_class": chi_class, "chi_sex": chi_sex, "n_all": len(df), "n_survived": int(df["Survived"].sum()),
            "n_age": len(aged), "n_age_missing": int(df["Age"].isna().sum()), "n_fare_zero": int((df["Fare"] == 0).sum()),
            "fare_max": float(df["Fare"].max())}


# ----------------------------------------------------------------------------- figure 1 (double column)
def figure_by_group(df: pd.DataFrame, S: dict, out: Path) -> dict:
    fig = pf.new_figure(pf.WIDTH_DOUBLE_MM, 56)
    gs = fig.add_gridspec(1, 3, left=0.065, right=0.99, bottom=0.17, top=0.92, wspace=0.34,
                          width_ratios=[0.9, 1.25, 1.0])
    axa, axb, axc = (fig.add_subplot(gs[0, i]) for i in range(3))

    # a: survival proportion by class and sex, Wilson 95 % CI
    for j, sex in enumerate(("female", "male")):
        d = S["class_sex"][S["class_sex"]["Sex"] == sex].sort_values("Pclass")
        x = d["Pclass"].to_numpy() + (j - 0.5) * 0.26
        st = SEX[sex]
        axa.errorbar(x, d["p"], yerr=[d["p"] - d["lo"], d["hi"] - d["p"]], fmt=st["marker"], color=st["color"],
                     ms=3.6, mfc=st["color"], mec="white", mew=0.4, elinewidth=0.8, capsize=1.6, capthick=0.8,
                     label=st["label"], zorder=3)
    axa.set_xticks([1, 2, 3], [CLASS_LABEL[c] for c in (1, 2, 3)])
    axa.set_xlim(0.45, 3.55)
    axa.set_xlabel("Passenger class")
    axa.set_ylabel("Survival proportion")
    axa.set_ylim(0, 1.02)
    axa.set_yticks(np.linspace(0, 1, 6))
    axa.yaxis.set_major_formatter(pf.fixed_math_formatter(1))
    axa.legend(loc="upper right", bbox_to_anchor=(1.0, 0.84), handletextpad=0.3)

    # b: survival proportion by age group and sex (known ages only)
    xs = np.arange(len(AGE_TEXT))
    for j, sex in enumerate(("female", "male")):
        d = S["age_sex"][S["age_sex"]["Sex"] == sex].set_index("age_group").loc[AGE_TEXT]
        x = xs + (j - 0.5) * 0.22
        st = SEX[sex]
        axb.plot(x, d["p"], color=st["color"], lw=0.7, alpha=0.6, zorder=2)
        axb.errorbar(x, d["p"], yerr=[d["p"] - d["lo"], d["hi"] - d["p"]], fmt=st["marker"], color=st["color"],
                     ms=3.2, mfc=st["color"], mec="white", mew=0.4, elinewidth=0.7, capsize=1.3, capthick=0.7, zorder=3)
    axb.set_xticks(xs, AGE_LABELS)
    axb.set_xlim(-0.5, len(xs) - 0.5)
    axb.set_xlabel("Age group (years)")
    axb.set_ylim(0, 1.02)
    axb.set_yticks(np.linspace(0, 1, 6))
    axb.yaxis.set_major_formatter(pf.fixed_math_formatter(1))
    axb.set_ylabel("Survival proportion")

    # c: fare by class and outcome, every passenger, symmetric-log axis so that zero fares stay visible
    rng = np.random.default_rng(20261205)
    for c in (1, 2, 3):
        for s, off in ((0, -0.19), (1, 0.19)):
            v = df.loc[(df["Pclass"] == c) & (df["Survived"] == s), "Fare"].to_numpy()
            jit = rng.uniform(-0.09, 0.09, v.size)
            st = OUTCOME[s]
            axc.scatter(c + off + jit, v, s=3.2, facecolors=st["face"], edgecolors=st["edge"], linewidths=0.35,
                        label=st["label"] if c == 1 else None, zorder=2, rasterized=False)
            axc.plot([c + off - 0.15, c + off + 0.15], [np.median(v)] * 2, color="black", lw=1.1, zorder=4,
                     solid_capstyle="butt")
    axc.set_yscale("symlog", linthresh=1, linscale=0.4)
    axc.set_ylim(-0.3, 800)
    axc.set_xticks([1, 2, 3], [CLASS_LABEL[c] for c in (1, 2, 3)])
    axc.set_xlim(0.45, 3.55)
    axc.set_xlabel("Passenger class")
    axc.set_ylabel(r"Fare (\pounds)")
    axc.legend(loc="upper right", bbox_to_anchor=(1.0, 1.0), handletextpad=0.1, markerscale=2.0)

    for ax, letter in ((axa, "a"), (axb, "b"), (axc, "c")):
        pf.panel_label(ax, letter, x=-0.27 if ax is not axb else -0.2, y=1.0)

    cs = S["class_sex"]
    n_cs = "; ".join(f"{CLASS_LABEL[r.Pclass]} class {r.Sex}s, {int(r.k)} of {int(r.n)}" for r in cs.itertuples())
    a_s = S["age_sex"]
    n_age = "; ".join(f"{sex}s " + ", ".join(f"{g} years {int(a_s[(a_s.Sex == sex) & (a_s.age_group == g)].k.iloc[0])}"
                                                f" of {int(a_s[(a_s.Sex == sex) & (a_s.age_group == g)].n.iloc[0])}"
                                                for g in AGE_TEXT) for sex in ("female", "male"))
    fm = S["fare_median"]
    med = "; ".join(f"{CLASS_LABEL[r.Pclass]} class {'survived' if r.Survived else 'died'} "
                    f"{r.median:.2f} (n = {int(r.n)})" for r in fm.itertuples())
    chi_c, chi_s = S["chi_class"], S["chi_sex"]
    caption = (
        "FIGURE\n"
        f"Survival of passengers in the Kaggle Titanic training set by class, sex, age and fare (n = {S['n_all']} "
        f"passengers, {S['n_survived']} survived). (a) Proportion of passengers who survived in each passenger class, "
        "separately for females (vermillion circles) and males (blue squares). (b) Proportion surviving by age group "
        f"and sex for the {S['n_age']} passengers with a recorded age; the {S['n_age_missing']} passengers without an "
        "age are excluded from (b) only, and thin lines join age groups of the same sex as a visual guide. "
        "(c) Ticket fare of every passenger by class and outcome: filled dark-grey circles survived, open grey "
        "circles died; points are jittered horizontally within each group, and the black bar marks the group median. "
        "The fare axis is symmetric-logarithmic, linear between 0 and 1 and logarithmic above 1, so that the "
        f"{S['n_fare_zero']} passengers with a recorded fare of 0 remain visible. Fares are the values in the data set "
        "(pre-decimal British pounds expressed as decimals).\n"
        "In (a) and (b), points are observed proportions and error bars are Wilson score 95% confidence intervals for "
        "a binomial proportion; points of the two sexes are offset horizontally. The unit of observation is the "
        "passenger; each passenger appears once in each panel. Survivors and group sizes, (a): " + n_cs + ". "
        "(b): " + n_age + ". Group medians of fare in (c): " + med + ".\n"
        f"Pearson chi-squared tests of independence without continuity correction, all {S['n_all']} passengers: "
        f"survival and passenger class, $\\chi^{{2}} = {chi_c.statistic:.1f}$, df $= {chi_c.dof}$, {fmt_p(chi_c.pvalue)}; "
        f"survival and sex, $\\chi^{{2}} = {chi_s.statistic:.1f}$, df $= {chi_s.dof}$, {fmt_p(chi_s.pvalue)}. No other tests "
        "were run and intervals are not adjusted for multiple comparisons. The figure is descriptive: class, sex, age "
        "and fare are correlated, and the panels do not separate their effects.\n"
        "Data: Kaggle competition \"Titanic - Machine Learning from Disaster\", file train.csv (891 rows, 12 columns), "
        "read from the public copy datasciencedojo/datasets/titanic.csv on GitHub, which has the same rows and columns."
    )
    n_cs_zh = "；".join(f"{CLASS_ZH[r.Pclass]}{SEX_ZH[r.Sex]} {int(r.n)} 人中 {int(r.k)} 人" for r in cs.itertuples())
    n_age_zh = "；".join(SEX_ZH[sex] + "：" + "，".join(
        f"{'50 岁及以上' if g == '50+' else g.replace('-', '–') + ' 岁'} {int(a_s[(a_s.Sex == sex) & (a_s.age_group == g)].n.iloc[0])} 人中 "
        f"{int(a_s[(a_s.Sex == sex) & (a_s.age_group == g)].k.iloc[0])} 人" for g in AGE_TEXT) for sex in ("female", "male"))
    med_zh = "；".join(f"{CLASS_ZH[r.Pclass]}{'生还' if r.Survived else '遇难'}者 {r.median:.2f}（n = {int(r.n)}）"
                       for r in fm.itertuples())
    caption_zh = (
        f"Kaggle Titanic 训练集中乘客按舱位、性别、年龄与票价的生还情况（共 {S['n_all']} 名乘客，{S['n_survived']} 人生还）。"
        "(a) 各舱位中女性（朱红圆点）与男性（蓝色方块）的生还比例。"
        f"(b) {S['n_age']} 名有年龄记录的乘客按年龄组与性别的生还比例；无年龄记录的 {S['n_age_missing']} 名乘客只从 (b) 中剔除，"
        "同一性别相邻年龄组之间的细线只用于引导视线。"
        "(c) 全部乘客按舱位与生还结局的票价：实心深灰圆点为生还，空心灰圆点为遇难；点在各组内水平抖动，黑色短线为组中位数。"
        f"票价轴为对称对数轴，0 到 1 之间为线性，1 以上为对数，使票价记为 0 的 {S['n_fare_zero']} 名乘客仍可见。"
        "票价为数据集中的原值（以十进制表示的旧制英镑）。\n"
        "(a) 与 (b) 中的点为观测比例，误差线为二项比例的 Wilson 得分 95% 置信区间；两种性别的点水平错开。"
        "统计单位为乘客，每名乘客在每个面板中只出现一次。生还人数与组规模，(a)：" + n_cs_zh + "。(b)：" + n_age_zh +
        "。(c) 中各组票价中位数：" + med_zh + "。\n"
        f"对全部 {S['n_all']} 名乘客做不加连续性校正的 Pearson 卡方独立性检验：生还与舱位，"
        f"$\\chi^{{2}} = {chi_c.statistic:.1f}$，df $= {chi_c.dof}$，{fmt_p(chi_c.pvalue)}；生还与性别，"
        f"$\\chi^{{2}} = {chi_s.statistic:.1f}$，df $= {chi_s.dof}$，{fmt_p(chi_s.pvalue)}。未做其他检验，区间未做多重比较校正。"
        "本图为描述性结果：舱位、性别、年龄与票价彼此相关，各面板不能分离它们各自的作用。\n" + DATA_ZH)
    build = out / "_build" / "titanic_survival_by_group"
    build.mkdir(parents=True, exist_ok=True)
    pd.concat([cs.assign(panel="a"), a_s.assign(panel="b")]).to_csv(build / "source_proportions.csv", index=False)
    fm.to_csv(build / "source_fare_medians.csv", index=False)
    return pf.export_package(fig, out, "titanic_survival_by_group", bilingual(caption, caption_zh),
                             extra_meta={"source_tables": ["source_proportions.csv", "source_fare_medians.csv"]})


# ----------------------------------------------------------------------------- figure 2 (single column)
def figure_heatmap(df: pd.DataFrame, S: dict, out: Path) -> dict:
    cf = S["class_family"]
    P = cf.pivot(index="Pclass", columns="family_group", values="p").loc[[1, 2, 3], FAM_TEXT].to_numpy()
    N = cf.pivot(index="Pclass", columns="family_group", values="n").loc[[1, 2, 3], FAM_TEXT].to_numpy()
    fig = pf.new_figure(pf.WIDTH_SINGLE_MM, 52)
    ax = fig.add_axes([0.15, 0.24, 0.66, 0.70])
    cax = fig.add_axes([0.84, 0.24, 0.03, 0.70])
    cmap = matplotlib_cmap("cividis")
    # pcolormesh keeps every cell a vector patch (imshow would embed a raster image in the PDF and SVG)
    m = ax.pcolormesh(np.arange(P.shape[1] + 1) - 0.5, np.arange(P.shape[0] + 1) - 0.5, P, cmap=cmap, vmin=0,
                      vmax=1, edgecolors="face", linewidth=0)
    ax.set_xlim(-0.5, P.shape[1] - 0.5)
    ax.set_ylim(P.shape[0] - 0.5, -0.5)
    for i in range(P.shape[0]):
        for j in range(P.shape[1]):
            r, g, b, _ = cmap(P[i, j])
            lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
            ax.text(j, i, rf"${P[i, j]:.2f}$", ha="center", va="center", fontsize=6.5,
                    color="black" if lum > 0.5 else "white")
    ax.set_xticks(range(len(FAM_TEXT)), FAM_LABELS)
    ax.set_yticks([0, 1, 2], [CLASS_LABEL[c] for c in (1, 2, 3)])
    ax.set_xlabel("Family members aboard, including the passenger")
    ax.set_ylabel("Passenger class")
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    cb = pf.vector_colorbar(fig, m, cax=cax)
    cb.set_ticks([0, 0.25, 0.5, 0.75, 1.0])
    cb.ax.yaxis.set_major_formatter(pf.fixed_math_formatter(2))
    cb.set_label("Survival proportion")
    cells = "; ".join(f"{CLASS_LABEL[c]} class: " + ", ".join(f"{FAM_TEXT[j]} member{'s' if FAM_TEXT[j] != '1' else ''} "
                                                               f"{int(round(P[i, j] * N[i, j]))} of {int(N[i, j])}"
                                                               for j in range(len(FAM_TEXT)))
                      for i, c in enumerate((1, 2, 3)))
    caption = (
        "FIGURE\n"
        f"Proportion of passengers who survived by passenger class and number of family members aboard, Kaggle Titanic "
        f"training set (n = {S['n_all']} passengers). Family members aboard counts the passenger plus the recorded "
        "siblings or spouses (SibSp) and parents or children (Parch); the last column pools five or more. The value "
        "printed in each cell is the observed proportion surviving, and cell colour encodes the same value on a "
        "sequential cividis scale from 0 to 1. Survivors and passengers per cell: " + cells + ". Several cells "
        "contain fewer than ten passengers, so their proportions are imprecise; no smoothing, pooling across classes "
        "or tests were applied. The figure is descriptive.\n"
        "Data: Kaggle competition \"Titanic - Machine Learning from Disaster\", file train.csv (891 rows, 12 columns), "
        "read from the public copy datasciencedojo/datasets/titanic.csv on GitHub, which has the same rows and columns."
    )
    cells_zh = "；".join(f"{CLASS_ZH[c]} " + "、".join(f"{'5 人及以上' if FAM_TEXT[j] == '5+' else FAM_TEXT[j] + ' 人'} "
                                                       f"{int(round(P[i, j] * N[i, j]))}/{int(N[i, j])}"
                                                       for j in range(len(FAM_TEXT))) for i, c in enumerate((1, 2, 3)))
    caption_zh = (
        f"Kaggle Titanic 训练集中按舱位与同船家庭人数划分的生还比例（共 {S['n_all']} 名乘客）。同船家庭人数为乘客本人加上"
        "记录的兄弟姐妹或配偶（SibSp）与父母或子女（Parch），最后一列合并 5 人及以上。格内数字为观测生还比例，格子颜色以 "
        "0 到 1 的 cividis 顺序色标表示同一数值。各格生还人数/乘客数：" + cells_zh + "。若干格不足 10 名乘客，其比例精度较低；"
        "未做平滑、跨舱位合并或检验。本图为描述性结果。\n" + DATA_ZH)
    build = out / "_build" / "titanic_survival_heatmap"
    build.mkdir(parents=True, exist_ok=True)
    cf.to_csv(build / "source_class_family.csv", index=False)
    return pf.export_package(fig, out, "titanic_survival_heatmap", bilingual(caption, caption_zh),
                             extra_meta={"source_tables": ["source_class_family.csv"]})


def matplotlib_cmap(name: str):
    import matplotlib
    return matplotlib.colormaps[name]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    csv, out = Path(args.csv), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    fonts = pf.use_style()
    df = load(csv)
    S = summarise(df)
    metas = [figure_by_group(df, S, out), figure_heatmap(df, S, out)]
    record = {"input": str(csv), "input_sha256": hashlib.sha256(csv.read_bytes()).hexdigest(), "fonts": fonts,
              "figures": {m["figure_id"]: {"pdf_page_mm": m["pdf_page_mm"], "raster_px": m["raster_px"],
                                           "text_audit": m["text_audit"], "layout_check": m["layout_check"]}
                          for m in metas}}
    print(json.dumps(record, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
