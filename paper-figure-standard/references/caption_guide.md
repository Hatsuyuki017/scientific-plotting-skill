# Caption 写法 | Writing captions

caption 承担图面移出的全部说明。读者只看图和 caption，应能知道画了什么、每个记号代表什么、数从哪里来、有多少、怎样算、能说明什么、不能说明什么。

The caption carries everything removed from the figure. With only the figure and its caption, a reader should know what is shown, what each mark means, where the numbers come from, how many there are, how they were computed, and what they can and cannot support.

## 结构 | Structure

`caption.txt` 为 UTF-8 纯文本，默认英文投稿体，按段落组织：

1. 首行 `FIGURE`（图号未定时；已定则写 `Figure 3` 等，不编造序号）。
2. 第一段：一句图题，说明对象、范围与总体 n；随后逐个 panel 映射，`(a) ...; (b) ...`，并解释颜色、符号、线型、色标、轴变换。
3. 第二段：统计定义。点或线代表什么统计量，误差条或区间如何定义，统计单位是什么，每组 n 是多少；聚合、加权、分箱、筛选、缺失与零值如何处理。
4. 第三段：实际执行过的检验与数值（统计量、自由度、p 值、多重比较处理），没有做的检验不写；随后写限制与结论边界（描述性、相关不等于因果、历史版本、样本小等）。
5. 末段：数据来源与引用、空间或时间范围、地图底图来源。

需要双语时，英文全文在前，空一行后写 `中文` 一行，再接与英文逐段对应的中文全文；两种语言给出同样的数字与限定，不各自增减内容。

`caption.txt` is UTF-8 plain text in English submission style by default, organised in paragraphs:

1. First line `FIGURE` while the number is open (otherwise `Figure 3` and so on; never invent a number).
2. First paragraph: a one-sentence title naming the subject, scope and overall n; then each panel, `(a) ...; (b) ...`, with colours, symbols, line styles, colour scales and axis transforms explained.
3. Second paragraph: statistical definitions. What statistic each point or line is, how error bars or intervals are defined, the unit of observation, n per group; how aggregation, weighting, binning, filtering, missing values and zeros were handled.
4. Third paragraph: the tests actually run with their values (statistic, degrees of freedom, p, multiplicity handling), and nothing about tests not run; then the limits of interpretation (descriptive, correlation not causation, historical version, small samples).
5. Last paragraph: data sources and citations, spatial or temporal coverage, sources of base maps.

For a bilingual caption, the full English text comes first, then a blank line, a line reading `中文`, and the full Chinese text paragraph by paragraph; both languages give the same numbers and qualifications, neither adds nor drops content.

图内需要的短类别名（月份、季节）可以留在 legend，具体时段与 n 放 caption。

Short category names needed in the figure (months, seasons) may stay in the legend; exact periods and n go to the caption.

## 规则 | Rules

- 只写证据支持的内容。图源里没有的 n、区间、检验或方法，不补造；不知道的写成缺口，登记到 QA。
- 每个数字由代码从同一份图源计算后拼接，不手抄；改数据或定义后 caption 随之重建。
- 数学表达保留 LaTeX 源码，便于论文排版：`$\chi^{2} = 102.9$`、`$p < 0.001$`、`$\mathrm{m^{2}\,nmi^{-2}}$`、`5$'$ latitude`。
- n 写明统计单位与层级，例如 valid NASC records、tows、cruises、passengers；重复记录不当独立重复，若是记录数要直说。
- 说明零值与缺失：真零值是否参与平均，缺失是否排除，空白格是否代表无观测。
- 对数、平方根、symlog 等变换写清楚范围和原因；共享色标写明范围与是否跨图共用。
- 结论措辞与证据匹配：描述性图写 descriptive，不写 effect；多因素相关时说明面板不能分离各自作用。
- 运行命令、环境、哈希放 `_build/` 元数据或 QA 记录，不进 caption。

- Write only what the evidence supports. Do not supply n, intervals, tests or methods missing from the source; record unknowns as gaps in QA.
- Every number is computed by code from the same source and inserted, never typed; when data or definitions change, the caption is rebuilt.
- Keep maths as LaTeX source for typesetting: `$\chi^{2} = 102.9$`, `$p < 0.001$`, `$\mathrm{m^{2}\,nmi^{-2}}$`, `5$'$ latitude`.
- State the unit and level of every n, such as valid NASC records, tows, cruises or passengers; repeated records are not independent replicates, and record counts are named as such.
- Explain zeros and missing values: whether true zeros enter means, whether missing values are excluded, whether blank cells mean no observation.
- Give the range and reason of log, square-root, symlog and other transforms; for a shared colour scale, give its range and whether it spans several figures.
- Match wording to evidence: a descriptive figure is called descriptive, not an effect; where several factors are correlated, say that the panels cannot separate them.
- Commands, environments and hashes belong in `_build/` metadata or QA records, not in the caption.

## 范例一：Krill 样板（地图格网图，节选结构）| Example 1: Krill template (gridded map, excerpt)

```text
FIGURE
Monthly observed NASC and vessel acoustic sampling tracks during the 2020/21 fishing season: (a) January 2021, South Orkney Islands (n = 389); (b) February 2021, ... March is shown in two regional panels because both regions were visited.
Each coloured cell represents the unweighted arithmetic mean of finite nonnegative NASC observations in a 5′ latitude × 10′ longitude grid ... True zeros are included; missing NASC is excluded. Both seasonal figures share a square-root colour normalization spanning 0–30,000 m² nmi⁻² ...
Blank ocean cells contain no valid observations and do not indicate zero abundance. ... n denotes valid NASC records in each map extent, not independent samples ...
These are descriptive observed means rather than area-wide abundance estimates. Map extents differ between regions.
```

要点：panel 映射带 n；格网大小、均值类型、零值与缺失处理、共享色标与变换；空白格的含义；n 的统计单位；结论边界。

Points to note: each panel with its n; grid size, type of mean, handling of zeros and missing values, shared colour scale and transform; the meaning of blank cells; the unit of n; the limits of interpretation.

## 范例二：Titanic 演示（统计图，双语）| Example 2: Titanic demo (statistical figure, bilingual)

```text
FIGURE
Survival of passengers in the Kaggle Titanic training set by class, sex, age and fare (n = 891 passengers, 342 survived). (a) Proportion of passengers who survived in each passenger class, separately for females (vermillion circles) and males (blue squares). ...
In (a) and (b), points are observed proportions and error bars are Wilson score 95% confidence intervals for a binomial proportion; ...
Pearson chi-squared tests of independence without continuity correction, all 891 passengers: survival and passenger class, $\chi^{2} = 102.9$, df $= 2$, $p < 0.001$; ... The figure is descriptive: class, sex, age and fare are correlated, and the panels do not separate their effects.
Data: Kaggle competition "Titanic - Machine Learning from Disaster", file train.csv ...

中文
Kaggle Titanic 训练集中乘客按舱位、性别、年龄与票价的生还情况（共 891 名乘客，342 人生还）。(a) 各舱位中女性（朱红圆点）与男性（蓝色方块）的生还比例。……
(a) 与 (b) 中的点为观测比例，误差线为二项比例的 Wilson 得分 95% 置信区间；……
对全部 891 名乘客做不加连续性校正的 Pearson 卡方独立性检验：生还与舱位，$\chi^{2} = 102.9$，df $= 2$，$p < 0.001$；…… 本图为描述性结果：舱位、性别、年龄与票价彼此相关，各面板不能分离它们各自的作用。
数据：Kaggle 竞赛 "Titanic - Machine Learning from Disaster" 的 train.csv ……
```

要点：图内没有任何 n、p 或标题，全部在这里；被某一 panel 排除的样本写明数量与范围；区间方法、检验方法和未做校正的事实都写出；中英文给出相同的数字与限定。

Points to note: no n, p or title inside the figure, all of it is here; samples excluded from one panel are counted and their scope stated; interval method, test method and the absence of adjustment are all written out; English and Chinese give the same numbers and qualifications.

## 自查问题 | Questions before delivery

- 图内每个颜色、符号、线型、色标、缩写，caption 是否都解释了？
- 从图面移走的每条文字，caption 里是否都有对应？
- 每个 n 是否写了统计单位？每个区间是否写了定义？
- 是否有图源不支持的方法、数值或结论？
- 读者能否只凭 caption 判断图的适用边界？
- 双语 caption 的两种语言是否数字一致、内容对应？

- Does the caption explain every colour, symbol, line style, colour scale and abbreviation in the figure?
- Does every piece of text removed from the figure have a counterpart in the caption?
- Does every n have its unit, and every interval its definition?
- Is there any method, value or conclusion the source does not support?
- Can a reader judge the limits of the figure from the caption alone?
- In a bilingual caption, do both languages give the same numbers and matching content?
