# 医共体横向费用对账引擎

医共体内部各成员（县级医院、乡镇卫生院、社区卫生服务中心）费用明细数据的横向差异台账生成工具。基于可配置的规则库自动计算费用归属，输出可提交医保办/卫健委的申诉材料草稿。

## 核心功能

- **数据加载层**：支持 JSON/YAML 格式的成员数据、费用明细、患者流向、规则配置
- **规则引擎层**：可配置的费用归属规则（按服务类目、首诊归属、转诊归属等）
- **差异计算层**：自动计算各成员应分配金额 vs 实际记账金额，标注争议等级
- **申诉草稿生成**：大差异项（>5%）自动生成申诉说明（可选 LLM 辅助）
- **Rich CLI 展示**：彩色格式化报告，支持表格、趋势图、TOP 列表
- **多格式导出**：支持 CLI/CSV/JSON 输出

## 目录结构

```
medical-consortium-reconciliation/
├── README.md
├── .gitignore
├── buymeacoffee.png
├── requirements.txt
├── data/
│   ├── sample_members.json      # 医共体成员模拟数据
│   ├── sample_expenses.json     # 费用明细模拟数据
│   ├── sample_patient_flow.json # 患者流向模拟数据
│   ├── rules.yaml               # 费用归属规则配置
│   └── config.yaml              # 项目配置文件
├── src/
│   ├── __init__.py
│   ├── data_models.py           # 数据模型
│   ├── data_loader.py           # 数据加载模块
│   ├── rule_engine.py           # 规则引擎
│   ├── reconciliation.py         # 对账核心算法
│   ├── appeal_draft.py          # 申诉草稿生成
│   ├── cli.py                   # CLI 主入口
│   ├── rich_report.py           # Rich 彩色报告生成
│   ├── csv_exporter.py          # CSV 导出
│   └── ascii_art.py             # ASCII 艺术 banner
├── tests/
│   ├── conftest.py
│   ├── test_data_loader.py
│   ├── test_rule_engine.py
│   ├── test_reconciliation.py
│   ├── test_rich_report.py
│   ├── test_csv_exporter.py
│   └── test_integration.py
└── docs/
    └── demo_script.md           # 演示脚本
```

## 安装

需要 Python 3.8+

```bash
pip install -r requirements.txt
```

## 快速开始

### 准备数据文件

项目提供示例数据，位于 `data/` 目录：

- `sample_members.json` - 医共体成员（3-5个）
- `sample_expenses.json` - 费用明细（30-50条）
- `sample_patient_flow.json` - 患者流向
- `rules.yaml` - 费用归属规则

### 运行对账

```bash
# CLI 彩色报告
python -m src.cli --expenses data/sample_expenses.json --rules data/rules.yaml --format cli

# 导出 CSV
python -m src.cli --expenses data/sample_expenses.json --rules data/rules.yaml --output result.csv --format csv

# JSON 格式输出
python -m src.cli --expenses data/sample_expenses.json --rules data/rules.yaml --format json
```

### 过滤和分页

```bash
# 只显示差异 >5% 的项目
python -m src.cli --expenses data/sample_expenses.json --rules data/rules.yaml --min-discrepancy 5

# 只显示特定成员
python -m src.cli --expenses data/sample_expenses.json --rules data/rules.yaml --member county_hospital_001

# 显示 TOP 10 差异
python -m src.cli --expenses data/sample_expenses.json --rules data/rules.yaml --top 10
```

### LLM 申诉草稿（可选）

```bash
# 设置环境变量后，大差异项自动使用 LLM 生成申诉说明
export ANTHROPIC_API_KEY=your_api_key_here
python -m src.cli --expenses data/sample_expenses.json --rules data/rules.yaml --format cli
```

## 环境变量

| 变量 | 说明 | 必需 |
|------|------|------|
| ANTHROPIC_API_KEY | Anthropic API Key，用于 LLM 申诉草稿生成 | 否（可选） |

## 测试

```bash
pytest tests/ -v
```

## 项目背景

医共体（医疗服务共同体）是推进分级诊疗的重要载体，由县级医院牵头，联合乡镇卫生院、社区卫生服务中心组成。在实际运营中，各成员之间的费用结算常出现差异，需要人工核对和申诉。本工具旨在自动化这一过程，减少医保办/信息科的工作负担。

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |