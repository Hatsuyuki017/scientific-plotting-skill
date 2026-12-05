# 逐图验收清单 | Per-figure acceptance checklist

## 机检 | Machine checks (`scripts/qa_figure.py` / `pf.qa_package`)

| 字段 Field | 通过条件 Pass condition | 对应规范 Rule |
|---|---|---|
| `files_present`, `unexpected_files` | 五个文件都在，图包目录无其他文件 / all five files present, nothing else in the package folder | §2 |
| `pdf_pages`, `pdf_mm`, `svg_mm`, `sizes_agree_mm` | PDF 单页；PDF 与 SVG 物理尺寸一致，等于设计尺寸 / one-page PDF; PDF and SVG have the same physical size, equal to the design size | §4 size, consistency |
| `pdf_text_chars` | 大于 0，PDF 中有真实文字对象 / above 0: the PDF holds real text objects | PDF editable text |
| `pdf_fonts_all_embedded`, `pdf_fonts_only_latex_set`, `pdf_type3_fonts` | 全部嵌入；只来自解析出的 LaTeX 字体集；无 Type 3 / all embedded; only fonts of the resolved LaTeX set; no Type 3 | embedded fonts, no fallback |
| `pdf_min_glyph_bp`, `pdf_glyphs_ge_5pt` | 最小字形不低于 5 TeX pt（4.98 bp）/ smallest glyph at least 5 TeX pt (4.98 bp) | glyph floor |
| `pdf_images`, `svg_images`, `raster_layers_match` | 两种矢量格式的嵌入位图数相同；有位图时在 QA 登记来源与有效分辨率 / same number of embedded bitmaps in both vector formats; any bitmap is recorded in QA with source and effective resolution | vector integrity |
| `png_px`, `png_dpi_effective`, `png_size_ok` (TIFF same) | 有效分辨率不低于 600 dpi，宽高比与 PDF 一致 / effective resolution at least 600 dpi, aspect ratio equal to the PDF | 600 dpi |
| `png_mode`, `tiff_mode`, `tiff_compression` | RGB；TIFF 为 LZW 或 Deflate / RGB; TIFF in LZW or Deflate | lossless TIFF |
| `png_tiff_identical_pixels` | 像素完全一致 / pixel-identical | one raster |
| `svg_text_elements`, `svg_embedded_fonts`, `svg_external_refs` | 有 `<text>`；字体内嵌；无外部引用 / has `<text>`; fonts embedded; no external references | editable, self-contained SVG |
| `svg_text_odd_codepoints` | 0，SVG 文字中没有私用区或未编码字形 / 0: no private-use or unencoded glyphs in SVG text | readable SVG text |
| `svg_vs_pdf_frac_px_gt64` | 小于 0.01（容许 1 px 位移的差异像素比例）/ below 0.01 (share of differing pixels, 1 px shift tolerated) | format consistency |
| `caption_utf8`, `caption_chars` | UTF-8，内容非空 / UTF-8, not empty | §5 |
| `machine_status` | `pass`；`pass_without_svg_render` 须补做 SVG 比对；`fail` 须修 / `pass`; `pass_without_svg_render` still owes the SVG comparison; `fail` must be fixed | |

## 导出时记录 | Recorded at export (`_build/<id>/<id>_export_meta.json`)

- `tools`：xelatex、xdvipdfmx、dvisvgm、matplotlib、PyMuPDF、Python 版本与平台。/ Versions of xelatex, xdvipdfmx, dvisvgm, matplotlib, PyMuPDF, Python and the platform.
- `fonts`、`font_probes`、`preamble`：实际字体、探测过程与导言区，是 LaTeX 渲染证据的一部分；同目录的 `.pgf`、`_pdf.tex`、`_svg.tex`、`.log` 是调用记录。/ Fonts used, how they were found, and the preamble, as part of the LaTeX evidence; the `.pgf`, `_pdf.tex`, `_svg.tex` and `.log` files beside them are the call records.
- `text_objects`：绘制完成后全部图内字符串（含自动刻度、offset、色条、图例）及字号，即 LaTeX 源串登记。/ Every string in the figure after drawing (automatic ticks, offsets, colour bars, legends included) with its size: the register of LaTeX sources.
- `text_audit`：`unicode_glyph`（Unicode 数学字符，改为 LaTeX）、`statistic_like`、`long_text`（多半应移入 caption）、`below_min_pt`（低于 6 pt，登记并目视）、`below_glyph_floor`（低于 5 pt，必须修）。/ `unicode_glyph` (a Unicode maths character, rewrite in LaTeX), `statistic_like` and `long_text` (usually belong in the caption), `below_min_pt` (under 6 pt, record and check by eye), `below_glyph_floor` (under 5 pt, must be fixed).
- `layout_check`：`overlaps`（文字框相交，旋转文字按旋转后的矩形判断）、`outside_canvas`（越出画布会被裁掉）。两者都应为空。TikZ 场景不做此项，靠目视。/ `overlaps` (text boxes that intersect, rotated text judged by its rotated rectangle) and `outside_canvas` (text that would be cut off). Both should be empty. TikZ scenes skip this check and rely on the visual review.
- `files`、`caption_sha256`、`commands`：可追溯哈希与执行命令。/ Traceable hashes and the commands run.

## 目视复核 | Visual review (every figure)

在 `qa_figure.py --review-dir` 生成的图片上逐项看：

Check each item on the images written by `qa_figure.py --review-dir`:

- [ ] 最终尺寸渲染图：所有文字在印刷尺寸下可读，层次清楚，面板字母位置一致。/ Final-size render: all text legible at print size, clear hierarchy, panel letters in one position.
- [ ] 600 dpi 放大切片：无文字或标记遮挡、截断、溢出、错位；细线与小符号清晰；低对比文字已处理。/ 600 dpi zoom tiles: no overlapping, clipped, overflowing or misplaced text or marks; thin lines and small symbols crisp; low-contrast text fixed.
- [ ] 图例、色条不遮数据，映射明确；颜色在色觉差异与灰度下仍可区分（二元对比另有形状或填充差异）。/ Legends and colour bars leave the data clear and map unambiguously; colours stay distinguishable in greyscale and with colour-vision differences (binary contrasts also differ in shape or fill).
- [ ] PNG 对 SVG 对比图：差异图只有抗锯齿边缘，无缺字、缺线或位移。/ PNG-versus-SVG sheet: differences only at anti-aliased edges, no missing text or lines, no shifts.
- [ ] 地图：空间比例、经纬度、底图与数据位置正确；度数符号放大后清楚。/ Maps: proportions, coordinates, base layers and data positions correct; degree signs clear when zoomed.
- [ ] 图内无标题、注释、统计摘要；图面移出的信息都在 caption。/ No titles, notes or statistical summaries in the figure; everything moved out is in the caption.
- [ ] 数值与图源一致（抽查若干点或格子对照 `_build/` 中的源数据表）。/ Values match the source (spot-check points or cells against the source tables in `_build/`).

## 处置状态 | Status codes (project inventory)

| 状态 Status | 含义 Meaning |
|---|---|
| `pass` | 机检与目视均通过 / machine and visual checks both passed |
| `blocked_latex_dependency` | LaTeX 链缺依赖且无法修复；记录缺项，继续其他图 / LaTeX chain lacks a dependency that cannot be fixed; record it and continue with other figures |
| `blocked_missing_source` | 缺代码、图源或可信矢量母版，无法可靠重绘；记录具体缺口 / code, source data or a trusted vector master is missing; record the specific gap |
| `excluded_reference` | 文献原图、第三方示例 / figures from the literature, third-party examples |
| `excluded_input_asset` | 照片、截图、扫描件、底图等输入素材，或整份报告/论文 PDF / photographs, screenshots, scans, base maps and other inputs, or whole report or paper PDFs |
| `protected_template` | 只读样板，不处理 / read-only template, left alone |
| `duplicate_of:<figure_id>` | 同图的其他格式或完全相同的备份 / another format or an identical backup of the same figure |
| `legacy` / `superseded` | 已有规范图包取代的旧图，原件保留 / old figure replaced by a standard package, original kept |

清单每行至少包含：图 ID、原路径与版本、源代码、图源数据、新图包路径、四格式检查、LaTeX 渲染证据与可编辑性例外、caption 检查、目视复核、科学一致性、状态与未解决原因。

Each inventory row holds at least: figure ID, original path and version, source code, source data, new package path, four-format check, LaTeX evidence and editability exceptions, caption check, visual review, scientific consistency, status and open issues.

## 保护目录核对 | Protected-folder check

```python
import pubfig as pf
before = pf.snapshot_tree("Paper/Introduction/figure")
# ... 全部工作 / all work ...
after = pf.snapshot_tree("Paper/Introduction/figure")
print(pf.compare_snapshots(before, after))   # unchanged 须为 True / unchanged must be True
```
