"""
快速统计已爬取的28部剧的数据情况
"""

import os
import json

result_dir = "result/20260119"

# 统计信息
total_dramas = 0
has_data_2y = 0
has_data_30d = 0
no_data = 0

drama_stats = []

# 获取所有2年数据文件
files_2y = [f for f in os.listdir(result_dir) if f.endswith('_2年.json') and not f.startswith('all_') and not f.startswith('scrape_')]

for file_2y in files_2y:
    drama_name = file_2y.replace('_2年.json', '')
    file_30d = file_2y.replace('_2年.json', '_30天.json')
    
    total_dramas += 1
    
    # 读取2年数据
    with open(os.path.join(result_dir, file_2y), 'r', encoding='utf-8') as f:
        data_2y = json.load(f)
    
    # 读取30天数据
    with open(os.path.join(result_dir, file_30d), 'r', encoding='utf-8') as f:
        data_30d = json.load(f)
    
    # 检查是否有数据
    content_2y = data_2y.get('content', {})
    if content_2y is None:
        content_2y = {}
    total_records_2y = content_2y.get('totalRecord', 0)
    
    content_30d = data_30d.get('content', {})
    if content_30d is None:
        content_30d = {}
    total_records_30d = content_30d.get('totalRecord', 0)
    
    # 统计
    if total_records_2y > 0:
        has_data_2y += 1
    if total_records_30d > 0:
        has_data_30d += 1
    if total_records_2y == 0 and total_records_30d == 0:
        no_data += 1
    
    drama_stats.append({
        "drama_name": drama_name,
        "records_2y": total_records_2y,
        "records_30d": total_records_30d,
        "has_data": total_records_2y > 0 or total_records_30d > 0
    })

# 输出统计
print("="*80)
print("已爬取剧目数据统计")
print("="*80)
print(f"总计已爬取: {total_dramas} 部剧")
print(f"有2年数据: {has_data_2y} 部 ({has_data_2y/total_dramas*100:.1f}%)")
print(f"有30天数据: {has_data_30d} 部 ({has_data_30d/total_dramas*100:.1f}%)")
print(f"完全没有数据: {no_data} 部 ({no_data/total_dramas*100:.1f}%)")

# 输出没有数据的剧目（蓝海机会）
print("\n" + "="*80)
print("没有投放数据的剧目（蓝海机会）：")
print("="*80)
no_data_dramas = [d for d in drama_stats if not d['has_data']]
if no_data_dramas:
    for i, drama in enumerate(no_data_dramas, 1):
        print(f"{i}. {drama['drama_name']}")
else:
    print("所有剧目都有投放数据")

# 输出有数据的剧目
print("\n" + "="*80)
print("有投放数据的剧目：")
print("="*80)
has_data_dramas = [d for d in drama_stats if d['has_data']]
has_data_dramas.sort(key=lambda x: x['records_2y'], reverse=True)

for i, drama in enumerate(has_data_dramas, 1):
    print(f"{i}. {drama['drama_name']}")
    print(f"   - 2年数据: {drama['records_2y']} 条")
    print(f"   - 30天数据: {drama['records_30d']} 条")

print("\n" + "="*80)
print("统计完成！")
print("="*80)

