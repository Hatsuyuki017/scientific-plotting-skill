# scientific-plotting-skill

期刊级科研图件的 agent skill 与 Python 工具包。技能名为 `paper-figure-standard`，整理自 Krill 工作区的图件标准和 ICES JMS 初投稿的图件代码。图内文字、数字和符号全部由 XeLaTeX 排版；每张图导出为一个图包，包含同名 PDF、SVG、PNG、TIFF 和 `caption.txt`，并附机检记录与目视复核材料。仓库另收录六个用 Kaggle Titanic 训练集生成的演示图包。

An agent skill and Python toolkit for journal-grade scientific figures. The skill, `paper-figure-standard`, is assembled from the Krill workspace figure standard and the figure code of the ICES JMS initial submission. All text, numbers and symbols in a figure are typeset by XeLaTeX; each figure is exported as one package holding a PDF, SVG, PNG and TIFF of the same name plus `caption.txt`, with machine-check records and material for the visual review. The repository also holds six demo packages made from the Kaggle Titanic training set.

## 目录 | Layout

```text
scientific-plotting-skill/
├── paper-figure-standard/          技能本体 / the skill
│   ├── SKILL.md                    agent 入口 / agent entry point
│   ├── README.md                   工具包说明 / toolkit guide
│   ├── references/                 标准、caption、验收、模版 / standard, captions, QA, templates
│   ├── scripts/                    pubfig.py、tikzscene.py、tpl_*.py、check_env.py、qa_figure.py
│   └── examples/                   Titanic 示例脚本 / Titanic example scripts
├── paper-figure-standard.skill     技能打包文件 / packaged skill
├── titanic_demo/                   基础示例图包 2 个 / 2 basic demo packages
└── titanic_templates/              模版示例图包 4 个 / 4 template demo packages
```

每个图包文件夹含 `<id>.pdf`、`<id>.svg`、`<id>.png`、`<id>.tiff` 和 `caption.txt`；同级 `_build/` 存放导出元数据、源数据表和 QA 记录。

Each package folder holds `<id>.pdf`, `<id>.svg`, `<id>.png`, `<id>.tiff` and `caption.txt`; the sibling `_build/` holds export metadata, source tables and QA records.

## 安装 | Installation

作为 Claude Code 技能：把 `paper-figure-standard/` 复制到 `~/.claude/skills/`（个人）或项目的 `.claude/skills/`。在 Claude 应用中添加技能时，可直接上传 `paper-figure-standard.skill`。

As a Claude Code skill: copy `paper-figure-standard/` into `~/.claude/skills/` (personal) or a project's `.claude/skills/`. Where the Claude app lets you add a skill, upload `paper-figure-standard.skill`.

```bash
git clone https://github.com/Hatsuyuki017/scientific-plotting-skill.git
cp -R scientific-plotting-skill/paper-figure-standard ~/.claude/skills/
python ~/.claude/skills/paper-figure-standard/scripts/check_env.py --out /tmp/pubfig_envcheck
```

环境检查退出码 0 表示可用，2 表示缺依赖并列出缺项。依赖清单（TeX Live、dvisvgm、matplotlib、PyMuPDF 等）、快速开始代码和已知限制见 [`paper-figure-standard/README.md`](paper-figure-standard/README.md)。

The environment check exits with 0 when ready and with 2, listing what is missing, otherwise. Dependencies (TeX Live, dvisvgm, matplotlib, PyMuPDF and others), quick-start code and known limits are in [`paper-figure-standard/README.md`](paper-figure-standard/README.md).

## 示例图 | Gallery

完整图注（英文在前，中文在后）见各图包的 `caption.txt`。

Full captions (English first, then Chinese) are in each package's `caption.txt`.

### 基础示例 | Basic examples

**titanic_survival_by_group**：按舱位、性别、年龄和票价分组的生还情况。Survival by class, sex, age and fare.

<img src="titanic_demo/titanic_survival_by_group/titanic_survival_by_group.png" width="720" alt="titanic_survival_by_group">

**titanic_survival_heatmap**：各舱位按同行家庭人数分组的生还比例。Proportion surviving by class and number of family members aboard.

<img src="titanic_demo/titanic_survival_heatmap/titanic_survival_heatmap.png" width="480" alt="titanic_survival_heatmap">

### 模版示例 | Template examples

**titanic_violin_bootstrap**：小提琴图模版（Krill 稿件图 4、5），展示生还比例差与年龄差的 bootstrap 分布。Violin template (Krill manuscript Figs 4 and 5): bootstrap distributions of survival and age differences.

<img src="titanic_templates/titanic_violin_bootstrap/titanic_violin_bootstrap.png" width="720" alt="titanic_violin_bootstrap">

**titanic_ring_contrasts**：环状分位带条形图模版（稿件图 6），展示同一舱位内两组乘客生还比例之差的 2,000 次 bootstrap 分位带。Ring template (manuscript Fig. 6): quantile bands of 2,000 bootstrap replicates of within-class differences in the proportion surviving.

<img src="titanic_templates/titanic_ring_contrasts/titanic_ring_contrasts.png" width="560" alt="titanic_ring_contrasts">

**titanic_partial_effects**：曲线加边缘密度模版（稿件图 3），展示按舱位拟合的 logistic 回归中年龄、票价和家庭人数的偏效应。Curve-and-margin template (manuscript Fig. 3): partial effects of age, fare and family size from logistic regressions fitted by class.

<img src="titanic_templates/titanic_partial_effects/titanic_partial_effects.png" width="720" alt="titanic_partial_effects">

**titanic_corr_matrix**：聚类相关矩阵模版（Cor-Mat-Clus），展示乘客特征之间及其与生还的 Spearman 秩相关。Clustered correlation-matrix template (Cor-Mat-Clus): Spearman rank correlations among passenger characteristics and with survival.

<img src="titanic_templates/titanic_corr_matrix/titanic_corr_matrix.png" width="720" alt="titanic_corr_matrix">

## 数据与重现 | Data and reproduction

演示数据为 Kaggle Titanic 竞赛的训练集 `train.csv`（891 行，12 列），仓库中不含原始数据。下载该文件后运行：

The demo data are the training file `train.csv` of the Kaggle Titanic competition (891 rows, 12 columns), which this repository does not include. After downloading it, run:

```bash
python paper-figure-standard/examples/titanic_demo.py --csv train.csv --out OUT
python paper-figure-standard/examples/titanic_templates.py --csv train.csv --out OUT
python paper-figure-standard/scripts/qa_figure.py OUT/titanic_* --review-dir OUT/_qa --json OUT/_qa/qa.json
```

caption 中的数字全部由脚本计算。QA 记录中 `review_images` 指向的复核图由 `qa_figure.py --review-dir` 重新生成，未纳入仓库。

Every number in the captions is computed by the scripts. The review images named in the QA records' `review_images` are regenerated by `qa_figure.py --review-dir` and are not part of the repository.

## 与 Krill 工作区的关系 | Relation to the Krill workspace

本仓库根目录对应 Krill 工作区的 `Code/figure_standard/skill/`，两处内容一致。各脚本与参考文档的出处见 `paper-figure-standard/README.md` 的出处表。

The repository root corresponds to `Code/figure_standard/skill/` in the Krill workspace, and the two hold the same content. The origin of each script and reference is listed in the provenance table of `paper-figure-standard/README.md`.
