#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
合同审查报告导出工具

支持将 Markdown 格式的合同审查报告导出为 txt、md、docx 格式。

用法:
    python export_report.py <input_file> --format <format>
    python export_report.py report.md --format txt
    python export_report.py report.md --format md
    python export_report.py report.md --format docx
    python export_report.py report.md --format all

依赖:
    - python-docx (Word 导出)
"""

import argparse
import os
import re
import sys
from pathlib import Path


def read_markdown(file_path: str) -> str:
    """读取 Markdown 文件内容"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def markdown_to_plain_text(markdown_content: str) -> str:
    """将 Markdown 转换为纯文本"""
    text = markdown_content
    
    # 移除代码块
    text = re.sub(r'```[\s\S]*?```', '', text)
    text = re.sub(r'`([^`]+)`', r'\1', text)
    
    # 转换标题
    text = re.sub(r'^#{1,6}\s+(.+)$', r'\1', text, flags=re.MULTILINE)
    
    # 移除粗体和斜体标记
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    text = re.sub(r'__(.+?)__', r'\1', text)
    text = re.sub(r'_(.+?)_', r'\1', text)
    
    # 转换链接
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    
    # 移除图片
    text = re.sub(r'!\[([^\]]*)\]\([^)]+\)', r'', text)
    
    # 转换列表符号
    text = re.sub(r'^[-*+]\s+', '• ', text, flags=re.MULTILINE)
    text = re.sub(r'^\d+\.\s+', '', text, flags=re.MULTILINE)
    
    # 移除水平线
    text = re.sub(r'^[-*_]{3,}$', '', text, flags=re.MULTILINE)
    
    # 清理多余空行
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip()


def export_to_txt(markdown_content: str, output_path: str) -> None:
    """导出为纯文本格式"""
    plain_text = markdown_to_plain_text(markdown_content)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(plain_text)
    print(f"[OK] 已导出 TXT: {output_path}")


def export_to_md(markdown_content: str, output_path: str) -> None:
    """导出为 Markdown 格式（复制）"""
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(markdown_content)
    print(f"[OK] 已导出 MD: {output_path}")


def _parse_markdown_table(lines: list, start_index: int) -> tuple:
    """解析 Markdown 表格行，返回 (表头列表, 数据行列表, 消耗的行数)"""
    table_rows = []
    i = start_index

    while i < len(lines):
        line = lines[i].strip()
        # 检查是否仍是表格行（以 | 开头和结尾）
        if not line.startswith('|') or not line.endswith('|'):
            break
        # 跳过分隔行（如 |---|---|）
        if re.match(r'^\|[\s\-:]+\|$', line):
            i += 1
            continue
        # 提取单元格内容
        cells = [cell.strip() for cell in line.strip('|').split('|')]
        table_rows.append(cells)
        i += 1

    consumed = i - start_index
    if len(table_rows) >= 1:
        header = table_rows[0]
        data = table_rows[1:]
        return header, data, consumed
    return None, None, 0


def export_to_docx(markdown_content: str, output_path: str) -> None:
    """导出为 Word 文档格式，支持标题、列表、表格和普通段落"""
    try:
        from docx import Document
        from docx.shared import Pt, Inches
        from docx.enum.text import WD_ALIGN_PARAGRAPH
    except ImportError:
        print("错误: 需要安装 python-docx 库")
        print("请运行: pip install python-docx")
        sys.exit(1)

    doc = Document()

    # 设置文档样式
    style = doc.styles['Normal']
    font = style.font
    font.name = '微软雅黑'
    font.size = Pt(11)

    lines = markdown_content.split('\n')
    i = 0

    while i < len(lines):
        line = lines[i].strip()

        if not line:
            doc.add_paragraph()
            i += 1
            continue

        # 处理表格（以 | 开头的行）
        if line.startswith('|') and line.endswith('|'):
            header, data, consumed = _parse_markdown_table(lines, i)
            if header and consumed > 0:
                # 创建 Word 表格
                num_cols = len(header)
                num_rows = 1 + len(data)
                table = doc.add_table(rows=num_rows, cols=num_cols, style='Table Grid')

                # 填充表头（加粗）
                for col_idx, cell_text in enumerate(header):
                    cell = table.rows[0].cells[col_idx]
                    cell.text = ''
                    run = cell.paragraphs[0].add_run(cell_text)
                    run.bold = True
                    run.font.size = Pt(10)

                # 填充数据行
                for row_idx, row_data in enumerate(data):
                    for col_idx, cell_text in enumerate(row_data):
                        if col_idx < num_cols:
                            cell = table.rows[row_idx + 1].cells[col_idx]
                            cell.text = cell_text
                            cell.paragraphs[0].runs[0].font.size = Pt(10) if cell.paragraphs[0].runs else None

                doc.add_paragraph()  # 表格后空一行
                i += consumed
                continue

        # 处理标题
        if line.startswith('# '):
            heading = doc.add_heading(line[2:], level=0)
            heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif line.startswith('## '):
            doc.add_heading(line[3:], level=1)
        elif line.startswith('### '):
            doc.add_heading(line[4:], level=2)
        elif line.startswith('#### '):
            doc.add_heading(line[5:], level=3)
        # 处理列表
        elif line.startswith('- ') or line.startswith('* '):
            doc.add_paragraph(line[2:], style='List Bullet')
        elif re.match(r'^\d+\.\s', line):
            text = re.sub(r'^\d+\.\s', '', line)
            doc.add_paragraph(text, style='List Number')
        # 处理普通段落
        else:
            # 移除 Markdown 格式
            clean_line = re.sub(r'\*\*(.+?)\*\*', r'\1', line)
            clean_line = re.sub(r'\*(.+?)\*', r'\1', clean_line)
            clean_line = re.sub(r'`(.+?)`', r'\1', clean_line)
            doc.add_paragraph(clean_line)

        i += 1

    doc.save(output_path)
    print(f"[OK] 已导出 DOCX: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description='合同审查报告导出工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  python export_report.py report.md --format txt     导出为纯文本
  python export_report.py report.md --format md      导出为 Markdown
  python export_report.py report.md --format docx    导出为 Word 文档
  python export_report.py report.md --format all     导出所有格式
        '''
    )
    
    parser.add_argument(
        'input_file',
        help='输入的 Markdown 文件路径'
    )
    
    parser.add_argument(
        '--format', '-f',
        choices=['txt', 'md', 'docx', 'all'],
        default='all',
        help='导出格式 (默认: all)'
    )
    
    parser.add_argument(
        '--output', '-o',
        help='输出目录 (默认: 输入文件所在目录)'
    )
    
    args = parser.parse_args()
    
    # 检查输入文件
    if not os.path.exists(args.input_file):
        print(f"错误: 文件不存在 - {args.input_file}")
        sys.exit(1)
    
    # 确定输出目录
    input_path = Path(args.input_file)
    output_dir = Path(args.output) if args.output else input_path.parent
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 读取 Markdown 内容
    markdown_content = read_markdown(args.input_file)
    base_name = input_path.stem
    
    # 根据格式导出
    formats_to_export = ['txt', 'md', 'docx'] if args.format == 'all' else [args.format]
    
    print(f"\n正在导出报告: {args.input_file}")
    print("-" * 40)
    
    for fmt in formats_to_export:
        output_path = str(output_dir / f"{base_name}.{fmt}")
        
        if fmt == 'txt':
            export_to_txt(markdown_content, output_path)
        elif fmt == 'md':
            export_to_md(markdown_content, output_path)
        elif fmt == 'docx':
            export_to_docx(markdown_content, output_path)
    
    print("-" * 40)
    print("导出完成！\n")


if __name__ == '__main__':
    main()
