#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复 JSON 格式问题
将多个独立的 JSON 对象合并成一个 JSON 数组
"""

import json
import os
import sys


def fix_json_format(input_file, output_file=None):
    """
    修复 JSON 格式：将 }{ 分隔的多个对象合并成数组

    Args:
        input_file: 输入文件路径
        output_file: 输出文件路径（如果为 None，则覆盖原文件）
    """
    print(f"正在读取文件: {input_file}")

    # 读取原始内容
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 检查是否有 }{ 分隔符
    if '}{' not in content:
        print("文件格式正确，无需修复")
        return

    print(f"检测到格式问题，正在修复...")

    # 方法1: 将 }{ 替换为 },{
    fixed_content = content.replace('}{', '},{')

    # 在开头添加 [ 和结尾添加 ]
    fixed_content = '[' + fixed_content + ']'

    # 验证修复后的 JSON 是否有效
    try:
        json_data = json.loads(fixed_content)
        print(f"[OK] JSON 格式修复成功，共 {len(json_data)} 个对象")
    except json.JSONDecodeError as e:
        print(f"[ERROR] JSON 格式修复失败: {e}")
        return

    # 保存修复后的文件
    if output_file is None:
        output_file = input_file

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, ensure_ascii=False, indent=2)

    print(f"[OK] 已保存到: {output_file}")


def fix_all_json_files(directory):
    """
    批量修复目录下所有 JSON 文件

    Args:
        directory: 目录路径
    """
    json_files = [f for f in os.listdir(directory) if f.endswith('.json')]

    if not json_files:
        print(f"目录 {directory} 中没有找到 JSON 文件")
        return

    print(f"找到 {len(json_files)} 个 JSON 文件")

    for json_file in json_files:
        file_path = os.path.join(directory, json_file)
        print(f"\n处理: {json_file}")
        try:
            fix_json_format(file_path)
        except Exception as e:
            print(f"[ERROR] 处理失败: {e}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法:")
        print("  修复单个文件: python fix_json_format.py <json_file>")
        print("  批量修复目录: python fix_json_format.py <directory>")
        sys.exit(1)

    path = sys.argv[1]

    if os.path.isfile(path):
        fix_json_format(path)
    elif os.path.isdir(path):
        fix_all_json_files(path)
    else:
        print(f"错误: 路径不存在 - {path}")
        sys.exit(1)
