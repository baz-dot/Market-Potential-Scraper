"""
从 result 文件夹读取抓取的JSON数据，生成Excel报告
"""

import os
import json
import logging
from excel_generator import ExcelReportGenerator
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def _load_from_folder(folder_path: str, drama_data: dict, time_window: str):
    """
    从指定文件夹加载数据到 drama_data 字典

    Args:
        folder_path: 文件夹路径
        drama_data: 剧目数据字典（会被修改）
        time_window: 时间窗口 ('30天' 或 '2年')
    """
    all_files = os.listdir(folder_path)

    for filename in all_files:
        if not filename.endswith('.json'):
            continue

        filepath = os.path.join(folder_path, filename)

        try:
            # 解析文件名获取剧名
            drama_name = None
            if filename.endswith('_2年.json'):
                drama_name = filename.replace('_2年.json', '')
            elif filename.endswith('_30天.json'):
                drama_name = filename.replace('_30天.json', '')
            else:
                continue

            # 读取文件
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 初始化剧目数据
            if drama_name not in drama_data:
                drama_data[drama_name] = {
                    'drama_name': drama_name,
                    'success': True,
                    'aggregated': {
                        'window_2y': {},
                        'window_30d': {}
                    }
                }

            # 处理数据
            search_list = []
            if isinstance(data, list):
                for item in data:
                    content = item.get('content', {})
                    search_list.extend(content.get('searchList', []))
            else:
                content = data.get('content', {})
                search_list = content.get('searchList', [])

            # 聚合数据
            aggregated = aggregate_materials(search_list, time_window)

            if time_window == '2年':
                drama_data[drama_name]['aggregated']['window_2y'] = aggregated
            else:
                drama_data[drama_name]['aggregated']['window_30d'] = aggregated

            logger.info(f"✓ 加载: {filename} ({len(search_list)} 条素材)")

        except Exception as e:
            logger.error(f"❌ 加载失败: {filename} - {e}")
            continue


def load_results_from_folder(folder_path: str = "result", folder_30d: str = None, folder_2y: str = None):
    """
    从文件夹加载所有JSON结果文件
    支持 result 和 screenshots 两个文件夹
    支持从不同子文件夹分别加载30天和2年数据

    Args:
        folder_path: 结果文件夹路径
        folder_30d: 30天数据文件夹路径（可选）
        folder_2y: 2年数据文件夹路径（可选）

    Returns:
        结果列表
    """
    logger.info(f"从文件夹加载数据...")

    # 按剧名分组
    drama_data = {}

    # 如果指定了子文件夹，分别加载
    if folder_30d and folder_2y:
        logger.info(f"30天数据文件夹: {folder_30d}")
        logger.info(f"2年数据文件夹: {folder_2y}")

        # 加载30天数据
        if os.path.exists(folder_30d):
            _load_from_folder(folder_30d, drama_data, '30天')
        else:
            logger.error(f"❌ 30天数据文件夹不存在: {folder_30d}")

        # 加载2年数据
        if os.path.exists(folder_2y):
            _load_from_folder(folder_2y, drama_data, '2年')
        else:
            logger.error(f"❌ 2年数据文件夹不存在: {folder_2y}")

        results = list(drama_data.values())
        logger.info(f"✓ 共加载 {len(results)} 部短剧的数据")
        return results

    # 原有逻辑：从单个文件夹加载
    if not os.path.exists(folder_path):
        logger.error(f"❌ 文件夹不存在: {folder_path}")
        return []

    # 查找所有不带时间戳的JSON文件（完整数据文件）
    # 格式: {剧名}_2年.json 或 {剧名}_30天.json
    # 或者: api_{剧名}_2年_{时间戳}.json (screenshots文件夹)
    all_files = os.listdir(folder_path)

    for filename in all_files:
        if not filename.endswith('.json'):
            continue

        # 跳过截图文件
        if filename.startswith('search_'):
            continue

        filepath = os.path.join(folder_path, filename)

        try:
            # 解析文件名，支持多种格式
            drama_name = None
            time_window = None

            # 格式1: {剧名}_2年.json 或 {剧名}_30天.json (result文件夹)
            if filename.endswith('_2年.json'):
                drama_name = filename.replace('_2年.json', '')
                time_window = '2年'
            elif filename.endswith('_30天.json'):
                drama_name = filename.replace('_30天.json', '')
                time_window = '30天'
            # 格式2: api_{剧名}_2年_{时间戳}.json (screenshots文件夹)
            elif filename.startswith('api_') and '_2年_' in filename:
                parts = filename[4:].split('_2年_')
                drama_name = parts[0]
                time_window = '2年'
            elif filename.startswith('api_') and '_30天_' in filename:
                parts = filename[4:].split('_30天_')
                drama_name = parts[0]
                time_window = '30天'
            else:
                # 跳过无法识别的文件
                continue

            # 读取文件
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 初始化剧目数据
            if drama_name not in drama_data:
                drama_data[drama_name] = {
                    'drama_name': drama_name,
                    'success': True,
                    'aggregated': {
                        'window_2y': {},
                        'window_30d': {}
                    }
                }

            # 处理数据 - 支持数组格式和单对象格式
            search_list = []
            if isinstance(data, list):
                # 数组格式：合并所有对象的 searchList
                for item in data:
                    content = item.get('content', {})
                    search_list.extend(content.get('searchList', []))
            else:
                # 单对象格式
                content = data.get('content', {})
                search_list = content.get('searchList', [])

            # 聚合数据
            aggregated = aggregate_materials(search_list, time_window)

            if time_window == '2年':
                drama_data[drama_name]['aggregated']['window_2y'] = aggregated
            else:
                drama_data[drama_name]['aggregated']['window_30d'] = aggregated

            logger.info(f"✓ 加载: {filename} ({len(search_list)} 条素材)")

        except Exception as e:
            logger.error(f"❌ 加载失败: {filename} - {e}")
            continue

    # 转换为列表
    results = list(drama_data.values())
    logger.info(f"✓ 共加载 {len(results)} 部短剧的数据")

    return results


def aggregate_materials(materials, time_window):
    """
    聚合素材数据（与 dataeye_scraper.py 中的逻辑保持一致）

    Args:
        materials: 素材列表
        time_window: 时间窗口

    Returns:
        聚合后的数据
    """
    from datetime import datetime, timedelta

    logger.info(f"开始聚合 {len(materials)} 条素材数据（{time_window}）...")

    aggregated = {
        "total_exposure": 0,
        "total_downloads": 0,
        "creative_count": 0,
        "countries": set(),
        "platforms": set(),
        "publishers": set(),
        # 新增：详细统计
        "country_exposure": {},  # 每个国家的曝光量（估算）
        "platform_stats": {},    # 每个平台的统计
        "material_types": {},    # 素材类型统计
        "materials_detail": [],  # 保存素材明细用于后续分析
    }

    if time_window == '2年':
        aggregated["first_seen"] = None
        aggregated["last_seen"] = None
        aggregated["active_days"] = set()

    # 计算时间窗口
    today = datetime.now()
    window_30d = today - timedelta(days=30)
    window_2y = today - timedelta(days=730)

    for material in materials:
        try:
            # 解析日期
            first_seen_str = material.get('firstSeen', '')
            last_seen_str = material.get('lastSeen', '')

            if not first_seen_str or not last_seen_str:
                continue

            first_seen = datetime.strptime(first_seen_str, '%Y-%m-%d')
            last_seen = datetime.strptime(last_seen_str, '%Y-%m-%d')

            # 提取基本数据
            exposure = material.get('exposureNum', 0)
            downloads = material.get('downloadNum', 0)

            # 根据时间窗口过滤数据
            if time_window == '2年':
                # 2年窗口：first_seen 或 last_seen 在近2年内
                if first_seen >= window_2y or last_seen >= window_2y:
                    aggregated["total_exposure"] += exposure
                    aggregated["total_downloads"] += downloads
                    aggregated["creative_count"] += 1

                    # 更新首次/最后投放日期
                    if aggregated["first_seen"] is None or first_seen < aggregated["first_seen"]:
                        aggregated["first_seen"] = first_seen
                    if aggregated["last_seen"] is None or last_seen > aggregated["last_seen"]:
                        aggregated["last_seen"] = last_seen

                    # 统计活跃天数
                    release_days = material.get('releaseDay', 0)
                    for i in range(release_days):
                        day = first_seen + timedelta(days=i)
                        aggregated["active_days"].add(day.strftime('%Y-%m-%d'))

                    # 统计国家、平台、发行商（2年窗口）
                    countries = material.get('countries', [])
                    country_count = len(countries) if countries else 1

                    for country in countries:
                        country_name = country.get('countryName', '')
                        aggregated["countries"].add(country_name)

                        # 按国家统计曝光量（平均分配）
                        if country_name:
                            if country_name not in aggregated["country_exposure"]:
                                aggregated["country_exposure"][country_name] = 0
                            aggregated["country_exposure"][country_name] += exposure / country_count

                    media = material.get('media', {})
                    if media:
                        platform_name = media.get('mediaName', '')
                        aggregated["platforms"].add(platform_name)

                        # 按平台统计
                        if platform_name not in aggregated["platform_stats"]:
                            aggregated["platform_stats"][platform_name] = {
                                'exposure': 0, 'downloads': 0, 'count': 0
                            }
                        aggregated["platform_stats"][platform_name]['exposure'] += exposure
                        aggregated["platform_stats"][platform_name]['downloads'] += downloads
                        aggregated["platform_stats"][platform_name]['count'] += 1

                    publisher = material.get('publisher', {})
                    if publisher:
                        aggregated["publishers"].add(publisher.get('publisherName', ''))

                    # 统计素材类型
                    material_type = material.get('materialType', 0)
                    type_name = '视频' if material_type == 2 else '图片'
                    if type_name not in aggregated["material_types"]:
                        aggregated["material_types"][type_name] = 0
                    aggregated["material_types"][type_name] += 1

            elif time_window == '30天':
                # 30天窗口：last_seen 在近30天内
                if last_seen >= window_30d:
                    aggregated["total_exposure"] += exposure
                    aggregated["total_downloads"] += downloads
                    aggregated["creative_count"] += 1

                    # 统计国家、平台、发行商（30天窗口）
                    countries = material.get('countries', [])
                    country_count = len(countries) if countries else 1

                    for country in countries:
                        country_name = country.get('countryName', '')
                        aggregated["countries"].add(country_name)

                        # 按国家统计曝光量（平均分配）
                        if country_name:
                            if country_name not in aggregated["country_exposure"]:
                                aggregated["country_exposure"][country_name] = 0
                            aggregated["country_exposure"][country_name] += exposure / country_count

                    media = material.get('media', {})
                    if media:
                        platform_name = media.get('mediaName', '')
                        aggregated["platforms"].add(platform_name)

                        # 按平台统计
                        if platform_name not in aggregated["platform_stats"]:
                            aggregated["platform_stats"][platform_name] = {
                                'exposure': 0, 'downloads': 0, 'count': 0
                            }
                        aggregated["platform_stats"][platform_name]['exposure'] += exposure
                        aggregated["platform_stats"][platform_name]['downloads'] += downloads
                        aggregated["platform_stats"][platform_name]['count'] += 1

                    publisher = material.get('publisher', {})
                    if publisher:
                        aggregated["publishers"].add(publisher.get('publisherName', ''))

                    # 统计素材类型
                    material_type = material.get('materialType', 0)
                    type_name = '视频' if material_type == 2 else '图片'
                    if type_name not in aggregated["material_types"]:
                        aggregated["material_types"][type_name] = 0
                    aggregated["material_types"][type_name] += 1

        except Exception as e:
            logger.debug(f"处理素材失败: {e}")
            continue

    # 转换 set 为 list
    aggregated["countries"] = list(aggregated["countries"])
    aggregated["platforms"] = list(aggregated["platforms"])
    aggregated["publishers"] = list(aggregated["publishers"])

    # 计算生命周期（仅2年数据）
    if time_window == '2年':
        if aggregated["first_seen"] and aggregated["last_seen"]:
            lifecycle_days = (aggregated["last_seen"] - aggregated["first_seen"]).days
            aggregated["lifecycle_days"] = lifecycle_days
            aggregated["first_seen"] = aggregated["first_seen"].strftime('%Y-%m-%d')
            aggregated["last_seen"] = aggregated["last_seen"].strftime('%Y-%m-%d')
            aggregated["active_days_count"] = len(aggregated["active_days"])
            aggregated["active_days"] = list(aggregated["active_days"])
        else:
            aggregated["lifecycle_days"] = 0
            aggregated["active_days_count"] = 0

    logger.info(f"✓ 聚合完成: {aggregated['creative_count']} 条素材, 曝光 {aggregated['total_exposure']:,}")

    return aggregated


def main():
    """主函数"""
    logger.info("="*60)
    logger.info("从文件夹生成 Excel 报告")
    logger.info("="*60)

    import sys

    # 支持两种模式:
    # 1. 单文件夹模式: python generate_report_from_results.py result
    # 2. 双文件夹模式: python generate_report_from_results.py --30d result/20251231 --2y result/20251230
    if len(sys.argv) >= 5 and '--30d' in sys.argv and '--2y' in sys.argv:
        # 双文件夹模式
        idx_30d = sys.argv.index('--30d')
        idx_2y = sys.argv.index('--2y')
        folder_30d = sys.argv[idx_30d + 1]
        folder_2y = sys.argv[idx_2y + 1]
        logger.info(f"双文件夹模式:")
        logger.info(f"  30天数据: {folder_30d}")
        logger.info(f"  2年数据: {folder_2y}")
        results = load_results_from_folder(folder_30d=folder_30d, folder_2y=folder_2y)
    else:
        # 单文件夹模式
        folder = sys.argv[1] if len(sys.argv) > 1 else "result"
        logger.info(f"单文件夹模式: {folder}")
        results = load_results_from_folder(folder)

    if not results:
        logger.error("❌ 没有找到可用的数据文件")
        return

    # 生成报告
    try:
        logger.info("\n开始生成 Excel 报告...")
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_path = f"result/9部剧市场潜力分析报告_{timestamp}.xlsx"

        generator = ExcelReportGenerator(output_path=output_path)
        report_path = generator.generate_report(results)

        logger.info("\n" + "="*60)
        logger.info("✓ 报告生成成功!")
        logger.info(f"✓ 报告路径: {report_path}")
        logger.info("="*60)

    except Exception as e:
        logger.error(f"\n❌ 报告生成失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
