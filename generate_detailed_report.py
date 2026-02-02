"""
生成详细的剧目分析报告
包括优先级分类和投放建议
"""

import os
import json

result_dir = "result/20260119"

# 读取所有剧目数据
drama_data = []

files_2y = [f for f in os.listdir(result_dir) if f.endswith('_2年.json') and not f.startswith('all_') and not f.startswith('scrape_')]

for file_2y in files_2y:
    drama_name = file_2y.replace('_2年.json', '')
    file_30d = file_2y.replace('_2年.json', '_30天.json')
    
    # 读取2年数据
    with open(os.path.join(result_dir, file_2y), 'r', encoding='utf-8') as f:
        data_2y = json.load(f)
    
    # 读取30天数据
    with open(os.path.join(result_dir, file_30d), 'r', encoding='utf-8') as f:
        data_30d = json.load(f)
    
    # 提取数据
    content_2y = data_2y.get('content', {})
    if content_2y is None:
        content_2y = {}
    total_records_2y = content_2y.get('totalRecord', 0)
    
    content_30d = data_30d.get('content', {})
    if content_30d is None:
        content_30d = {}
    total_records_30d = content_30d.get('totalRecord', 0)
    
    # 决策优先级
    if total_records_2y == 0 and total_records_30d == 0:
        priority = "S级"
        strategy = "蓝海爆款 - 重资源投入，首发优势"
        reason = "无投放数据，竞品未发现"
    elif total_records_2y > 50 and total_records_30d == 0:
        priority = "A级"
        strategy = "老剧翻红 - A级资源，新包装"
        reason = f"有历史数据({total_records_2y}条)但近期停投"
    elif total_records_2y > 0 and total_records_30d > 0:
        priority = "C级"
        strategy = "红海竞争 - 避开或延后"
        reason = f"近期仍在投放({total_records_30d}条)，竞争激烈"
    elif total_records_2y > 0 and total_records_30d == 0:
        priority = "B级"
        strategy = "观望 - B级资源，测试后扩量"
        reason = f"有少量历史数据({total_records_2y}条)"
    else:
        priority = "B级"
        strategy = "观望 - B级资源"
        reason = "数据不足"
    
    drama_data.append({
        "drama_name": drama_name,
        "records_2y": total_records_2y,
        "records_30d": total_records_30d,
        "priority": priority,
        "strategy": strategy,
        "reason": reason
    })

# 按优先级排序
priority_order = {"S级": 1, "A级": 2, "B级": 3, "C级": 4}
drama_data.sort(key=lambda x: (priority_order[x['priority']], -x['records_2y']))

# 输出报告
print("="*100)
print("32部剧市场潜力分析报告")
print("="*100)
print(f"\n总计已爬取: {len(drama_data)} 部剧")

# 按优先级分组
for priority in ["S级", "A级", "B级", "C级"]:
    dramas = [d for d in drama_data if d['priority'] == priority]
    if dramas:
        print(f"\n{'='*100}")
        print(f"{priority} 优先级 - {len(dramas)} 部剧")
        print(f"{'='*100}")
        
        for i, drama in enumerate(dramas, 1):
            print(f"\n{i}. {drama['drama_name']}")
            print(f"   📊 2年数据: {drama['records_2y']} 条 | 30天数据: {drama['records_30d']} 条")
            print(f"   🎯 策略: {drama['strategy']}")
            print(f"   💡 原因: {drama['reason']}")

# 保存为JSON
output_file = os.path.join(result_dir, "detailed_analysis_report.json")
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(drama_data, f, indent=2, ensure_ascii=False)

print(f"\n{'='*100}")
print(f"✓ 详细报告已保存: {output_file}")
print(f"{'='*100}")

