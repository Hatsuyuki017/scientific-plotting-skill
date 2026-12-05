---
name: paper-figure-standard
description: 按期刊级规范绘制与导出科研图：XeLaTeX 排版全部文字与数字，每图一个文件夹含 PDF/TIFF/PNG/SVG 与 caption.txt，内置小提琴、环状分位带、曲线加边缘密度、聚类相关矩阵模版。Draw and export journal-grade figures with real LaTeX text, four formats plus caption, and four reusable templates.
---

# 论文图件规范 | Paper Figure Standard

本 skill 把 Krill 工作区 `Document/FIGURE_STANDARD.md`（2026-10-10 生效）整理成可在任何项目复用的流程，附带可移植的导出与验收模块 `scripts/pubfig.py`（由工作区 `Code/figure_standard/krill_figstyle.py` 泛化而来）和四套取自投稿图的图形模版。全部文档按节中英对照。

This skill turns the Krill workspace standard `Document/FIGURE_STANDARD.md` (effective 2026-10-10) into a workflow that any project can reuse. It ships a portable export and QA module, `scripts/pubfig.py` (generalised from the workspace's `Code/figure_standard/krill_figstyle.py`), and four figure templates taken from submitted figures. Every document is written in Chinese and English, section by section.

| 文件 File | 内容 Content |
|---|---|
| `references/standard.md` | 完整条文 / the full rules |
| `references/caption_guide.md` | Caption 写法与范例 / how to write captions, with examples |
| `references/qa_checklist.md` | 逐图验收清单与处置状态 / per-figure acceptance checklist and status codes |
| `references/templates.md` | 四套模版的参数与出处 / parameters and origin of the four templates |
| `scripts/` | `pubfig.py`、`tikzscene.py`、`tpl_violin.py`、`tpl_ring.py`、`tpl_curves.py`、`tpl_corrmatrix.py`、`check_env.py`、`qa_figure.py` |
| `examples/` | `titanic_demo.py`、`titanic_templates.py` |
| `README.md` | 仓库说明 / repository overview |

## 优先顺序 | Order of precedence

1. 用户当前的明确指令。
2. 项目内已有的图件规范（如 `FIGURE_STANDARD.md`、`AGENTS.md`、`CLAUDE.md`）。本 skill 的数值只在项目未写明时作为默认值。
3. 目标期刊作者指南：另导出投稿版本并登记差异，不改动规范图包。

1. The user's explicit instructions in the current conversation.
2. Figure rules already in the project (for example `FIGURE_STANDARD.md`, `AGENTS.md`, `CLAUDE.md`). The numbers in this skill are defaults only where the project is silent.
3. The target journal's author guidelines: export a separate submission version and record the differences; leave the standard packages unchanged.

## 硬性规则 | Hard rules

- **只读样板**：项目指定的样板目录（Krill 中为 `Paper/Introduction/figure/`）不写入、不移动、不补文件，也不运行会间接覆盖它的脚本。开工前后用 `pf.snapshot_tree()` 与 `pf.compare_snapshots()` 核对文件集合与 SHA-256。把路径写进环境变量 `PUBFIG_PROTECTED` 后，模块会拒绝写入。
- **每图一个图包**：`<figure_id>/` 内含同名 `.pdf`、`.tiff`、`.png`、`.svg` 与 UTF-8 `caption.txt`。多 panel 组合图整体算一张图，不擅自拼接或拆分。
- **图内文字边界**：只留 label（小写粗体面板字母，辨认对象必需的简短类别、站位、地名、流程节点）、axis（轴名、单位、刻度、经纬度、比例尺）、legend（含 colorbar 的变量、单位和刻度）。总标题、说明性 panel 标题、注释、n、p、r、R²、拟合方程、显著性星号、方法、来源、结论全部写进 caption。
- **真实 LaTeX**：图内所有数字、公式和数学或科学符号由 LaTeX 引擎排版，覆盖自动刻度、offset、colorbar、经纬度、单位上下标、图例和表格数字。MathText、plotmath、Unicode 上标或度数字形、只加 `$...$` 都不算。缺依赖时登记 `blocked_latex_dependency`，继续其他工作，禁止静默降级。
- **四格式质量**：PDF、SVG 为真矢量，字体嵌入，优先可编辑文字；PNG、TIFF 在最终印刷尺寸不低于 600 dpi，TIFF 无损（LZW）；四者来自同一份 LaTeX 排版结果，画幅一致。禁止把低清位图放大或封装后充当矢量图。
- **科学内容不变**：不改数据、样本成员、筛选与聚合规则、轴和色标变换、冻结结果或研究验收状态。不删离群值，不把缺失填成零，不补造误差条、区间或检验。历史图另存可追溯的派生副本，原件不动。
- **文件保护**：禁止批量删除文件或目录（`rm -rf`、`rmdir /s`、`Remove-Item -Recurse`、循环删除等）。只能逐个删除明确路径；需要批量清理时停下，请用户手动处理。`pubfig` 本身从不删除文件。

- **Read-only template**: never write to, move, add files to, or run scripts that could overwrite the project's template directory (in Krill, `Paper/Introduction/figure/`). Compare its file set and SHA-256 before and after the work with `pf.snapshot_tree()` and `pf.compare_snapshots()`. With the path in the environment variable `PUBFIG_PROTECTED`, the module refuses to write there.
- **One package per figure**: `<figure_id>/` holds `.pdf`, `.tiff`, `.png`, `.svg` of the same name and a UTF-8 `caption.txt`. A multi-panel figure counts as one figure; do not merge or split figures on your own.
- **Text inside the figure**: keep only labels (bold lower-case panel letters; short category, station, place or flow-node names needed to identify objects), axes (titles, units, ticks, latitude and longitude, scale bars) and legends (including the variable, unit and ticks of a colour bar). Overall titles, explanatory panel titles, notes, n, p, r, R², fitted equations, significance stars, methods, sources and conclusions go into the caption.
- **Real LaTeX**: every number, formula and mathematical or scientific symbol in the figure is typeset by a LaTeX engine, including automatic ticks, offsets, colour bars, coordinates, unit exponents and subscripts, legends and table numbers. MathText, plotmath, Unicode superscripts or degree glyphs, or merely wrapping text in `$...$` do not count. If a dependency is missing, record `blocked_latex_dependency` and carry on with other work; never fall back silently.
- **Four formats**: PDF and SVG are true vector files with embedded fonts and, where possible, editable text; PNG and TIFF reach at least 600 dpi at the final print size, TIFF is lossless (LZW); all four come from the same LaTeX typesetting and share the same canvas. Never upscale or wrap a low-resolution bitmap and call it vector.
- **Science unchanged**: do not change data, sample membership, filtering or aggregation rules, axis or colour transforms, frozen results or acceptance status. Do not drop outliers, fill missing values with zero, or invent error bars, intervals or tests. Historical figures get a traceable derived copy; originals stay as they are.
- **File protection**: no batch deletion of files or folders (`rm -rf`, `rmdir /s`, `Remove-Item -Recurse`, loops of deletes). Delete only single, explicit paths; if a bulk clean-up is needed, stop and ask the user to do it. `pubfig` itself never deletes files.

## 工作流程 | Workflow

### 1. 读规范，跑环境检查 | Read the rules, check the environment

先读项目里的图件规范。随后运行最小导出测试，它覆盖刻度、负数、科学计数 offset、经纬度、单位上下标、混合图例、对数色条。

Read the project's figure rules first. Then run the minimal export test, which covers ticks, negative numbers, a scientific-notation offset, coordinates, unit exponents and subscripts, a mixed legend and a log colour bar.

```bash
python <skill>/scripts/check_env.py --out /tmp/pubfig_envcheck
```

退出码 0 表示 xelatex、xdvipdfmx、dvisvgm、PyMuPDF、字体和四格式导出均可用；2 表示 `blocked_latex_dependency`，按输出的缺项修复（macOS 装 MacTeX；Debian/Ubuntu 装 `texlive-xetex texlive-fonts-extra dvisvgm`；`pip install pymupdf`）。输出的 `fonts` 记录实际字体：正文字体按 Arial、Helvetica、TeX Gyre Heros（Helvetica 字形）、DejaVu Sans 的顺序探测；数学运算符按 Fira Math、TeX Gyre DejaVu Math、Latin Modern Math 探测；数学模式中的数字和字母取正文字体，使数字在文本与公式中外观一致。`fallback_used: true` 时须在交付说明中写明实际字体。

Exit code 0 means xelatex, xdvipdfmx, dvisvgm, PyMuPDF, fonts and the four-format export all work; 2 means `blocked_latex_dependency`, and the output lists what to install (MacTeX on macOS; `texlive-xetex texlive-fonts-extra dvisvgm` on Debian/Ubuntu; `pip install pymupdf`). The `fonts` field records the fonts actually used: text font tried in the order Arial, Helvetica, TeX Gyre Heros (a Helvetica design), DejaVu Sans; maths operators in the order Fira Math, TeX Gyre DejaVu Math, Latin Modern Math; digits and letters in maths come from the text font, so numbers look the same in text and formulas. When `fallback_used` is true, name the font actually used in the delivery note.

### 2. 设计图面 | Design the figure

- **先选模版**：数据形态与下文「工作区图形模版」中的某一套相符时，直接调用对应函数，沿用其几何、配色、符号与图例做法；只有没有合适模版时才从头设计，并按本节其余条目执行。
- **尺寸**：双栏宽 183 mm，单栏 89 mm，高度由内容和可读性决定。画布就是最终尺寸（`savefig.bbox=None`），不靠单一格式的 tight 裁切。
- **字号**：轴名、刻度、图例 7–9 pt（模块默认轴名 7.5 pt、刻度与图例 7 pt），面板字母 9–10 pt 粗体。低于 6 pt 须登记并目视复核；任何字形（含上下标）不低于 5 pt，模块已把数学上下标钳制在 5 pt 以上。拥挤时先改布局，不靠缩小字号。
- **符号**：单位直立（`\mathrm`），变量斜体；负号、乘号、度数、比较符写成 LaTeX 数学，例如 `$10^{-3}$`、`$60^{\circ}\mathrm{S}$`、`$\mathrm{m^{2}\,nmi^{-2}}$`、`$\geq 5$`。
- **颜色**：白底、克制配色，默认 Okabe–Ito 色板（`pf.OKABE_ITO`），模版使用蓝紫琥珀三色。同一变量或组别在整组图中颜色、符号、线型、单位、色标一致；不只靠红绿区分，二元对比同时用形状或填充区分，灰度下仍可读。连续正值用感知均匀的顺序色图；有自然中心的有符号量用以该中心为中点的发散色图。
- **布局**：面板字母统一放左上角；图例无边框、不遮数据、不重复；统计图可去掉上右边框，地图和矩阵图按阅读需要保留边框。无装饰性阴影、渐变背景或多余网格。小矩阵与热图用 `pcolormesh` 保持矢量（`imshow` 会在 PDF/SVG 中嵌入位图）；色条用 `pf.vector_colorbar`。
- **影响解释的设置**：轴变换、色标范围、截断、归一化、分箱、平滑、地图范围与投影、航迹连接规则沿用原定义；改变它们须先登记，不以重绘名义重做分析。对数轴遇到零值时用 `symlog` 或在 caption 写明被略去的数量。

- **Template first**: when the data match one of the workspace templates below, call that function and keep its geometry, colours, symbols and legend style; design from scratch only when no template fits, following the rest of this list.
- **Size**: 183 mm for double column, 89 mm for single column; height follows content and legibility. The canvas is the final print size (`savefig.bbox=None`); never tight-crop one format alone.
- **Type size**: axis titles, ticks and legends 7–9 pt (module defaults: 7.5 pt axis titles, 7 pt ticks and legends), panel letters 9–10 pt bold. Text below 6 pt must be recorded and checked by eye; no glyph, scripts included, below 5 pt (the module clamps maths scripts to at least 5 pt). Fix crowding with layout, not smaller type.
- **Symbols**: units upright (`\mathrm`), variables italic; minus, times, degree and comparison signs as LaTeX maths, for example `$10^{-3}$`, `$60^{\circ}\mathrm{S}$`, `$\mathrm{m^{2}\,nmi^{-2}}$`, `$\geq 5$`.
- **Colour**: white background and a restrained palette, Okabe–Ito by default (`pf.OKABE_ITO`); the templates use blue, purple and amber. A variable or group keeps its colour, symbol, line style, unit and colour scale across all figures. Never rely on red versus green alone; give binary contrasts a shape or fill difference as well, so they read in greyscale. Positive continuous values take a perceptually uniform sequential map; signed quantities with a natural centre take a diverging map centred there.
- **Layout**: panel letters top left throughout; legends frameless, off the data and not repeated; statistical plots may drop the top and right spines, maps and matrices keep frames where they help. No decorative shadows, gradient backgrounds or needless grids. Draw small matrices and heat maps with `pcolormesh` so they stay vector (`imshow` embeds a bitmap in PDF and SVG); use `pf.vector_colorbar` for colour bars.
- **Settings that change interpretation**: axis transforms, colour ranges, truncation, normalisation, binning, smoothing, map extent and projection, and track-joining rules keep their original definitions; record any change first and never redo an analysis under the name of a redraw. Zeros on a log axis call for `symlog`, or a caption note giving how many values were left out.

### 3. 绘图代码 | Plotting code

```python
import sys; from pathlib import Path
sys.path.insert(0, "<skill>/scripts")
import pubfig as pf                  # 导入即切换到 PGF 后端 / switches to the PGF backend on import

fonts = pf.use_style()               # 探测字体并设定 rcParams / resolves fonts, sets rcParams
fig = pf.new_figure(pf.WIDTH_DOUBLE_MM, 60)
ax = fig.add_subplot(1, 2, 1)
# ... 绘图 / plotting ...
ax.yaxis.set_major_formatter(pf.fixed_math_formatter(1))
ax.set_xlabel(r"Velocity ($\mathrm{m\,s^{-1}}$)")
pf.panel_label(ax, "a")
print(pf.layout_check(fig))          # 文字重叠或越界时先改布局 / fix overlaps or clipped text first
caption = build_caption(stats)       # 由计算结果拼接 / built from computed values, never typed by hand
meta = pf.export_package(fig, "Figures/unit", "figure_id", caption)
qa = pf.qa_package(Path("Figures/unit/figure_id"))
```

常用工具：`tex_num`、`fixed_math_formatter`、`integer_math_formatter`、`percent_formatter`、`lon_formatter`、`lat_formatter`、`date_formatter`、`UNITS`、`tex_escape`（纯文本中的 `_ % & #` 等）、`vector_colorbar`、`export_tikz_package`（手写 TikZ 示意图走同一导出链）。轴名和图例里的纯文字直接写，LaTeX 以文本模式排版；数字较多的标签可写成数学模式。`export_package` 的输出如下。元数据记录引擎与工具版本、实际字体与探测过程、导言区、全部图内字符串及其 LaTeX 源串、文字审查（`text_audit`）、布局检查、各文件 SHA-256 和执行命令。绘图所用的源数据表也放进 `_build/<figure_id>/`，图包目录只放五个文件。

Helpers: `tex_num`, `fixed_math_formatter`, `integer_math_formatter`, `percent_formatter`, `lon_formatter`, `lat_formatter`, `date_formatter`, `UNITS`, `tex_escape` (for `_ % & #` in plain text), `vector_colorbar`, `export_tikz_package` (hand-written TikZ diagrams through the same chain). Plain words in axis titles and legends are typeset by LaTeX in text mode; labels with many numbers can be written in maths mode. `export_package` writes the layout below. The metadata record engine and tool versions, the fonts used and how they were found, the preamble, every string in the figure with its LaTeX source, the text audit (`text_audit`), the layout check, SHA-256 of every file and the commands run. Source tables used for plotting also go into `_build/<figure_id>/`; the package folder holds the five files only.

```text
<out_dir>/<figure_id>/        <figure_id>.pdf .tiff .png .svg  caption.txt
<out_dir>/_build/<figure_id>/ PGF, TeX wrappers, logs, <figure_id>_export_meta.json, source tables
```

### 4. 写 caption | Write the caption

按 `references/caption_guide.md`。默认英文投稿体；需要双语时英文在前、中文在后，放在同一个 `caption.txt`。图号未定时首行写 `FIGURE`。按需覆盖：图意与各 panel 映射；时段、区域、数据来源与引用；变量、单位、缩写、颜色、符号、线型、色标与变换；样本量及其统计单位；聚合、加权、分箱、筛选、缺失与零值处理；中心统计量、误差或区间定义、实际执行的检验及数值、多重比较处理；视觉简化与结论边界。只写有证据的内容；数学表达保留 LaTeX 源码（如 `$\chi^{2} = 102.9$`）。运行命令、哈希等工程信息放 `_build/`，不进 caption。

Follow `references/caption_guide.md`. The default is an English submission caption; for a bilingual caption put English first and Chinese second in the same `caption.txt`. Start with `FIGURE` while the figure number is open. Cover as needed: what the figure shows and each panel; period, region, data sources and citations; variables, units, abbreviations, colours, symbols, line styles, colour scales and transforms; sample sizes and their units; aggregation, weighting, binning, filtering, missing values and zeros; central statistics, error or interval definitions, the tests actually run with their values, multiplicity handling; visual simplifications and the limits of interpretation. Write only what the evidence supports; keep maths as LaTeX source (such as `$\chi^{2} = 102.9$`). Commands, hashes and other engineering records belong in `_build/`, not in the caption.

### 5. 验收 | Acceptance

```bash
python <skill>/scripts/qa_figure.py OUT/figure_id [OUT/other_id ...] --review-dir OUT/_qa --json OUT/_qa/qa.json
```

机检 `machine_status` 为 `pass` 才算通过；`pass_without_svg_render` 表示缺少 Chrome/Chromium，SVG 未做渲染比对，须补检（`PUBFIG_CHROME` 可指定浏览器路径）。各项含义见 `references/qa_checklist.md`。机检之后必须目视：打开 `--review-dir` 中的最终尺寸渲染图、600 dpi 放大切片和 PNG 对 SVG 对比图，确认无遮挡、截断、溢出、错位、低对比，图例和色条不遮数据，面板对齐，地图的空间比例与经纬度正确。逐条处理 `text_audit`：`statistic_like` 与 `long_text` 多半应移入 caption，`unicode_glyph` 须改为 LaTeX 写法。只有机检与目视都通过，才能报告该图通过。

The machine check passes only with `machine_status` equal to `pass`; `pass_without_svg_render` means Chrome or Chromium was missing and the SVG was not rendered for comparison, so that check is still owed (`PUBFIG_CHROME` sets the browser path). See `references/qa_checklist.md` for every field. After the machine check, look at the figure: open the final-size render, the 600 dpi zoom tiles and the PNG-versus-SVG sheet in `--review-dir`, and confirm that nothing overlaps, is cut off, overflows, is misplaced or has low contrast, that legends and colour bars leave the data clear, that panels align, and that maps have correct proportions and coordinates. Resolve every `text_audit` entry: `statistic_like` and `long_text` usually belong in the caption, and `unicode_glyph` must be rewritten in LaTeX. Report a figure as passed only when both the machine check and the visual check pass.

### 6. 交付与记录 | Delivery and records

- 当前图件的图包放在所属研究单元的图件目录；历史、失败或冻结图另存派生副本（Krill 约定 `Figures/Standardized/<原相对目录>/<figure_id>/`），标明来源版本与状态。
- 修改可复现的绘图入口（脚本或 notebook），保证以后正常运行仍产出合规图包；冻结代码不改，另建读取既有结果的新入口。
- 交付说明写明：实际字体及是否回退、机检结果、目视结论、LaTeX 字形转为路径等可编辑性例外、未解决问题。格式通过不等于科学验收，不改 `accepted`、`supported` 等状态。
- 全工作区迁移时，在 `reports/figure_standardization/<run_id>/` 保存清单、样式参数、执行日志、逐图 QA 和总结，处置状态见 `references/qa_checklist.md`。

- Packages of current figures go to the figure folder of their research unit; historical, failed or frozen figures get a derived copy (Krill: `Figures/Standardized/<original relative path>/<figure_id>/`) that states its source version and status.
- Update the reproducible plotting entry point (script or notebook) so that a normal run keeps producing compliant packages; leave frozen code untouched and add a new entry point that reads saved results.
- The delivery note states the fonts used and any fallback, the machine-check result, the visual verdict, editability exceptions such as LaTeX glyphs saved as paths, and open issues. Passing the format check is not scientific acceptance; do not change statuses such as `accepted` or `supported`.
- For a workspace-wide migration, keep the inventory, style parameters, execution log, per-figure QA and a summary in `reports/figure_standardization/<run_id>/`; status codes are in `references/qa_checklist.md`.

## 工作区图形模版 | Workspace figure templates

四套模版取自 Krill 投稿图（ICES JMS 初投稿，2026-11-21）和相关性分析图，保留原有几何、配色、线型、标注规则，只把数据绑定换成参数。新图遇到同类数据时优先套用，不重新设计。详细参数与原始出处见 `references/templates.md`。

The four templates come from the Krill submission (ICES JMS initial submission, 2026-11-21) and the correlation-analysis figure. They keep the original geometry, colours, line styles and labelling rules; only the data binding became parameters. Use them for new figures with the same kind of data instead of designing again. Parameters and origins are in `references/templates.md`.

| 模版 Template | 函数 Function | 原型 Origin | 适用数据 Data |
|---|---|---|---|
| 小提琴图 Violin | `tpl_violin.violin_panel` (on `tikzscene.Scene/Axis`) | Fig 4–5, `Code/S16/S16_E19/figure45_violin.py` | 按类别比较的重抽样或观测分布；实心/空心区分两种条件；灰色重抽样点；估计值符号；端帽区间或粗色条加白线的双层区间 / resampled or observed distributions by category; filled vs open for two conditions; grey replicate points; estimate symbols; capped bars or a thick bar with a white inner line for two interval levels |
| 环状分位带条形图 Ring | `tpl_ring.ring_chart` | Fig 6, `Code/S16/S16_E19/figure6_ring.py` | 多组带符号的效应或差值，按分位数分段堆叠；零圆，带符号对数或线性半径，组弧与组名，中心图例 / signed effects or differences in groups, stacked by quantile band; zero circle, signed-log or linear radius, group arcs and names, centre key |
| 曲线加边缘密度 Curves with margins | `tpl_curves.curve_panels` | Fig 3, `a_formal.py` (margins after Dual_Cor), amber per `package_p03_amber.py` | 多组曲线与同时置信带，上方自变量密度，右侧拟合值密度 / group curves with simultaneous bands, predictor density on top, fitted-value density on the right |
| 聚类相关矩阵 Correlation matrix | `tpl_corrmatrix.corr_figure` with `pairwise_spearman`, `cluster_order`, `bh`, `group_means` | `Code/figure_standard/entries/catch_cor_mat_clus.py` (Cor-Mat-Clus) | 两两秩相关、与目标变量的相关及成对样本量、变量组间平均相关 / pairwise rank correlations, correlations with a target and pairwise n, mean correlation between variable groups |

共同约定：三组配色为蓝 `#2C7FB8`、紫 `#A184BC`、琥珀 `#E08E2B`（第四色浅粉 `#E48AA0`），填充透明度 0.32/0.42/0.45/0.50，使三种填充在灰度下亮度相近；符号依次为圆、三角、菱形；灰色零线 `#9A9A9A`。小提琴图与环状图直接生成 TikZ 场景（毫米坐标），经 `tikzscene.export_scene` 走与 Matplotlib 图相同的 XeLaTeX 四格式导出；另外两套用 Matplotlib 加 `pubfig`。模版函数遇到超出坐标范围的数据会报错，不会静默裁掉。

Shared conventions: three groups in blue `#2C7FB8`, purple `#A184BC` and amber `#E08E2B` (light pink `#E48AA0` as a fourth), fill opacities 0.32/0.42/0.45/0.50 so the three fills have similar lightness in greyscale; symbols circle, triangle, diamond; grey zero line `#9A9A9A`. The violin and ring templates write TikZ scenes in millimetres and export through `tikzscene.export_scene`, the same XeLaTeX four-format chain as Matplotlib figures; the other two use Matplotlib with `pubfig`. Template functions raise an error when data fall outside the axis range instead of clipping them silently.

## 示例 | Examples

`examples/titanic_demo.py` 与 `examples/titanic_templates.py` 读取 Kaggle Titanic 的 `train.csv`，共生成六个图包；caption 为英中双语，其中样本量、区间与检验数值全部由脚本计算后拼接。

`examples/titanic_demo.py` and `examples/titanic_templates.py` read the Kaggle Titanic `train.csv` and write six packages; their captions are bilingual (English, then Chinese), and every sample size, interval and test value in them is computed by the scripts.

| 图包 Package | 宽度 Width | 内容 Content |
|---|---|---|
| `titanic_survival_by_group` | 183 mm | 舱位与性别、年龄组与性别的生存比例及 Wilson 区间；票价散点（symlog）/ survival by class and sex and by age group, Wilson intervals; fares on a symlog axis |
| `titanic_survival_heatmap` | 89 mm | 舱位乘家庭人数的生存比例矩阵 / survival by class and family size |
| `titanic_violin_bootstrap` | 183 mm | 小提琴模版 / violin template |
| `titanic_ring_contrasts` | 183 mm | 环状模版（线性半径）/ ring template (linear radius) |
| `titanic_partial_effects` | 183 mm | 曲线加边缘密度模版 / curves-with-margins template |
| `titanic_corr_matrix` | 183 mm | 聚类相关矩阵模版 / correlation-matrix template |

```bash
python <skill>/examples/titanic_demo.py --csv train.csv --out OUT
python <skill>/examples/titanic_templates.py --csv train.csv --out OUT
python <skill>/scripts/qa_figure.py OUT/titanic_* --review-dir OUT/_qa
```

## 环境与已知限制 | Environment and known limits

- 依赖：TeX Live（xelatex、xdvipdfmx、dvisvgm，宏包 fontspec、unicode-math、pgf；本 skill 在 TeX Live 2023 与 dvisvgm 3.2.1 上验证，Krill 的 Mac 环境为 TeX Live 2025 与 dvisvgm 3.4 以上）、Python 3.10 以上、matplotlib 3.8 以上、numpy、scipy（相关矩阵模版）、Pillow、PyMuPDF；SVG 渲染比对需 Chrome 或 Chromium。
- Fira Math 在完整版 TeX Live 中自带（`FiraMath-Regular.otf`）。装有 Lete Sans Math（`LeteSansMath.otf`）时，度数圈 `^{\circ}` 改由它提供，7 pt 下更清楚；缺它时度数圈偏小，地图类图件须放大核对。
- 环境变量：`PUBFIG_TEXT_FONT`、`PUBFIG_MATH_FONT` 按名称前缀强制字体；`PUBFIG_PROTECTED` 设只读目录（多个用路径分隔符连接）；`PUBFIG_SCRATCH` 设临时目录；`PUBFIG_CHROME` 设浏览器路径。
- 模块以临时文件加原子替换写出（兼容 iCloud 的 dataless 占位文件），临时文件在系统临时目录下按图号覆盖，从不删除。
- LaTeX 导出链若只能把部分字形存为路径，按可编辑性例外登记，并保留 PGF 源、导言区与可复现入口；不得把公式截图贴进矢量图。

- Requirements: TeX Live (xelatex, xdvipdfmx, dvisvgm; packages fontspec, unicode-math, pgf; tested here with TeX Live 2023 and dvisvgm 3.2.1, while the Krill Mac runs TeX Live 2025 and dvisvgm 3.4 or later), Python 3.10 or later, matplotlib 3.8 or later, numpy, scipy (correlation template), Pillow, PyMuPDF; Chrome or Chromium for the SVG render comparison.
- Fira Math ships with a full TeX Live (`FiraMath-Regular.otf`). If Lete Sans Math (`LeteSansMath.otf`) is installed, it supplies the degree ring of `^{\circ}`, which then reads better at 7 pt; without it the ring is small, so zoom in on maps to check.
- Environment variables: `PUBFIG_TEXT_FONT` and `PUBFIG_MATH_FONT` force a font by name prefix; `PUBFIG_PROTECTED` lists read-only folders (joined with the path separator); `PUBFIG_SCRATCH` sets the scratch folder; `PUBFIG_CHROME` sets the browser path.
- Files are written through a temporary sibling and an atomic replace (safe with iCloud dataless placeholders); scratch files live in the system temp folder, are overwritten per figure and are never deleted.
- If the LaTeX chain can save some glyphs only as paths, record an editability exception and keep the PGF source, preamble and reproducible entry point; never paste an image of a formula into a vector file.
