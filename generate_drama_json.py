import pandas as pd
import json

# Read the Excel file
df = pd.read_excel('漫剧IP.xlsx')

# Extract drama names (remove NaN values)
dramas = df['漫剧IP'].dropna().tolist()

# Also extract other useful information
drama_list = []
for idx, row in df.iterrows():
    if pd.notna(row['漫剧IP']):
        drama_info = {
            "name": row['漫剧IP'],
            "provider": row['版权方'] if pd.notna(row['版权方']) else "",
            "genre": row['题材'] if pd.notna(row['题材']) else "",
            "available": row['是否可购'] if pd.notna(row['是否可购']) else "",
            "price": row['购买条件/价格'] if pd.notna(row['购买条件/价格']) else "",
            "notes": row['备注'] if pd.notna(row['备注']) else ""
        }
        drama_list.append(drama_info)

# Create the configuration structure
config = {
    "dramas": drama_list,
    "settings": {
        "recent_days": 30,
        "lifecycle_days": 730,
        "output_path": "./reports/",
        "heat_score_weights": {
            "recent_30d_impressions": 0.4,
            "total_2y_impressions": 0.3,
            "lifecycle_days": 0.2,
            "publisher_count": 0.1
        }
    }
}

# Save to JSON file
with open('dramas_config.json', 'w', encoding='utf-8') as f:
    json.dump(config, f, ensure_ascii=False, indent=2)

print(f"Total dramas found: {len(drama_list)}")
print("\nDrama list:")
for i, drama in enumerate(drama_list, 1):
    print(f"{i}. {drama['name']} (Provider: {drama['provider']}, Genre: {drama['genre']})")

print("\n✓ Configuration saved to dramas_config.json")

