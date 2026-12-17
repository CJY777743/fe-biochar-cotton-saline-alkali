# SKILL 与项目说明

## 一、SKILL 说明

- **名称**：`fe-biochar-cotton-saline-alkali`
- **用途**：对"铁改性生物炭（BC@Fe）缓解棉花盐碱胁迫"类的盆栽/田间数据做标准化分析与可视化。适用于含 CK、普通生物炭（BC）、铁改性生物炭（BC@Fe）及不同施用量的对照实验；不适用于无关的棉花或生物炭数据集。
- **分析逻辑**：按"土壤化学 → 铁与离子稳态 → 生理指标 → 生物量/产量"的证据链组织结果。

**工作流**：校验处理编码、单位、重复数与缺失值 → 按处理汇总（均值/SD/n）→ 计算相对 CK 的绝对变化、百分比变化与 Hedges' g → 有重复时用单因素模型与 Dunnett/Tukey 多重比较，无重复时只做描述性与效应量可视化 → 区分"2% BC vs 2% BC@Fe"（改性效应）、"CK vs 各处理"（总体效果）、"1% vs 2%"（剂量效应）→ 多指标时用 PCA 与 Spearman 相关做探索性整合。

**数据溯源**：每个数值必须带来源与单位，并区分 `raw`（原始重复）、`author_summary`（原文汇总）、`digitized`（图谱读取）、`simulated`（模拟）四类；数字化或模拟数据不得冒充原始观测，不凭误差棒编造 p 值。

**质量闸门**：CK 明确且有效；1% 与 2% 不混、BC 与 BC@Fe 不并；不同来源分列存放；CK 均值接近零时不报百分比；显著性字母/检验方法与实际操作一致；鲜重称为 biomass 而非 yield；相关性不解释为因果；微生物组/代谢组结论限于实际分析的数据。

**规定产出**：分析用表、`summary` / `effect_sizes` / `statistical_tests` 三张结果表、fig01–fig06 六张图（可编辑 SVG + 300 dpi PNG）、`report.md`；若要求网页，则改编为含交互筛选器的自包含页面且不改动数值。

## 二、项目说明

- **作业目标**：建立一个可复用 SKILL → 部署到仓库 → 调用它完成一次真实数据分析与可视化 → 发布到 GitHub Pages。
- **科学问题**：铁改性生物炭是否比普通生物炭更有效地缓解棉花盐碱胁迫？
- **数据来源**：Wang 等（2025）*Plant and Soil* 论文（doi:10.1007/s11104-025-07854-0）。原文说明原始数据"需申请"，故分析采用带明确溯源标记的汇总数据：Table 1/2 的均值±SD（`author_summary`）、正文与补充表给出的百分比效应（`author_report`）、Figure 3/4 读取的柱高（`digitized`，仅用于描述）。
- **核心结果**：2% BC@Fe 相较 CK 使鲜重 +288.8%、净光合速率 +130.3%（Hedges' g = 3.35）、叶片 Na⁺ −36.8%、土壤总盐 −36.6%、土壤 EC −39.0%。局限：无 Fe-only 对照，铁改性的贡献只能作关联性描述；盆栽鲜重不等于产量。
- **仓库结构**：`skills/` 为 SKILL 定义与数据规范；`scripts/` 为分析与建站脚本；`data/raw/` 为落盘的示例输入数据（脚本从此处读取，数值不硬编码）；`data/processed/` 为分析数据字典；`outputs/` 为结果表、图与报告；根目录 `index.html` 与 `assets/` 为 GitHub Pages 网页。
- **调用记录**：本次"调用 SKILL 完成分析"的输入、步骤、关键判断与产出逐步记于 `WORKFLOW_LOG.md`，对应作业第 3 条要求。
- **复现**：`pip install numpy pandas matplotlib scipy` → `python scripts/analyze.py` → `python scripts/build_site.py`。
- **在线结果**：https://cjy777743.github.io/fe-biochar-cotton-saline-alkali/
