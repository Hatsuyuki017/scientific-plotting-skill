# 图件标准全文（整理版）| The figure standard in full

来源：Krill 工作区 `Document/FIGURE_STANDARD.md`，2026-10-10 生效，及根目录 `AGENTS.md`、`AGENT.md`、`CLAUDE.md` 的摘要条款。本文按原八节结构整理，Krill 专有的路径与约定以「Krill：」标出，其余条款对任何项目通用。

Source: the Krill workspace `Document/FIGURE_STANDARD.md`, effective 2026-10-10, with the summary rules in the root `AGENTS.md`, `AGENT.md` and `CLAUDE.md`. The eight sections follow the original. Paths and conventions specific to Krill are marked "Krill:"; everything else applies to any project.

## 1. 适用范围与优先顺序 | Scope and precedence

- 适用于项目自行生成的主图、补充图、地图、统计图、诊断图、方法示意图，以及作为图件导出的表格。新增和修改的图件都须遵守。
- 全项目规范化须覆盖所有自绘独立图件，包括历史分析图；检查范围包括图件目录、论文、结果、报告、研究笔记、代码与 notebook 内嵌输出等实际出图位置。Krill：`Figures/`、`Paper/`、`Result/`、`reports/`、`research_notes/`。
- 文献原图、第三方示例、原始照片或截图、扫描件、地图底图等输入素材，以及整份报告或论文 PDF，不属于重绘对象，登记类别与排除理由即可。
- 用户当前的明确指令优先。本标准取代旧文档中冲突的样式与导出约定（如默认 Times New Roman、只导出三格式、300 dpi、图内大标题），不改变研究方案、数据定义、冻结规则、科学结论和验收状态。
- 只读样板目录不得改写、移动、重命名、补文件或重新导出，也不运行会间接覆盖它的脚本，保护持续有效。Krill：`Paper/Introduction/figure/`，该样板只有 PDF、SVG、600 dpi PNG 与 caption，缺 TIFF；这一差异不豁免其他图件的四格式要求，也不构成修改样板的理由。
- 参考论文用于学习布局、图例、坐标与 caption 的分工，不照抄其数据、结论或违规的图内文字。未指定期刊时，下列数值是项目默认值；投稿时核对期刊最新指南，另导出投稿版并记录差异。

- Applies to every figure the project makes itself: main and supplementary figures, maps, statistical and diagnostic plots, method diagrams, and tables exported as figures. New and revised figures must comply.
- A project-wide standardisation covers every self-made figure, historical analysis figures included, wherever figures are produced: figure folders, papers, results, reports, research notes, code and notebook outputs. Krill: `Figures/`, `Paper/`, `Result/`, `reports/`, `research_notes/`.
- Figures from the literature, third-party examples, photographs or screenshots, scans, map base layers and other inputs, and whole report or paper PDFs, are not redrawn; record their category and the reason for exclusion.
- The user's explicit instructions come first. This standard replaces conflicting style and export rules in older documents (for example Times New Roman by default, three formats only, 300 dpi, large in-figure titles); it does not change research plans, data definitions, freeze rules, scientific conclusions or acceptance status.
- The read-only template folder is never rewritten, moved, renamed, added to or re-exported, and no script that could overwrite it indirectly is run; the protection stays in force. Krill: `Paper/Introduction/figure/`, which holds PDF, SVG, 600 dpi PNG and caption but no TIFF; that gap neither exempts other figures from the four formats nor justifies editing the template.
- Reference papers show how layout, legends, coordinates and captions divide the work; do not copy their data, conclusions or non-compliant in-figure text. Without a target journal, the numbers below are project defaults; before submission check the journal's current guidelines and export a separate submission version, recording the differences.

## 2. 每图一个完整图包 | One complete package per figure

```text
<所属章节或研究单元的图件目录 | figure folder of the section or unit>/<figure_id>/
    <figure_id>.pdf
    <figure_id>.tiff
    <figure_id>.png
    <figure_id>.svg
    caption.txt
```

- 一张可独立引用的完整图件对应一个稳定 `figure_id` 与一个文件夹。多面板组合图整体算一张；不擅自拼接独立图，也不为整理目录拆开组合图。
- 四个文件来自同一绘图对象或同一可复现矢量母版，数据、画幅、裁切、字体、布局、色标、图例一致。扩展名统一小写 `.tiff`，不能只改扩展名伪装格式。
- `caption.txt` 为 UTF-8 纯文本，集中保存完整 caption：整图标题、各 panel 说明与全部解释性文字。不能只给外部链接，也不能只藏在脚本、Markdown 或论文正文中。
- 源代码与 notebook 留在原研究单元的代码目录；数据、来源、运行命令、QA 记录放对应 source/QA 位置并在清单中关联。图包至少有上述五个文件，可加入必要的图源数据或元数据，不混入无关图件与临时版本。（`pubfig` 把源数据与元数据放在 `_build/<figure_id>/`，图包目录保持五个文件。）
- 可编辑的当前文档对旧图路径的引用同步改到规范图包；历史归档与冻结快照保持原路径与原内容，通过清单关联新副本。

- Each complete, independently citable figure has one stable `figure_id` and one folder. A multi-panel figure counts as one; do not merge separate figures or split a combined figure to tidy folders.
- The four files come from the same plotting object or the same reproducible vector master, with identical data, canvas, cropping, fonts, layout, colour scales and legends. Use the lower-case extension `.tiff`; renaming an extension does not change a format.
- `caption.txt` is UTF-8 plain text holding the whole caption: figure title, panel descriptions and every explanation. An external link, or text hidden in a script, Markdown file or paper body, does not replace it.
- Source code and notebooks stay in the unit's code folder; data, sources, run commands and QA records go to their source and QA locations and are linked in the inventory. A package has at least the five files and may add necessary source data or metadata, never unrelated figures or temporary versions. (`pubfig` keeps source data and metadata in `_build/<figure_id>/`, so the package folder holds the five files.)
- References to old figure paths in editable current documents are updated to the standard package; historical archives and frozen snapshots keep their paths and content and are linked to the new copy through the inventory.

## 3. 图内文字边界 | Text inside the figure

| 类别 Category | 可留在图内 Allowed in the figure | 写入 caption.txt Goes to caption.txt |
|---|---|---|
| Label | 小写粗体面板字母 a, b, c；辨认对象必需的简短类别、站位、地名、节点或流程框标签 / bold lower-case panel letters; short category, station, place, node or flow-box names needed to identify objects | 整图标题、说明性 panel 标题、长句、背景、结论、方法段落、注释框 / figure titles, explanatory panel titles, long sentences, background, conclusions, method paragraphs, note boxes |
| Axis | 轴名、单位、刻度、必要的变换标记、经纬度；正确校准的比例尺及单位 / axis titles, units, ticks, necessary transform marks, coordinates; calibrated scale bars with units | 变换公式推导、轴定义的长篇解释、采样与筛选规则 / derivations of transforms, long axis definitions, sampling and filtering rules |
| Legend | 颜色、线型、符号对应的简短对象名；colorbar 的变量、单位与刻度 / short names for colours, line styles and symbols; colour-bar variable, unit and ticks | 样本量、统计检验、结果解读、限制、数据来源与引用 / sample sizes, tests, interpretation, limitations, data sources and citations |

- 不加图内总标题、suptitle、副标题、脚注、长段说明、来源水印或文件名。`n`、`p`、`r`、`R²`、拟合方程、显著性星号及其比较关系移入 caption，并写明对应 panel 或组别；不能伪装成 legend 或 label 留在图内。
- 图面仍须能识别变量与图形编码，不得删去必要的轴单位、地名、组别、色标、比例尺或流程节点名。月份、季节等简短类别可作为图例保留，详细时段、样本量、研究区说明放 caption。
- 表格的行列标题、单位与数据单元格是表格主体，保留；表题、脚注、缩写与检验解释进 caption，并保留原生可编辑表格或 CSV/TeX 来源。作为独立图件交付的表格同样提供四格式图包。
- 迁移前后逐项核对文字：移出图面的信息必须出现在对应 caption；旧文案与证据不符时登记问题并依真实来源修订，不得编造缺失信息。

- No overall title, suptitle, subtitle, footnote, long explanation, source watermark or file name in the figure. Move `n`, `p`, `r`, `R²`, fitted equations, significance stars and the comparisons they refer to into the caption, naming the panel or group; do not keep them in the figure disguised as legend or label text.
- The figure must still identify its variables and encodings; keep necessary units, place names, groups, colour scales, scale bars and flow-node names. Short categories such as months or seasons may stay as legend entries; exact periods, sample sizes and study-area details go to the caption.
- Row and column headings, units and data cells are the body of a table and stay; the table title, footnotes, abbreviations and test explanations go to the caption, and the native editable table or its CSV/TeX source is kept. A table delivered as a figure also gets the four-format package.
- Check the text item by item before and after migration: everything moved out of the figure must appear in the caption; where old wording contradicts the evidence, record the problem and correct it from the real source; never invent missing information.

## 4. 视觉与技术默认值 | Visual and technical defaults

### 尺寸、字体与线条 | Size, type and lines

- 按最终印刷尺寸设计：双栏宽 183 mm，简单单栏图 89 mm；高度由内容与可读性决定，投稿时再查期刊高度限制。不靠巨大画布、极小字或大量留白回避排版问题。
- 无衬线字体：优先 Arial，不可用时显式改用 Helvetica 或 DejaVu Sans 并记录实际字体；整组图统一，不得静默回退。（`pubfig` 在 Linux 上把 TeX Gyre Heros 作为 Helvetica 字形使用，并在元数据中写明。）
- 最终尺寸下轴名、刻度、legend 通常 7–9 pt，面板字母 9–10 pt 粗体；拥挤时先调布局。低于 6 pt 须专项记录并目视复核；含上下标在内的实际字形不得小于 5 pt。单位、负号、希腊字母、上下标与数学字体必须正确且协调。
- 面板字母位置统一，优先左上角；同类面板对齐、间距稳定；保持原 panel 语义与对照关系，共享 legend 或 colorbar 的映射须明确。
- 线宽有层次：轴线约 0.5–1.0 pt，数据线约 0.8–1.5 pt，按最终尺寸检查。统计图可弱化上、右边框；地图与矩阵图按阅读需要保留边框。

- Design at the final print size: 183 mm for double column, 89 mm for simple single-column figures; height follows content and legibility, and journal height limits are checked at submission. Huge canvases, tiny type or wide margins are not layout solutions.
- Sans-serif type: Arial first; if unavailable, switch explicitly to Helvetica or DejaVu Sans and record the font used; one font for the whole set, never a silent fallback. (`pubfig` uses TeX Gyre Heros as the Helvetica design on Linux and records it in the metadata.)
- At final size, axis titles, ticks and legends are usually 7–9 pt and panel letters 9–10 pt bold; fix crowding with layout first. Text below 6 pt must be recorded and checked by eye; no glyph, scripts included, may be smaller than 5 pt. Units, minus signs, Greek letters, scripts and maths fonts must be correct and consistent.
- Panel letters sit in one place, top left preferred; similar panels align with steady spacing; keep the original panel meaning and comparisons, and make the mapping of a shared legend or colour bar explicit.
- Line weights form a hierarchy: axes about 0.5–1.0 pt, data lines about 0.8–1.5 pt, checked at final size. Statistical plots may lighten the top and right spines; maps and matrices keep frames where they help reading.

### 数字、公式与符号：强制 LaTeX 渲染 | Numbers, formulas and symbols: real LaTeX required

- 图中所有数字、公式、变量与数学或科学符号由实际 LaTeX 引擎排版，覆盖主次刻度、自动科学计数与 offset、对数刻度、经纬度与度分秒、比例尺、日期年份季节、图例与混合文本中的数字、表格数据、单位指数、上下标、希腊字母、正负号、乘号、比较符、百分号、度数；子图与 inset 同样适用。
- 可接受的链路：Matplotlib `text.usetex=True`；经 LaTeX、XeLaTeX 或 LuaLaTeX 编译的 PGF/TikZ（`pubfig` 采用 PGF 后端加 XeLaTeX）；R 等原有后端的等效链路。仅写 `$...$`、设置 `mathtext.fontset` 或 `useMathText`、调用 MathText 或 plotmath、用 Unicode 字符或数学字体替换，都不构成 LaTeX 渲染。
- 数学语义正确：变量斜体、单位直立，上下标明确，乘号与负号正确。示例：`$10^{-3}$`、`$60^{\circ}\mathrm{S}$`、`$\mathrm{m}^{2}\,\mathrm{nmi}^{-2}$`。
- 正文字体与 LaTeX 数学字体须协调。在绘图库里指定 Arial 不等于 LaTeX 使用了 Arial；采用 XeLaTeX/LuaLaTeX 字体链时记录字体、宏包、导言区并核对最终文件。数据点、线段、箭头几何与底图仍由绘图后端绘制。
- 正式出图前先做最小编译与导出验证，覆盖刻度、负数、科学计数、经纬度、单位、上下标与混合图例（`scripts/check_env.py`）。缺依赖时修复；确实无法完成时标记 `blocked_latex_dependency`，记录原因并继续不受影响的工作，禁止降级后宣称通过。
- 四种格式来自同一套 LaTeX 排版结果，可由验证过的矢量母版派生 PNG/TIFF。PDF 保留嵌入字体与文字对象，SVG 保留可编辑文字。导出链只能把部分字形存为矢量路径时，作为明确登记的可编辑性例外，同时交付 LaTeX 源串、导言区、字体与引擎信息和可复现入口，在 QA 中列出涉及对象；不得冒称路径为可编辑文字，不得把公式截图贴进矢量图。
- 该要求只规定排版方式，不增加图内允许的内容；拟合方程、检验摘要仍按第 3 节放进 caption。caption 保持纯文本，数学表达保存清晰的 LaTeX 源码。

- Every number, formula, variable and mathematical or scientific symbol in a figure is typeset by a real LaTeX engine: major and minor ticks, automatic scientific notation and offsets, log ticks, coordinates and degrees-minutes-seconds, scale bars, dates, years and seasons, numbers in legends and mixed text, table data, unit exponents, scripts, Greek letters, plus-minus, times, comparison, percent and degree signs; subplots and insets included.
- Accepted chains: Matplotlib `text.usetex=True`; PGF/TikZ compiled by LaTeX, XeLaTeX or LuaLaTeX (`pubfig` uses the PGF backend with XeLaTeX); equivalent chains for R or other existing backends. Writing `$...$` only, setting `mathtext.fontset` or `useMathText`, calling MathText or plotmath, or substituting Unicode characters or maths fonts is not LaTeX rendering.
- Mathematical meaning is correct: italic variables, upright units, clear scripts, proper times and minus signs. Examples: `$10^{-3}$`, `$60^{\circ}\mathrm{S}$`, `$\mathrm{m}^{2}\,\mathrm{nmi}^{-2}$`.
- Text and LaTeX maths fonts must match. Setting Arial in a plotting library does not make LaTeX use Arial; with a XeLaTeX or LuaLaTeX font chain, record fonts, packages and preamble and check the final files. Data points, line segments, arrow geometry and base maps are still drawn by the plotting backend.
- Before real figures, compile and export a minimal test covering ticks, negative numbers, scientific notation, coordinates, units, scripts and a mixed legend (`scripts/check_env.py`). Fix missing dependencies; if that is impossible, mark `blocked_latex_dependency`, record why and continue unaffected work; never downgrade and then claim a pass.
- All four formats come from one LaTeX typesetting result; PNG and TIFF may be derived from a verified vector master. PDF keeps embedded fonts and text objects, SVG keeps editable text. If the chain can store some glyphs only as vector paths, that is a recorded editability exception: deliver the LaTeX source strings, preamble, font and engine information and a reproducible entry point, and list the affected objects in QA; never present paths as editable text or paste an image of a formula into a vector file.
- This rule governs typesetting only and adds nothing to what may appear in the figure; fitted equations and test summaries still go to the caption under section 3. Captions stay plain text, with maths kept as clear LaTeX source.

### 颜色、布局与科学语义 | Colour, layout and scientific meaning

- 白色背景，克制配色，无装饰性阴影、立体效果、渐变背景或无必要网格；图例简洁、无边框，不遮挡数据、不重复。
- 同一变量或组别在整组图中颜色、符号、线型、单位、色标定义一致；不只靠红绿区分。连续正值用感知均匀顺序色图，有明确中心的有符号量用发散色图。灰度与色觉差异下主要比较仍可读。
- 轴变换、色标范围、截断、归一化、分箱、平滑、聚合、地图范围与投影、航迹连接规则会影响解释，不当作样式随意改；默认沿用原定义，发现问题先登记，需改动的图列为待处理。
- 不删除离群值，不把缺失填成零，不把记录数当独立样本量，不制造显著性；没有证据的误差条、CI、检验与方法说明不得补造。

- White background, restrained colours, no decorative shadows, 3D effects, gradient backgrounds or needless grids; legends simple, frameless, off the data and not repeated.
- A variable or group keeps the same colour, symbol, line style, unit and colour-scale definition across the set; never rely on red versus green alone. Positive continuous values take a perceptually uniform sequential map; signed values with a clear centre take a diverging map. The main comparisons must survive greyscale and colour-vision differences.
- Axis transforms, colour ranges, truncation, normalisation, binning, smoothing, aggregation, map extent and projection, and track-joining rules shape interpretation and are not styling choices; keep the original definitions, record problems first, and list figures that need such a change as pending.
- Do not drop outliers, fill missing values with zero, count records as independent samples or manufacture significance; never add error bars, CIs, tests or method notes without evidence.

### 四格式导出 | Four-format export

| 格式 Format | 条件 Requirements |
|---|---|
| PDF | 真矢量线条、标记与文字；字体嵌入，尽量保持可编辑文字；单页，无裁切与乱码。不能把 PNG 整张封装后称为矢量图。/ True vector lines, markers and text; embedded fonts, editable text where possible; one page, no cropping or garbled text. A PNG wrapped in a PDF is not a vector figure. |
| SVG | 保留矢量对象，优先可编辑文字，字体明确，无失效的外部图片或字体依赖；LaTeX 字形路径按例外登记。/ Vector objects, editable text preferred, explicit fonts, no broken external image or font references; LaTeX glyph paths recorded as an exception. |
| PNG | 按最终物理尺寸从绘图源或矢量母版导出，不低于 600 dpi；核对实际像素与 DPI 元数据。/ Exported from the plotting source or vector master at final physical size, at least 600 dpi; check the actual pixels and DPI metadata. |
| TIFF | 与 PNG 同画幅，不低于 600 dpi，LZW 或 ZIP 无损压缩，RGB 白底，可完整打开，不用 JPEG 压缩。/ Same canvas as the PNG, at least 600 dpi, lossless LZW or ZIP, RGB on white, opens completely, no JPEG compression. |

- 极细线条或高密度线稿可把 PNG/TIFF 提到 1200 dpi 并记录原因；高 DPI 不能替代质量验收。
- 核对 像素数 ≈ 最终尺寸(mm) ÷ 25.4 × dpi，例如 183 mm 在 600 dpi 约 4323 px；不能只改 DPI 标签或放大低清图。
- PDF/SVG 的质量由矢量完整性、物理尺寸和文字决定，不用「600 dpi PDF」描述矢量质量。图内确需栅格场或底图时，记录来源与有效分辨率，插值不能宣称提高空间分辨率；轴、字、图例仍为矢量。
- `pdf.fonttype=42`、`svg.fonttype='none'` 只是部分导出设置，不能保证 LaTeX 输出的字体类型或可编辑性，更不能代替真实 LaTeX；须检查最终文件。沿用原有可复现绘图语言与数据流程，不为统一风格重写科学计算。
- 各格式边界一致，不能单独对某一格式 tight 裁切；读取最终文件验证，不只看源代码里的参数。

- Very fine line art may raise PNG and TIFF to 1200 dpi, with the reason recorded; high DPI does not replace quality checks.
- Check pixels ≈ final size (mm) ÷ 25.4 × dpi, for example about 4323 px for 183 mm at 600 dpi; never just change the DPI tag or upscale a low-resolution image.
- The quality of PDF and SVG lies in vector integrity, physical size and text; "600 dpi PDF" does not describe vector quality. If a raster field or base map is needed inside a figure, record its source and effective resolution; interpolation does not raise spatial resolution; axes, text and legends stay vector.
- `pdf.fonttype=42` and `svg.fonttype='none'` are partial export settings; they guarantee neither the font type nor the editability of LaTeX output and do not replace real LaTeX; inspect the final files. Keep the existing reproducible plotting language and data flow; do not rewrite scientific computations to unify style.
- All formats share the same bounds; never tight-crop one format alone; verify the final files, not the parameters in the source code.

## 5. Caption 内容契约 | Caption contract

默认英文投稿体；已有中文说明无损整合，需要双语时放在同一个 `caption.txt`。图号未定时用 `FIGURE` 或稳定图 ID，不编造正文序号。按图件需要覆盖以下各项：

The default is an English submission caption; existing Chinese text is merged without loss, and a bilingual caption stays in one `caption.txt`. While the figure number is open, use `FIGURE` or the stable figure ID; never invent a number. Cover, as the figure requires:

1. 简短图题、图件表达的对象及每个 panel 的映射。/ A short title, what the figure shows and the mapping of each panel.
2. 研究时段、区域、数据来源与有效引用；变量、单位、缩写、颜色、符号、线型、色标与变换的解释。/ Study period, region, data sources and valid citations; variables, units, abbreviations, colours, symbols, line styles, colour scales and transforms.
3. 样本量及其统计单位，以及观测、网次、航次、站位、网格等层级；重复记录不当独立重复。/ Sample sizes and their units, and the level (observation, haul, cruise, station, grid cell); repeated records are not independent replicates.
4. 聚合、加权、分箱、筛选、缺失与零值处理；投影、范围、网格、航迹连接或裁切等影响读图的规则。/ Aggregation, weighting, binning, filtering, missing values and zeros; projection, extent, grid, track joining or clipping rules that affect reading.
5. 中心统计量、误差条或区间定义、实际执行的检验、多重比较处理与对应 panel 的数值；只报告有证据的项目。/ Central statistics, error-bar or interval definitions, the tests actually run, multiplicity handling and the values for each panel; report only what the evidence supports.
6. 必要的图像处理或视觉简化说明；描述性、探索性、历史、被替代、不可检验、缺失或拒收等限制，以及结论边界。/ Necessary notes on image processing or visual simplification; limitations such as descriptive, exploratory, historical, superseded, untestable, missing or rejected status; the limits of the conclusions.

不以「见正文或脚本」替代读图必需的信息。运行命令、软件环境、哈希等工程信息放清单或 QA，不堆进投稿 caption。

"See text" or "see script" never replaces information needed to read the figure. Run commands, software environments, hashes and other engineering records go to the inventory or QA, not into the submission caption.

## 6. 历史迁移与可复现性 | Migration of historical figures and reproducibility

- 先清点、分类，再按稳定 `figure_id` 改造；同图不同格式与完全相同的备份建立映射去重，不按文件数计图件数。不同历史数据或方法版本不可合并成一张「最新图」。
- 保存修改前的文件清单、哈希、源码与数据对应关系及已有状态。优先由原绘图脚本或 notebook 重绘；代码含分析与绘图时，分离出只读既有结果的绘图入口，避免触发新的分析、下载、冻结或验收状态更新。
- 允许从固定图源按原定义执行绘图必需的无变更转换与汇总，并核对数值一致；不授权重新拟合模型、选择参数、计算新的科学响应或改变统计定义。
- 原始数据、冻结参数与源码、已验收结果、历史运行、失败证据、快照与归档保持原样。历史或冻结图的规范化版本写入新的派生图包（Krill：`Figures/Standardized/<原相对目录>/<figure_id>/`），注明来源版本与历史或失败状态，不替换原证据，也不升级为当前科学结果。
- 普通当前图件可在原图件目录下新增规范图包，调整可编辑的绘图入口与当前引用；散放的旧图不删除，记为 legacy 或 superseded 并指向新图包。
- 缺代码或图源时先查原 notebook、表格或可信矢量母版；无法核实来源或只能放大低清位图时，标记 `blocked_missing_source` 并记录缺口，继续其他图件。不得伪造数据、从像素臆测数值，或把低清封装的四格式判为完成。
- 修改可编辑绘图源，使正常运行即输出合规图包；冻结代码使用独立的新绘图入口并保留原文件与哈希；同步维护 notebook 与脚本，避免下次运行恢复旧样式。
- 禁止批量删除文件或目录，包括 `del /s`、`rd /s`、`rmdir /s`、`Remove-Item -Recurse`、`rm -rf`，以及用其他工具或循环实现的等价操作。只能针对单个明确文件路径删除；需要批量清理时停止该步骤，请用户手动处理。

- Inventory and classify first, then convert by stable `figure_id`; map different formats of the same figure and identical backups to one entry instead of counting files. Never merge different historical data or method versions into one "latest" figure.
- Save the file list, hashes, code-to-data links and existing status before any change. Redraw from the original script or notebook where possible; where code mixes analysis and plotting, split off a plotting entry point that only reads saved results, so that no new analysis, download, freeze or status update is triggered.
- Unchanged conversions and summaries needed for plotting may be run on fixed sources under the original definitions, with values checked to match; refitting models, choosing parameters, computing new scientific responses or changing statistical definitions is not allowed.
- Raw data, frozen parameters and code, accepted results, historical runs, evidence of failures, snapshots and archives stay as they are. Standardised versions of historical or frozen figures go to new derived packages (Krill: `Figures/Standardized/<original relative path>/<figure_id>/`) that state the source version and historical or failed status; they neither replace the original evidence nor become current results.
- Ordinary current figures may get a new standard package in their own figure folder, with the editable plotting entry and current references updated; loose old figures are not deleted but marked legacy or superseded and pointed to the new package.
- When code or source data are missing, look for the original notebook, table or a trusted vector master; if the source cannot be verified or only a low-resolution bitmap exists, mark `blocked_missing_source`, record the gap and continue with other figures. Never fabricate data, read values off pixels, or count wrapped low-resolution files as finished.
- Edit the plotting source so that a normal run outputs compliant packages; frozen code gets its own new plotting entry point with the original files and hashes kept; keep notebooks and scripts in step so that the next run does not restore the old style.
- No batch deletion of files or folders, including `del /s`, `rd /s`, `rmdir /s`, `Remove-Item -Recurse`, `rm -rf`, or the same effect through other tools or loops. Delete only single explicit file paths; if bulk clean-up is needed, stop that step and ask the user to do it.

## 7. 逐图验收与完成判据 | Per-figure acceptance and completion

不能用「脚本运行成功」「文件存在」「DPI 足够」或「看起来像期刊图」代替以下核查：

"The script ran", "the files exist", "the DPI is high enough" or "it looks like a journal figure" do not replace these checks:

1. **范围闭合 Scope**：清单涵盖所有候选，每个原图或重复副本有明确处置（见 `qa_checklist.md`）；历史派生图有单独版本映射。/ The inventory covers every candidate and each original or duplicate has an explicit status (see `qa_checklist.md`); historical derived figures have their own version mapping.
2. **五文件齐全 Five files**：四格式与 caption 实际存在且可打开；文件名、物理尺寸、像素、DPI、色彩模式合规。/ The four formats and the caption exist and open; names, physical size, pixels, DPI and colour mode comply.
3. **四格式一致 Consistency**：逐图检查渲染，panel 数、数据层、边界、图例、裁切一致；允许正常抗锯齿差异，不允许缺字、缺线或布局变化。/ Renders agree in panel count, data layers, bounds, legends and cropping; ordinary anti-aliasing differences are fine, missing text or lines or layout changes are not.
4. **视觉复核 Visual review**：在最终印刷尺寸与放大视图下查看；无文字或标记遮挡、截断、溢出、错位、低对比；图例与色条不遮数据，面板对齐；地图检查空间比例、经纬度、底图与数据位置。/ Look at final print size and zoomed views; no overlapping, clipped, overflowing, misplaced or low-contrast text or marks; legends and colour bars leave the data clear and panels align; maps have correct proportions, coordinates, base layers and data positions.
5. **文字、LaTeX 与 caption Text, LaTeX and caption**：提取并检查图内文字，无违规解释性内容；移出的文字在 caption 中有对应，符号、单位、分面、统计单位与解释边界准确。在实际绘制完成后登记所有数字与数学文本对象及其 LaTeX 源串，覆盖自动 ticks、offset、colorbar、地理标签、图例、inset、表格；提供引擎与版本、导言区和调用记录，确认无 MathText 或普通文本回退。路径形式的 LaTeX 字形按例外记录并目视核对。/ Extract and check the figure text for non-compliant explanations; everything moved out appears in the caption, with correct symbols, units, facets, statistical units and limits. After drawing, record every number and maths text object with its LaTeX source, including automatic ticks, offsets, colour bars, geographic labels, legends, insets and tables; provide the engine and version, preamble and call records, and confirm there is no MathText or plain-text fallback. LaTeX glyphs saved as paths are recorded as an exception and checked by eye.
6. **科学内容不变 Science unchanged**：图源数据、样本成员、过滤与聚合规则、绘图数值与原可追溯结果一致；原输入、冻结结果与历史证据哈希不变，不用整体重跑覆盖制造一致。/ Source data, sample membership, filtering and aggregation rules and plotted values match the traceable original results; hashes of original inputs, frozen results and historical evidence are unchanged; agreement is never produced by rerunning everything over the originals.
7. **可复现与保护 Reproducibility and protection**：给出实际执行的重绘命令、源码、环境与字体、结果路径；复查只读样板目录的文件集合与 SHA-256 与修改前一致，不能凭「没直接编辑」认定未改动。/ Give the redraw commands actually run, source code, environment and fonts, and output paths; re-check that the file set and SHA-256 of the read-only template folder match the state before the work; "we did not edit it directly" is not evidence.

全项目迁移在 `reports/figure_standardization/<run_id>/` 保存清单、样式参数记录、执行日志、逐图 QA 与总结。只有全部适用图件通过才能报告「全工作区格式统一完成」；仍有阻塞时报告实际完成数量与具体缺口。格式通过不等于新的科学验收，不得修改 `accepted`、`supported` 等研究状态。

A project-wide migration keeps the inventory, style parameters, execution log, per-figure QA and a summary in `reports/figure_standardization/<run_id>/`. Report the workspace as fully standardised only when every applicable figure passes; otherwise report how many are done and the specific gaps. A format pass is not a new scientific acceptance; do not change research statuses such as `accepted` or `supported`.

## 8. 样板与依据（Krill）| Templates and references (Krill)

- 主要样板：`Paper/Introduction/figure/`（7 个图包，重点为 South Orkney 双季航迹图与 2020/21 月度 NASC 图）：图面保留面板、坐标、图例与必要地名，详细说明集中在 caption。
- 参考论文：`reference/acoustic-environment/` 下 McBride et al. (2021) Figure 6、Nardelli et al. (2021) Figure 6、Perry et al. (2019) Figure 5、Silk et al. (2016) Figure 2，学习分面对齐、地图与 colorbar、多组别比较和 caption 解码。
- 外部技术参考：Nature 的 figure 准备与面板导出指南（矢量、字体嵌入、配色、最终尺寸概念）；Matplotlib 官方的 usetex、mathtext 与 PGF 后端文档。工作区的 600 dpi、字号与四格式要求不宣称为所有期刊的统一规定。

- Main template: `Paper/Introduction/figure/` (7 packages, chiefly the two-season South Orkney track map and the 2020/21 monthly NASC map): panels, coordinates, legends and necessary place names stay in the figure; detailed explanation goes to the caption.
- Reference papers in `reference/acoustic-environment/`: McBride et al. (2021) Figure 6, Nardelli et al. (2021) Figure 6, Perry et al. (2019) Figure 5, Silk et al. (2016) Figure 2, for facet alignment, maps and colour bars, multi-group comparison and how captions decode a figure.
- External technical references: Nature's guides on preparing figures and exporting panels (vector output, embedded fonts, colour, final size); the Matplotlib documentation on usetex, mathtext and the PGF backend. The workspace's 600 dpi, type-size and four-format rules are not claimed to be universal journal requirements.
