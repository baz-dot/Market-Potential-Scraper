"""
单独抓取30天数据的脚本
只获取近30天的数据，不获取2年数据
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
        logging.FileHandler('scrape_30days.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


def scrape_30days_only(scraper, drama_name: str):
    """
    只抓取30天数据

    Args:
        scraper: DataEyeScraper 实例
        drama_name: 短剧名称

    Returns:
        抓取结果
    """
    logger.info(f"\n{'='*60}")
    logger.info(f"开始抓取30天数据: {drama_name}")
    logger.info(f"{'='*60}")

    try:
        # 1. 访问目标页面
        logger.info("步骤 1: 访问短剧素材页面...")
        scraper.page.goto(scraper.target_url, timeout=60000)
        time.sleep(3)

        # 2. 点击"海外短剧版本"
        logger.info("步骤 2: 点击海外短剧版本...")
        scraper._click_overseas_version()

        # 3. 输入搜索关键词
        logger.info("步骤 3: 输入搜索关键词...")
        if not scraper._input_search_keyword(drama_name):
            logger.error("✗ 输入搜索关键词失败")
            return {"success": False, "error": "无法输入搜索关键词"}

        # 4. 点击搜索按钮（触发初始搜索）
        logger.info("步骤 4: 点击搜索按钮...")
        scraper._click_search_button()
        time.sleep(3)  # 等待搜索结果加载

        # 5. 点击"近30天"筛选并获取数据
        logger.info("步骤 5: 点击近30天筛选并获取数据...")
        data_30d = scraper._capture_api_with_action(
            drama_name, "30天",
            lambda: scraper._click_time_filter_30d()
        )

        if not data_30d:
            logger.error("✗ 获取近30天数据失败")
            return {"success": False, "error": "获取30天数据失败"}

        # 注意：data_30d 已经在 _capture_api_with_action() 中保存为 {剧名}_30天.json
        logger.info("✓ 30天数据已保存")

        # 返回成功结果
        return {
            "success": True,
            "drama_name": drama_name,
            "message": "30天数据已保存"
        }

    except Exception as e:
        logger.error(f"抓取过程出错: {e}")
        return {"success": False, "error": str(e)}


def main():
    """主函数"""
    logger.info("="*60)
    logger.info("DataEye 30天数据采集器")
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

            # 抓取30天数据
            logger.info("\n步骤 2: 开始抓取30天数据")
            results = []

            for i, drama_name in enumerate(test_dramas, 1):
                logger.info(f"\n进度: {i}/{len(test_dramas)}")
                result = scrape_30days_only(scraper, drama_name)
                results.append(result)

                # 每次搜索后等待一段时间
                if i < len(test_dramas):
                    wait_time = 3
                    logger.info(f"等待 {wait_time} 秒后继续...")
                    time.sleep(wait_time)

            # 保存结果汇总
            output_file = f"result/30days_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            os.makedirs('result', exist_ok=True)
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)

            logger.info(f"\n✓ 数据已保存到: {output_file}")
            logger.info(f"✓ 共抓取 {len(results)} 个短剧的30天数据")

    except KeyboardInterrupt:
        logger.info("\n用户中断程序")
    except Exception as e:
        logger.error(f"\n程序出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
