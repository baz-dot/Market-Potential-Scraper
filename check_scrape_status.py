"""
检查爬取失败的真实原因
区分技术失败和数据为空
"""

import os
import json

result_dir = "result/20260119"

# 加载配置文件中的所有剧目
with open("dramas_config.json", "r", encoding="utf-8") as f:
    config = json.load(f)
all_dramas = [d["name"] for d in config["dramas"]]

# 检查已爬取的剧目
scraped_dramas = []
failed_dramas = []

for drama_name in all_dramas:
    file_2y = f"{drama_name}_2年.json"
    file_30d = f"{drama_name}_30天.json"
    
    path_2y = os.path.join(result_dir, file_2y)
    path_30d = os.path.join(result_dir, file_30d)
    
    # 检查文件是否存在
    if os.path.exists(path_2y) and os.path.exists(path_30d):
        # 文件存在，检查是否是有效的JSON
        try:
            with open(path_2y, "r", encoding="utf-8") as f:
                data_2y = json.load(f)
            with open(path_30d, "r", encoding="utf-8") as f:
                data_30d = json.load(f)
            
            # 检查是否有statusCode
            if "statusCode" in data_2y and "statusCode" in data_30d:
                scraped_dramas.append({
                    "name": drama_name,
                    "status": "success",
                    "has_data_2y": data_2y.get("content", {}).get("totalRecord", 0) if data_2y.get("content") else 0,
                    "has_data_30d": data_30d.get("content", {}).get("totalRecord", 0) if data_30d.get("content") else 0
                })
            else:
                failed_dramas.append({
                    "name": drama_name,
                    "reason": "无效的JSON结构"
                })
        except Exception as e:
            failed_dramas.append({
                "name": drama_name,
                "reason": f"JSON解析失败: {str(e)}"
            })
    else:
        failed_dramas.append({
            "name": drama_name,
            "reason": "文件不存在"
        })

# 输出统计
print("="*100)
print("爬取状态详细分析")
print("="*100)
print(f"\n总剧目数: {len(all_dramas)}")
print(f"成功爬取: {len(scraped_dramas)} 部 ({len(scraped_dramas)/len(all_dramas)*100:.1f}%)")
print(f"失败: {len(failed_dramas)} 部 ({len(failed_dramas)/len(all_dramas)*100:.1f}%)")

# 分析成功爬取的剧目
has_data = [d for d in scraped_dramas if d["has_data_2y"] > 0 or d["has_data_30d"] > 0]
no_data = [d for d in scraped_dramas if d["has_data_2y"] == 0 and d["has_data_30d"] == 0]

print(f"\n成功爬取的 {len(scraped_dramas)} 部剧中:")
print(f"  - 有投放数据: {len(has_data)} 部 ({len(has_data)/len(scraped_dramas)*100:.1f}%)")
print(f"  - 无投放数据（蓝海）: {len(no_data)} 部 ({len(no_data)/len(scraped_dramas)*100:.1f}%)")

# 输出失败的剧目
if failed_dramas:
    print(f"\n{'='*100}")
    print(f"需要重新爬取的剧目（{len(failed_dramas)} 部）:")
    print(f"{'='*100}")
    for i, drama in enumerate(failed_dramas, 1):
        print(f"{i}. {drama['name']}")
        print(f"   原因: {drama['reason']}")

# 输出无数据的剧目（蓝海机会）
if no_data:
    print(f"\n{'='*100}")
    print(f"蓝海机会（{len(no_data)} 部）- 成功爬取但无投放数据:")
    print(f"{'='*100}")
    for i, drama in enumerate(no_data, 1):
        print(f"{i}. {drama['name']}")

# 保存失败列表
if failed_dramas:
    output_file = os.path.join(result_dir, "failed_dramas_list.json")
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(failed_dramas, f, indent=2, ensure_ascii=False)
    print(f"\n✓ 失败列表已保存: {output_file}")

print(f"\n{'='*100}")

