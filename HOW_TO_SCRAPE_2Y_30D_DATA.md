# 爬取2年和30天数据的方法总结

## 📋 找到的核心方法和文件

### 1. **`scrape_2y_only.py`** - 只爬取2年数据

**位置**: 项目根目录
**核心代码** (第60-64行):
```python
data_2y = scraper._capture_api_with_action(
    drama_name, "2年",
    lambda: scraper._click_search_button(),  # 点击搜索按钮，默认获取2年数据
    enable_pagination=True  # 启用自动翻页
)
```

**使用方法**:
```bash
python scrape_2y_only.py
```

---

### 2. **`scrape_30days_only.py`** - 只爬取30天数据

**位置**: 项目根目录
**核心代码** (第63-66行):
```python
data_30d = scraper._capture_api_with_action(
    drama_name, "30天",
    lambda: scraper._click_time_filter_30d(),  # 点击"近30天"筛选
    enable_pagination=True
)
```

**使用方法**:
```bash
python scrape_30days_only.py
```

---

### 3. **`scrape_32_dramas_both_windows.py`** - 同时爬取2年+30天数据

**位置**: 项目根目录（刚创建）
**核心代码** (第48-73行):
```python
# 步骤1: 先获取2年数据（默认）
data_2y = scraper._capture_api_with_action(
    drama_name, "2年",
    lambda: scraper._click_search_button(),
    enable_pagination=True
)

# 步骤2: 再获取30天数据
data_30d = scraper._capture_api_with_action(
    drama_name, "30天",
    lambda: scraper._click_time_filter_30d(),
    enable_pagination=True
)

# 步骤3: 合并数据
result = scraper._merge_time_window_data(drama_name, data_2y, data_30d)
```

**使用方法**:
```bash
python scrape_32_dramas_both_windows.py
```

---

## 🔧 核心工具方法（在 `dataeye_scraper.py` 中）

### 1. `_capture_api_with_action()` - 捕获API并自动翻页
**位置**: 第623-719行
**功能**: 捕获API响应并自动翻页获取所有数据
```python
def _capture_api_with_action(self, drama_name: str, time_window: str, 
                             action_func, enable_pagination: bool = True) -> Optional[Dict]
```

### 2. `_click_time_filter_30d()` - 点击30天筛选
**位置**: 第967-1004行
**功能**: 点击"近30天"时间筛选按钮
```python
def _click_time_filter_30d(self) -> bool
```

### 3. `_merge_time_window_data()` - 合并数据
**位置**: 第1006-1071行
**功能**: 合并2年和30天的数据
```python
def _merge_time_window_data(self, drama_name: str, 
                            data_2y: Optional[Dict], 
                            data_30d: Optional[Dict]) -> Dict
```

### 4. `_process_api_response()` - 处理API响应
**位置**: 第260-317行
**功能**: 处理API返回的数据
```python
def _process_api_response(self, drama_name: str, 
                          api_data: Dict, 
                          time_window: str = "未知") -> Dict
```

### 5. `_aggregate_by_time_windows()` - 按时间窗口聚合
**位置**: 第319-467行
**功能**: 按30天和2年时间窗口聚合素材数据
```python
def _aggregate_by_time_windows(self, drama_name: str, 
                               materials: List[Dict]) -> Dict
```

---

## 🚀 使用方法

### 方法1: 分别爬取（使用现有脚本）

```bash
# 先爬取2年数据
python scrape_2y_only.py

# 再爬取30天数据
python scrape_30days_only.py
```

### 方法2: 同时爬取（推荐）

```bash
# 同时爬取所有32部剧的2年和30天数据
python scrape_32_dramas_both_windows.py
```

### 方法3: 手动登录模式（避免Cookie失效）

```bash
# 使用手动登录方式爬取
python run_scrape_with_manual_login.py
```

---

## 📊 爬取流程说明

对于每一部剧，爬取流程如下：

```
1. 访问短剧素材页面
   ↓
2. 点击"海外短剧版本"
   ↓
3. 输入搜索关键词（剧名）
   ↓
4. 点击搜索按钮 → 捕获2年数据（默认）
   ↓
5. 点击"近30天"筛选 → 捕获30天数据
   ↓
6. 合并2年和30天的数据
   ↓
7. 保存到 result/日期/ 目录
```

---

## 📁 输出文件结构

```
result/
└── 20260119/                          # 按日期分文件夹
    ├── 婉心计_2年.json                # 每部剧的2年数据
    ├── 婉心计_30天.json               # 每部剧的30天数据
    ├── 别惹肥妃她可是五核驱动_2年.json
    ├── 别惹肥妃她可是五核驱动_30天.json
    ├── ...
    ├── all_dramas_summary_20260119_183000.json  # 所有剧的汇总数据
    └── scrape_statistics_20260119_183000.json   # 爬取统计信息
```

---

## 🔑 关键配置文件

### `dramas_config.json` - 剧目配置
```json
{
  "dramas": [
    {
      "name": "婉心计",
      "provider": "必看",
      "genre": "古风，重生复仇，虐渣",
      "available": "",
      "price": "",
      "notes": ""
    },
    ...
  ],
  "settings": {
    "recent_days": 30,
    "lifecycle_days": 730,
    "output_path": "./reports/"
  }
}
```

### `dataeye_cookies.json` - 登录Cookie
需要手动登录后保存，或使用 `quick_save_cookies.py` 脚本保存。

---

## ⚠️ 注意事项

1. **Cookie失效问题**: 如果Cookie失效，需要重新登录
2. **爬取速度**: 每部剧之间间隔5秒，避免被封
3. **数据完整性**: 启用自动翻页功能，确保获取所有数据
4. **错误处理**: 脚本会自动记录失败的剧目，可以单独重新爬取

---

## 🎯 快速开始

1. **确保已登录**: 运行 `python quick_save_cookies.py` 保存Cookie
2. **运行爬取脚本**: `python scrape_32_dramas_both_windows.py`
3. **查看结果**: 在 `result/日期/` 目录下查看爬取的数据

---

## 📞 常见问题

### Q1: Cookie失效怎么办？
**A**: 运行 `python quick_save_cookies.py` 重新保存Cookie

### Q2: 如何只爬取部分剧目？
**A**: 修改 `dramas_config.json` 文件，只保留需要爬取的剧目

### Q3: 爬取失败怎么办？
**A**: 查看日志文件 `scrape_32_dramas_both.log`，找到失败原因

### Q4: 如何查看爬取进度？
**A**: 查看终端输出或日志文件，会显示当前进度 [x/32]

---

## 📝 总结

你的代码中已经有完整的2年和30天数据爬取功能：
- ✅ `scrape_2y_only.py` - 爬取2年数据
- ✅ `scrape_30days_only.py` - 爬取30天数据
- ✅ `scrape_32_dramas_both_windows.py` - 同时爬取2年+30天数据
- ✅ `dataeye_scraper.py` - 核心爬虫类，包含所有工具方法

现在你可以直接使用这些脚本来爬取所有32部剧的ADX数据了！

