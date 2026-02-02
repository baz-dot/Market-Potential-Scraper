import pandas as pd

file = 'result/9部剧市场潜力分析报告_20251225_234600.xlsx'

# 读取所有工作表名称
sheets = pd.ExcelFile(file).sheet_names
print('工作表列表:')
for i, s in enumerate(sheets, 1):
    print(f'{i}. {s}')

print('\n' + '='*60)

# 读取 Sheet1 数据
df1 = pd.read_excel(file, sheet_name=sheets[0])
print(f'\nSheet1: {sheets[0]}')
print(f'行数: {len(df1)}')
print(f'列名: {list(df1.columns)}')
print('\n前10行数据:')
print(df1.head(10).to_string(index=False))
