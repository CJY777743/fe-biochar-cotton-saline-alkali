# 工作流调用记录（Workflow invocation log）

本文件记录"调用自建 SKILL 完成数据分析与可视化"这一次实际执行，回应作业第 3 条对"工作流调用记录"的要求。它说明输入、步骤、关键判断与产出，便于复现与核查。

## 1. 调用的 SKILL

- SKILL 名称：`fe-biochar-cotton-saline-alkali`
- 定义文件：`skills/fe-biochar-cotton-saline-alkali/SKILL.md`
- 输入规范：`skills/fe-biochar-cotton-saline-alkali/references/data-schema.md`
- 位置符合作业示例的项目仓库路径 `skills/<skill-name>/SKILL.md`。

## 2. 科研需求与数据来源

- 问题：铁改性生物炭（BC@Fe）是否比普通生物炭（BC）更有效地缓解棉花盐碱胁迫？
- 来源：Wang J 等（2025）*Plant and Soil* 516:2101–2120，doi:10.1007/s11104-025-07854-0（复现已发表论文的核心图表与统计结论）。
- 原文声明 "Data will be made available on request"，无公开原始重复数据。因此按 SKILL 的 summary-only 分支执行，**不使用、也不伪造原始重复数据**。

## 3. 输入数据（落盘为示例数据文件）

| 文件 | 行数 | 内容 | provenance_type |
|---|---|---|---|
| `data/raw/source_data.csv` | 70 | 各处理×指标的均值、SD、n、单位、有益方向、显著性字母、出处 | `author_summary`（Table 1/2）、`digitized`（Fig. 3/4） |
| `data/raw/reported_effects.csv` | 34 | 正文与补充表报告的百分比/倍数效应 | `author_report` |
| `data/raw/material_properties.csv` | 10 | 生物炭材料性质（Table 1） | `author_summary` |

字段设计与 `data-schema.md` 一致：每个数值都带 `unit` 与 `source_locator`，并用 `provenance_type` 明确区分来源；数字化值与作者汇总值分列保存，不与原始观测混用。

## 4. 执行步骤

1. **数据校验**：确认 CK 有效、1% 与 2% 剂量未混、BC 与 BC@Fe 未并；单位可归一；显著性字母与实际检验一致。
2. **描述汇总**：按处理给出均值、SD、n、方向与显著性字母 → `outputs/tables/summary.csv`。
3. **效应量**：以 CK 为中心计算绝对/百分比变化；对有均值±SD、n=3 的 `author_summary` 数据计算 Hedges' g 与 95% CI；对 `digitized` 数据只做描述、不计算推断统计量 → `outputs/tables/effect_sizes.csv`。
4. **统计检验表**：如实记录"已做/未做"的检验；数字化数据不凭误差棒编造 p 值 → `outputs/tables/statistical_tests.csv`。
5. **作者报告效应**：原样转录 → `outputs/tables/reported_effects.csv`。
6. **绘图**：按 SKILL 规定顺序产出 fig01–fig06（可编辑 SVG + 300 dpi PNG），色盲友好配色、统一单位刻度、注明 n 与检验。
7. **报告**：`outputs/report.md` 覆盖研究问题、数据溯源、设计、方法、样本量、核心结果、局限与复现。
8. **网页化**：`scripts/build_site.py` 改编为自包含交互页面 `index.html`，含指标/处理筛选器，数值与结果表完全一致。

## 5. 关键判断（质量闸门）

- 作者汇总数据可算 Hedges' g；数字化图柱高只用于描述，不产出 p 值。
- 鲜重记为 biomass，不改写为 yield（论文为 100 天盆栽，未测产量）。
- 论文无 Fe-only 对照，铁改性贡献按"与 BC@Fe 处理相关"表述，不宣称协同因果。
- PCA 与 Spearman 仅为探索性（n=5 处理均值），轴方向不作机理解释；未用随机森林/SHAP/SEM 作主要证据。
- 微生物组/代谢组结论限于论文已报告内容，未重分析特征表。

## 6. 产出清单

- 分析代码：`scripts/analyze.py`（本次已改为从 `data/raw/` 读入，数据不再硬编码）、`scripts/build_site.py`
- 数据表：`outputs/tables/`（4 张）、`data/processed/analysis_ready.csv`、`data/processed/data_dictionary.csv`
- 图件：`outputs/figures/`（fig01–fig06，SVG + PNG 共 12 个文件）
- 报告与网页：`outputs/report.md`、`index.html`、`assets/`
- 线上地址：https://cjy777743.github.io/fe-biochar-cotton-saline-alkali/

## 7. 复现命令

```bash
pip install numpy pandas matplotlib scipy
python scripts/analyze.py       # 读 data/raw/*.csv → 结果表与图
python scripts/build_site.py    # 生成交互网页
bash scripts/upload.sh          # 同步到 GitHub 仓库
```

注：改版后已重跑，并与改版前的四张结果表逐单元格比对，数值完全一致（差异仅在空值被 pandas 读取时的 NaN 表示，原始字符串逐字节相同）。
