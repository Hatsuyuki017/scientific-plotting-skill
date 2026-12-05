# paper-figure-standard

期刊级科研图件的绘制、导出与验收工具，整理自 Krill 工作区图件标准（`Document/FIGURE_STANDARD.md`，2026-10-10）和 ICES JMS 初投稿（2026-11-21）的图件代码。它既是一个 agent skill（入口 `SKILL.md`），也可以作为普通 Python 工具直接使用。

Tools for drawing, exporting and checking journal-grade scientific figures, assembled from the Krill workspace figure standard (`Document/FIGURE_STANDARD.md`, 2026-10-10) and the figure code of the ICES JMS initial submission (2026-11-21). The folder is an agent skill (entry point `SKILL.md`) and also works as a plain Python toolkit.

## 功能 | What it does

- 图内全部文字、数字与符号经 XeLaTeX 排版：Matplotlib 走 PGF 后端，模版直接生成 TikZ，二者共用一条导出链。
- 每张图写成一个图包：同名 PDF、SVG（矢量、字体内嵌、文字可编辑）、PNG 与 TIFF（600 dpi，像素一致，TIFF 无损）和 UTF-8 `caption.txt`；LaTeX 源、日志、源数据表与元数据另存 `_build/`。
- 自动探测字体（Arial、Helvetica、TeX Gyre Heros、DejaVu Sans；Fira Math 等数学字体），记录实际字体与回退。
- 机检加目视复核材料：尺寸、DPI、字体嵌入、最小字形、SVG 与 PDF 渲染比对、图内文字审查、文字重叠检查、最终尺寸渲染图与放大切片。
- 四套取自投稿图的模版：小提琴图、环状分位带条形图、曲线加边缘密度、聚类相关矩阵。
- 保护只读样板目录，写文件用原子替换，从不删除文件。

- Every piece of text, number and symbol in a figure is typeset by XeLaTeX: Matplotlib through its PGF backend, templates as TikZ, both through one export chain.
- Each figure becomes one package: PDF and SVG of the same name (vector, embedded fonts, editable text), PNG and TIFF (600 dpi, identical pixels, lossless TIFF) and a UTF-8 `caption.txt`; LaTeX sources, logs, source tables and metadata go to `_build/`.
- Fonts are found automatically (Arial, Helvetica, TeX Gyre Heros, DejaVu Sans; Fira Math and other maths fonts), and the fonts used, including any fallback, are recorded.
- Machine checks plus material for the visual review: size, DPI, font embedding, smallest glyph, SVG-versus-PDF rendering, audit of in-figure text, text-overlap check, final-size render and zoom tiles.
- Four templates taken from submitted figures: violin plots, ring charts of quantile bands, curves with marginal densities, clustered correlation matrices.
- Read-only template folders are protected, files are written by atomic replace, and nothing is ever deleted.

## 目录 | Layout

```text
paper-figure-standard/
├── SKILL.md                    agent 入口与工作流程 / agent entry point and workflow
├── README.md                   本文件 / this file
├── references/
│   ├── standard.md             图件标准全文 / the full standard
│   ├── caption_guide.md        caption 写法 / writing captions
│   ├── qa_checklist.md         验收清单与处置状态 / acceptance checklist and status codes
│   └── templates.md            模版参数与出处 / template parameters and origins
├── scripts/
│   ├── pubfig.py               样式、字体、四格式导出、QA / style, fonts, export, QA
│   ├── tikzscene.py            毫米坐标 TikZ 场景 / millimetre TikZ scene
│   ├── tpl_violin.py           小提琴图模版 / violin template
│   ├── tpl_ring.py             环状分位带条形图模版 / ring template
│   ├── tpl_curves.py           曲线加边缘密度模版 / curves-with-margins template
│   ├── tpl_corrmatrix.py       聚类相关矩阵模版 / correlation-matrix template
│   ├── check_env.py            最小 LaTeX 导出测试 / minimal LaTeX export test
│   └── qa_figure.py            图包机检与复核图 / package QA and review images
└── examples/
    ├── titanic_demo.py         基础示例（2 个图包）/ basic examples (2 packages)
    └── titanic_templates.py    四套模版示例（4 个图包）/ template examples (4 packages)
```

## 安装 | Installation

需要 TeX Live（xelatex、xdvipdfmx、dvisvgm，宏包 fontspec、unicode-math、pgf、tikz）、Python 3.10 以上、matplotlib 3.8 以上、numpy、scipy、pandas、Pillow、PyMuPDF；SVG 渲染比对另需 Chrome 或 Chromium。

Requires TeX Live (xelatex, xdvipdfmx, dvisvgm; packages fontspec, unicode-math, pgf, tikz), Python 3.10 or later, matplotlib 3.8 or later, numpy, scipy, pandas, Pillow and PyMuPDF; Chrome or Chromium for the SVG render comparison.

```bash
# macOS
brew install --cask mactex          # 或从 tug.org 安装 MacTeX / or install MacTeX from tug.org
# Debian / Ubuntu
sudo apt-get install texlive-xetex texlive-fonts-extra texlive-pictures dvisvgm
# Python
pip install matplotlib numpy scipy pandas pillow pymupdf
```

先运行环境检查，退出码 0 表示可用，2 表示缺依赖并列出缺项。

Run the environment check first: exit code 0 means ready, 2 means a dependency is missing and lists it.

```bash
python scripts/check_env.py --out /tmp/pubfig_envcheck
```

## 快速开始 | Quick start

```python
import sys; from pathlib import Path
sys.path.insert(0, "paper-figure-standard/scripts")
import pubfig as pf

pf.use_style()
fig = pf.new_figure(pf.WIDTH_SINGLE_MM, 60)
ax = fig.add_subplot(111)
ax.plot([0, 1, 2], [0.1, -0.3, 0.2])
ax.set_xlabel(r"Time (d)")
ax.set_ylabel(r"Velocity ($\mathrm{m\,s^{-1}}$)")
pf.export_package(fig, "out", "example_line", "FIGURE\nExample line plot of three made-up values; it carries no data.")
print(pf.qa_package(Path("out/example_line"))["machine_status"])
```

用模版（以小提琴图为例）：

Using a template (violin example):

```python
import numpy as np
import tikzscene as ts
from tpl_violin import violin_panel

rng = np.random.default_rng(1)
sc = ts.Scene(89.0, 60.0)
ax = ts.Axis(sc, x0=16.0, y0=12.5, w=68.0, h=36.0, lim=(-3.0, 3.0), ticks=[-3, 0, 3], nd=0)
groups = [dict(label=f"G{i + 1}", color=ts.PALETTE3[i], shape=ts.SHAPES3[i],
               items=[dict(values=rng.normal(i - 1, 0.5, 2000), estimate=i - 1.0, interval=(i - 2.0, i - 0.0),
                           points=True)]) for i in range(3)]
violin_panel(sc, ax, groups, half=4.0)
ax.frame("Value", 10.0, [(x, g["label"]) for x, g in zip(ax.centers(3), groups)], "Group")
ts.export_scene(sc, "out", "example_violin", "FIGURE\nExample violins of simulated values; they carry no data.")
```

## 示例 | Examples

```bash
python examples/titanic_demo.py --csv train.csv --out OUT
python examples/titanic_templates.py --csv train.csv --out OUT
python scripts/qa_figure.py OUT/titanic_* --review-dir OUT/_qa --json OUT/_qa/qa.json
```

`train.csv` 为 Kaggle 竞赛 "Titanic - Machine Learning from Disaster" 的训练集（891 行，12 列）。两个脚本共生成六个图包，caption 为英中双语，其中所有数字由脚本计算。

`train.csv` is the training file of the Kaggle competition "Titanic - Machine Learning from Disaster" (891 rows, 12 columns). The two scripts write six packages whose bilingual captions (English, then Chinese) contain only numbers computed by the scripts.

## 出处 | Provenance

| 部分 Part | 来源 Source (Krill workspace) |
|---|---|
| `pubfig.py` | `Code/figure_standard/krill_figstyle.py` |
| `tikzscene.py`, `tpl_violin.py` | `Code/S16/S16_E19/figure45_violin.py` |
| `tpl_ring.py` | `Code/S16/S16_E19/figure6_ring.py` |
| `tpl_curves.py` | `Code/manuscript_glorys_published_templates_20261027/figures/a_formal.py`, `Code/S16/S16_E19/package_p03_amber.py` |
| `tpl_corrmatrix.py` | `Code/figure_standard/entries/catch_cor_mat_clus.py` |
| `references/standard.md` | `Document/FIGURE_STANDARD.md`, `AGENTS.md`, `AGENT.md`, `CLAUDE.md` |

在 Krill 工作区中，本仓库位于 `Code/figure_standard/skill/paper-figure-standard/`，演示图包位于同级的 `titanic_demo/` 与 `titanic_templates/`。

In the Krill workspace this repository sits at `Code/figure_standard/skill/paper-figure-standard/`; the demo packages are in the sibling folders `titanic_demo/` and `titanic_templates/`.

## 已知限制 | Known limits

- 只在 TeX Live 2023、dvisvgm 3.2.1、matplotlib 3.11（Linux）上完整验证；Krill 的 Mac 环境为 TeX Live 2025、dvisvgm 3.4 以上，首次使用时请运行 `check_env.py`。
- 没有 Lete Sans Math 时，度数圈由数学字体提供，偏小。
- TikZ 场景不做自动文字重叠检查，须目视复核。
- 原始模版文件夹 `Plotting Templates` 尚未收录，模版依据的是工作区中的落地代码。

- Fully tested only with TeX Live 2023, dvisvgm 3.2.1 and matplotlib 3.11 on Linux; the Krill Mac runs TeX Live 2025 and dvisvgm 3.4 or later, so run `check_env.py` there first.
- Without Lete Sans Math the degree ring comes from the maths font and is small.
- TikZ scenes get no automatic text-overlap check and need the visual review.
- The original `Plotting Templates` folder is not yet included; the templates follow the workspace code that implements them.
