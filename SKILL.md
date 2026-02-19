---
name: contract-review
description: 企业合同智能审核技能。当用户需要审核企业合同、提取关键条款、进行风险量化分析、检查合规性、生成审查报告或导出报告（txt/md/word格式）时，应使用此技能。
---

# 合同审核技能

此技能提供企业合同智能审核的完整工作流程，包括条款提取、风险分析、合规性检查、报告生成和准确性验证。

## 适用场景

- 审核企业合同文件（支持 txt/docx/pdf 格式）
- 提取合同9类关键条款
- 量化评估合同风险（0-100分）
- 检查合同合规性
- 生成专业的合同审查报告
- 导出报告为 txt/md/word 格式

## 审核工作流程

合同审核采用 **6步流水线**处理模式：

```
文件解析 → 条款提取 → 风险分析 → 合规性分析 → 报告生成 → 准确性检查
```

### 步骤0: 文件解析

将上传的合同文件转换为纯文本，支持以下格式：

| 格式 | 解析方式 | 依赖 |
|------|---------|------|
| `.txt` | 直接读取，自动检测编码（UTF-8 / GBK） | 无 |
| `.docx` | 使用 `python-docx` 提取段落和表格文本 | `pip install python-docx` |
| `.pdf` | 使用 `pdfplumber` 提取文字，保留表格结构 | `pip install pdfplumber` |

**输入**: 合同文件路径
**输出**: 合同纯文本字符串

### 步骤1: 条款提取

使用 `references/prompts/clause_extraction.md` 中的提示词提取以下9类条款：
1. 合同双方信息
2. 合同标的
3. 价格与支付条款
4. 交付条款
5. 违约责任
6. 争议解决方式
7. 保密条款
8. 合同有效期
9. 终止条款

**输入**: 合同原文
**输出**: JSON 格式的条款数据

### 步骤2: 风险分析

使用 `references/prompts/risk_analysis.md` 中的提示词进行风险量化分析。

**输入**: 步骤1的条款 JSON
**输出**: 风险评估 JSON（含0-100分的风险得分）

风险等级划分：
- 0-30分: 低风险
- 31-60分: 中等风险
- 61-100分: 高风险

### 步骤3: 合规性分析

使用 `references/prompts/compliance_analysis.md` 中的提示词检查合规性。默认合规规则见 `references/compliance_rules.md`。

**输入**: 步骤1的条款 JSON + 合规规则
**输出**: 合规性评估 JSON（含0-100分的合规得分）

### 步骤4: 报告生成

使用 `references/prompts/report_generation.md` 中的提示词生成综合审查报告。

**输入**: 条款信息 + 风险分析 + 合规性分析
**输出**: Markdown 格式的审查报告，包含6个章节

### 步骤5: 准确性检查

使用 `references/prompts/accuracy_check.md` 中的提示词验证报告质量。

**输入**: 原始合同 + 生成的报告
**输出**: 准确性检查报告

## 错误处理

各步骤中 LLM 返回格式不正确时，采用以下策略：

| 步骤 | 异常情况 | 处理策略 |
|------|---------|----------|
| 条款提取 | 返回的不是有效 JSON | 重试最多 2 次，提示词中强调 JSON 输出要求 |
| 风险分析 | 缺少风险得分字段 | 要求 LLM 补充，或默认为 50（中等风险） |
| 合规分析 | 缺少合规性得分 | 要求 LLM 补充，或默认为 60（基本合规） |
| 报告生成 | 报告缺少必要章节 | 重新生成，指定必须包含的章节列表 |
| 准确性检查 | 检查结果不明确 | 重新提交检查请求，附上更明确的检查要求 |

**通用原则**：每个步骤最多重试 2 次。2 次重试后仍失败，则记录错误信息并跳过该步骤，在报告中标注该部分为"分析失败，建议人工复核"。

## 导出报告

要将审查报告导出为其他格式，运行导出脚本：

```bash
# 导出为纯文本
python scripts/export_report.py report.md --format txt

# 导出为 Markdown（复制）
python scripts/export_report.py report.md --format md

# 导出为 Word 文档
python scripts/export_report.py report.md --format docx

# 同时导出所有格式
python scripts/export_report.py report.md --format all
```

## 参考文档

提示词文件位于 `references/prompts/` 目录：
- `clause_extraction.md` - 条款提取提示词
- `risk_analysis.md` - 风险分析提示词
- `compliance_analysis.md` - 合规性分析提示词
- `report_generation.md` - 报告生成提示词
- `accuracy_check.md` - 准确性检查提示词

合规规则模板位于 `references/compliance_rules.md`。
