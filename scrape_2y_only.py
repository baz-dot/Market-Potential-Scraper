"""
DataEye 短剧市场潜力数据采集器 - 仅抓取两年数据
专门用于单独抓取近2年的历史数据
"""

import os
import json
import time
import logging
from datetime import datetime
from dataeye_scraper import DataEyeScraper

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('scrape_2y_only.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


def scrape_2y_data_only(drama_name: str, scraper: DataEyeScraper):
    """
    只抓取近2年的数据（不抓取30天数据）

    Args:
        drama_name: 短剧名称
        scraper: DataEyeScraper 实例

    Returns:
        包含2年数据的字典
    """
    logger.info(f"\n{'='*60}")
    logger.info(f"开始抓取短剧（仅2年数据）: {drama_name}")
    logger.info(f"{'='*60}")

    try:
        # 1. 访问目标页面
        logger.info("步骤 1: 访问短剧素材页面...")
        scraper.page.goto(scraper.target_url, timeout=60000)
        time.sleep(3)

        # 2. 点击"海外短剧版本"
        logger.info("步骤 2: 点击海外短剧版本...")
        if not scraper._click_overseas_version():
            logger.error("✗ 点击海外短剧版本失败")
            return {"success": False, "error": "无法点击海外短剧版本"}

        # 3. 输入搜索关键词
        logger.info("步骤 3: 输入搜索关键词...")
        if not scraper._input_search_keyword(drama_name):
            logger.error("✗ 输入搜索关键词失败")
            return {"success": False, "error": "无法输入搜索关键词"}

        # 4. 设置监听器并点击搜索（只抓取2年数据）
        logger.info("步骤 4: 设置监听器并点击搜索（抓取2年数据）...")
        data_2y = scraper._capture_api_with_action(
            drama_name, "2年",
            lambda: scraper._click_search_button(),
            enable_pagination=True  # 启用自动翻页
        )

        if not data_2y:
            logger.error("✗ 获取2年数据失败")
            return {
                "success": False,
                "drama_name": drama_name,
                "error": "获取2年数据失败"
            }

        # 5. 处理2年数据
        logger.info("步骤 5: 处理2年数据...")
        result_2y = scraper._process_api_response(drama_name, data_2y, time_window="2年")

        if not result_2y.get("success"):
            return result_2y

        # 6. 返回结果
        final_result = {
            "success": True,
            "drama_name": drama_name,
            "window_2y": result_2y.get("aggregated", {}).get("window_2y", {}),
            "total_records_2y": result_2y.get("total_records", 0),
            "scraped_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        logger.info("✓ 2年数据抓取完成")
        logger.info(f"  - 总记录数: {final_result['total_records_2y']}")
        logger.info(f"  - 素材数: {final_result['window_2y'].get('creative_count', 0)}")
        logger.info(f"  - 总曝光: {final_result['window_2y'].get('total_exposure', 0):,}")

        return final_result

    except Exception as e:
        logger.error(f"抓取过程出错: {e}")
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "drama_name": drama_name,
            "error": str(e)
        }


def main():
    """主函数"""
    logger.info("="*60)
    logger.info("DataEye 短剧数据采集器 - 仅抓取2年数据")
    logger.info("="*60)

    # 从配置文件读取剧集列表
    config_file = "dramas_config.json"
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        test_dramas = [d["name"] for d in config.get("dramas", [])]
        logger.info(f"从 {config_file} 加载了 {len(test_dramas)} 部剧")
    except FileNotFoundError:
        logger.error(f"配置文件 {config_file} 不存在")
        return
    except json.JSONDecodeError as e:
        logger.error(f"配置文件格式错误: {e}")
        return

    try:
        with DataEyeScraper(headless=False) as scraper:
            # 登录
            logger.info("\n步骤 1: 登录 DataEye 平台")
            if not scraper.login():
                logger.error("登录失败，退出程序")
                return

            # 抓取短剧数据（仅2年）
            logger.info("\n步骤 2: 开始抓取短剧数据（仅2年）")
            all_results = []

            for i, drama_name in enumerate(test_dramas, 1):
                logger.info(f"\n进度: {i}/{len(test_dramas)}")
                result = scrape_2y_data_only(drama_name, scraper)
                all_results.append(result)

                # 每次搜索后等待一段时间，避免请求过快
                if i < len(test_dramas):
                    wait_time = 3
                    logger.info(f"等待 {wait_time} 秒后继续...")
                    time.sleep(wait_time)

            # 保存结果
            output_file = f"dataeye_2y_only_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(all_results, f, indent=2, ensure_ascii=False)

            logger.info(f"\n✓ 数据已保存到: {output_file}")
            logger.info(f"✓ 共抓取 {len(all_results)} 个短剧的2年数据")

            # 统计成功和失败的数量
            success_count = sum(1 for r in all_results if r.get("success"))
            failed_count = len(all_results) - success_count
            logger.info(f"✓ 成功: {success_count} 个, 失败: {failed_count} 个")

    except KeyboardInterrupt:
        logger.info("\n用户中断程序")
    except Exception as e:
        logger.error(f"\n程序出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
