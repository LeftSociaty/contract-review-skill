# 🔍 Contract Review Skill — 合同智能审核技能

一个基于 AI 的企业合同智能审核技能，提供条款提取、风险量化分析、合规性检查和专业审查报告生成的完整工作流。

## ✨ 功能特性

- **文件解析** — 支持 TXT / DOCX / PDF 格式的合同文件
- **条款提取** — 自动识别并提取 9 类关键合同条款，输出结构化 JSON
- **风险量化** — 对各条款进行风险评估，给出 0-100 分的量化得分
- **合规检查** — 基于可自定义的合规规则（含《民法典》法律依据）进行合规性分析
- **报告生成** — 生成包含 6 个章节的专业 Markdown 审查报告
- **准确性检查** — 交叉验证报告与原始合同的一致性
- **多格式导出** — 支持将报告导出为 TXT / MD / Word 格式

## 📋 审核流程

```
文件解析 → 条款提取 → 风险分析 → 合规性分析 → 报告生成 → 准确性检查
```

## 📁 项目结构

```
contract-review-skill/
├── SKILL.md                          # 技能定义与使用说明
├── README.md                         # 项目说明
├── requirements.txt                  # Python 依赖
├── LICENSE                           # MIT 许可证
├── example_report.md                 # 示例审查报告（Markdown）
├── example_report.txt                # 示例审查报告（纯文本）
├── scripts/
│   └── export_report.py              # 报告导出工具
└── references/
    ├── compliance_rules.md           # 默认合规规则（含法律依据）
    └── prompts/
        ├── clause_extraction.md      # 条款提取提示词
        ├── risk_analysis.md          # 风险分析提示词
        ├── compliance_analysis.md    # 合规性分析提示词
        ├── report_generation.md      # 报告生成提示词
        └── accuracy_check.md         # 准确性检查提示词
```

## 🚀 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 导出报告

```bash
# 导出为纯文本
python scripts/export_report.py report.md --format txt

# 导出为 Word 文档
python scripts/export_report.py report.md --format docx

# 导出所有格式
python scripts/export_report.py report.md --format all
```

### 作为 AI 技能使用

将本目录放置在 AI 工具的 skills 目录下，AI 将自动识别并在用户需要合同审核时调用此技能。详见 [SKILL.md](SKILL.md) 了解完整的工作流程和提示词说明。

## 📖 合规规则

默认合规规则基于中国《民法典》相关条文，涵盖 9 类条款检查项。每条规则包含：

- 具体要求
- 法律依据（《民法典》条文编号）
- 量化判定标准
- 适用范围

可根据企业实际需求自定义合规规则，详见 [compliance_rules.md](references/compliance_rules.md)。

## 🛠 技术说明

- 核心流程基于 LLM（大语言模型）驱动，各步骤通过精心设计的提示词引导
- 每个步骤最多重试 2 次，确保输出格式和内容的准确性
- 报告导出支持 Markdown 表格到 Word 表格的自动转换

## 📄 许可证

本项目采用 [MIT 许可证](LICENSE) 开源。
