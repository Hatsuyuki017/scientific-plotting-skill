# 工作区图形模版参数 | Parameters of the workspace templates

四套模版的原型都在 Krill 工作区，均已用于 ICES JMS 初投稿或标准化图件。下表的数值直接取自原脚本；泛化后的函数默认值与之相同。原型脚本含大量与具体数据绑定的断言（输入哈希、区间重现、保护目录核对），模版只保留绘图部分；使用模版时仍须按规范自行核对数据与区间。

The four templates originate in the Krill workspace and were used in the ICES JMS initial submission or in standardised figures. The numbers below are taken from the original scripts, and the generalised functions use them as defaults. The original scripts carry many data-bound assertions (input hashes, interval reproduction, protected-folder checks); the templates keep only the drawing, so data and intervals still have to be checked under the standard when a template is used.

原始模版文件夹 `~/Archive/Academia/Plotting Templates`（`Correlation/Dual_Cor`、`Correlation/Cor-Mat-Clus` 等）在整理本 skill 时未能读取，以下内容来自工作区中按这些模版落地的代码。

The original template folder `~/Archive/Academia/Plotting Templates` (`Correlation/Dual_Cor`, `Correlation/Cor-Mat-Clus` and others) could not be read when this skill was assembled; what follows comes from the workspace code that implements those templates.

## 1. 小提琴图 | Violin (`tpl_violin.py`; origin `Code/S16/S16_E19/figure45_violin.py`, Figs 4–5)

| 要素 Element | 设定 Setting |
|---|---|
| 画布 Canvas | Fig 4：183 × 71 mm，三个面板，各宽 39.5 mm、高 44.5 mm，左缘 17.5/79.5/141.5 mm，底 12.5 mm；Fig 5：183 × 127 mm，两行，面板宽 70 mm / Fig 4: 183 × 71 mm, three panels 39.5 mm wide and 44.5 mm high, left edges 17.5/79.5/141.5 mm, bottom 12.5 mm; Fig 5: 183 × 127 mm, two rows, panels 70 mm wide |
| 密度 Density | 高斯核，Scott 带宽 SD × n^(−1/5)，在最小到最大值之间取 240 点，按自身最大宽度缩放，不外延 / Gaussian kernel, Scott bandwidth SD × n^(−1/5), 240 points from minimum to maximum, scaled to its own maximum width, not extended beyond the data |
| 宽度 Width | 半宽 2.6 mm（每类两把并列，间距 ±3.1 mm）；单把 3.6 mm；Fig 5 为 4.0 mm、±5.0 mm / half-width 2.6 mm (two per category at ±3.1 mm); 3.6 mm for a single violin; Fig 5 uses 4.0 mm at ±5.0 mm |
| 填充 Fill | 实心为主条件，空心为次条件；填充透明度蓝 0.32、紫 0.42、琥珀 0.45；轮廓 0.6 pt 同色 / filled for the main condition, open for the second; fill opacity blue 0.32, purple 0.42, amber 0.45; 0.6 pt outline in the same colour |
| 重抽样点 Replicate points | 灰 `#8C8C8C`、不透明度 0.6、半径 0.08 mm，横向均匀铺满最宽处的 96%，固定种子；点用零长度圆头线段绘制 / grey `#8C8C8C`, opacity 0.6, radius 0.08 mm, spread uniformly across 96% of the widest point, fixed seeds; drawn as zero-length round-capped strokes |
| 估计值 Estimate | 圆、三角、菱形（按类别），半径 1.0 mm；小提琴高度不足 5 mm 时缩为 0.6 mm；实心条件着色，空心条件白色 / circle, triangle, diamond by category, radius 1.0 mm, 0.6 mm on violins shorter than 5 mm; coloured for the filled condition, white for the open one |
| 区间 Interval | 黑色 0.65 pt 竖线加 0.55 pt 端帽（±0.75 mm），次条件用虚线 1.5 pt/1.0 pt；或 2.4 pt 同色粗条表示校正区间，内嵌 0.7 pt 白线表示逐点 95% 区间 / black 0.65 pt line with 0.55 pt caps (±0.75 mm), dashed 1.5 pt/1.0 pt for the second condition; or a 2.4 pt bar in the group colour for an adjusted interval with a 0.7 pt white line for the pointwise 95% interval |
| 附加点 Extra points | 区块均值等少量取值画成 0.36 mm 白色小圆；各折的值画成 0.5 mm 小符号列在小提琴旁 / a few values such as block means as 0.36 mm white circles; per-fold values as 0.5 mm symbols beside the violin |
| 轴 Axes | L 形开放坐标轴 0.6 pt，刻度 0.55 pt 长 1 mm；零线 `#9A9A9A` 0.5 pt；y 轴名 7.5 pt，可两行；刻度与类别名 7 pt / open L-shaped axes 0.6 pt, ticks 0.55 pt and 1 mm long; zero line `#9A9A9A` 0.5 pt; y title 7.5 pt, two lines allowed; ticks and category names 7 pt |
| 图例 Legend | 面板上方 4.6 mm 一行，小提琴图标（可带点），面板字母 9.5 pt 粗体在左上 / one row 4.6 mm above the panel with violin glyphs (stippled or not); panel letter 9.5 pt bold top left |

## 2. 环状分位带条形图 | Ring (`tpl_ring.py`; origin `Code/S16/S16_E19/figure6_ring.py`, Fig 6)

| 要素 Element | 设定 Setting |
|---|---|
| 画布 Canvas | 183 × 169 mm，圆心 (91.5, 90) mm / 183 × 169 mm, centre (91.5, 90) mm |
| 半径 Radius | 零圆 R0 = 52 mm；r = R0 + 10 mm × sign(x) log10(1 + \|x\|/0.1)，x 为百分点；参考圆 −50、−10、−1、+1、+10。模版另有线性半径 r = R0 + k·x（`log_c=None`, `mm_per_unit=k`），用于跨数十个单位的效应 / zero circle R0 = 52 mm; r = R0 + 10 mm × sign(x) log10(1 + \|x\|/0.1) with x in percentage points; reference circles −50, −10, −1, +1, +10. The template also offers a linear radius r = R0 + k·x (`log_c=None`, `mm_per_unit=k`) for effects spanning tens of units |
| 角度 Angles | 顶部留 16°，组间 4°，条宽占槽宽 80% / 16° gap at the top, 4° between groups, bars fill 80% of a slot |
| 分段 Bands | 2.5–25%、25–50%、50–75%、75–97.5% 四段，蓝、紫、琥珀、浅粉，透明度 0.32/0.42/0.45/0.50，同色 0.45 pt 轮廓 / four bands 2.5–25%, 25–50%, 50–75%, 75–97.5% in blue, purple, amber and light pink, opacity 0.32/0.42/0.45/0.50, 0.45 pt outline in the same colour |
| 段宽数字 Band numbers | 5 pt（登记为规范允许的例外），能放下才标，同一条统一横排或竖排，底色为该段混合到白底后的不透明色 / 5 pt (a recorded exception under the standard), written only where they fit, one orientation per bar, on an opaque tint equal to the band over white |
| 条标签 Bar labels | 6.5 pt，径向放在条外 1.6 mm，左半圈翻转保持正读；匕首号标记弱可识别等标志 / 6.5 pt, radial, 1.6 mm beyond the bar, flipped on the left half to stay upright; a dagger marks flags such as weak identifiability |
| 组 Groups | 内圈弧线 0.5 pt，组名 6.5 pt 向内放置，画在零圆之上 / inner arc 0.5 pt, group name 6.5 pt placed inward and drawn above the zero circle |
| 中心 Centre | 分位图例（标题 6.5 pt）与刻度名称（7 pt）/ quantile key (title 6.5 pt) and scale title (7 pt) |
| 后续版本 Later version | S17 的 `figure6_ring_e19r1.py` 增加了超出范围的截断箭头、无估计槽位（空心圆）和文字框重叠检查；需要时按该脚本补充 / S17's `figure6_ring_e19r1.py` adds clipping arrows for out-of-range bars, empty slots (open circles) and a text-box overlap check; add these from that script when needed |

## 3. 曲线加边缘密度 | Curves with marginal densities (`tpl_curves.py`; origin `a_formal.py`, Fig 3)

| 要素 Element | 设定 Setting |
|---|---|
| 画布 Canvas | 183 mm 宽；主轴 40 × 40 mm，上方边缘 8 mm（间隔 1.2 mm），右侧边缘 8 mm（间隔 1.2 mm），面板间 10.5 mm，左缘 14 mm / 183 mm wide; main axes 40 × 40 mm, top strip 8 mm (1.2 mm gap), right strip 8 mm (1.2 mm gap), 10.5 mm between panels, 14 mm left margin |
| 曲线 Curves | 1.1 pt；蓝实线、紫虚线 (4.0, 1.6)、琥珀点线 (1.0, 1.3)；置信带透明度 0.20 / 1.1 pt; blue solid, purple dashed (4.0, 1.6), amber dotted (1.0, 1.3); band opacity 0.20 |
| 边缘密度 Margins | 上：各组记录的自变量；右：曲线定义域内记录处的拟合值；高斯核，Scott × 0.4，带宽下限为轴跨度的 1%；各自按最大值缩放；填充 0.25 加 0.8 pt 轮廓 / top: the predictor over each group's records; right: fitted values at the records inside the curve domain; Gaussian kernel, Scott × 0.4, bandwidth floor 1% of the axis span; each scaled to its own maximum; fill 0.25 with a 0.8 pt outline |
| 轴 Axes | 零线 `#9A9A9A` 0.5 pt；每个面板单独设定范围与刻度；只有第一个面板写 y 轴名 / zero line `#9A9A9A` 0.5 pt; limits and ticks set per panel; y title on the first panel only |
| 图例 Legend | 底部一行，条目为置信带色块叠加线型 / one row at the bottom, each entry a band patch overlaid by the line |
| 配色来源 Colour origin | 原 Dual_Cor 模版的 Group_A/B/C；第三组的灰色在投稿时按作者要求改为琥珀 `#E08E2B`（`package_p03_amber.py`）/ Group_A/B/C of the Dual_Cor template; the third group's grey became amber `#E08E2B` at the authors' request for submission (`package_p03_amber.py`) |

## 4. 聚类相关矩阵 | Clustered correlation matrix (`tpl_corrmatrix.py`; origin `catch_cor_mat_clus.py`, Cor-Mat-Clus)

| 要素 Element | 设定 Setting |
|---|---|
| 统计 Statistics | 成对完整样本的 Spearman ρ，样本少于 30 对或某一变量为常数时不给系数；对目标变量的相关做 BH 校正；用 1 − ρ 平均连接聚类排序，缺失系数在聚类中按 0 处理；组间均值取不同变量的全部成对系数 / Spearman ρ on pairwise-complete samples, no coefficient below 30 pairs or for a constant variable; BH adjustment of the correlations with the target; order by average-linkage clustering of 1 − ρ, missing coefficients counted as 0 for clustering only; group means over all pairs of distinct variables |
| a 气泡矩阵 Bubble matrix | 单元 2.6 mm（变量少时最多 5 mm）；颜色 `#2166ac`–`#f7f7f7`–`#b2182b`，−1 到 1；面积 s = (200\|ρ\| + 20) × (单元/17.008 pt)²；白色 0.15 pt 描边；灰色网格 0.25 pt；缺失画灰色叉；目标变量的行与列加 0.8 pt 黑框，标签加粗 / cell 2.6 mm (up to 5 mm with few variables); colours `#2166ac`–`#f7f7f7`–`#b2182b` from −1 to 1; area s = (200\|ρ\| + 20) × (cell/17.008 pt)²; white 0.15 pt edge; grey 0.25 pt grid; grey cross where there is no coefficient; 0.8 pt black frames around the target's row and column, labels bold |
| b 条形 Bars | 与 a 行对齐；彩色条为与目标的 ρ（下轴 −1 到 1，`#444444` 0.3 pt 边）；细灰条为成对样本量（上轴）/ rows aligned with a; coloured bars give ρ with the target (bottom axis −1 to 1, `#444444` 0.3 pt edge); thin grey bars give the pairwise n (top axis) |
| c 组间均值 Group means | 单元 7.4 × 3.8 mm，数值两位小数，\|均值\| ≥ 0.3 着色，单变量组的对角写短横 / cells 7.4 × 3.8 mm, two decimals, tinted where \|mean\| ≥ 0.3, a dash on the diagonal of single-variable groups |
| 图例 Legend | 水平色标放在 b 下方，配叉号与着色说明；星号不画进图内，q 值写入 caption / horizontal colour bar under b with the cross and tint keys; no stars in the figure, q values go to the caption |
