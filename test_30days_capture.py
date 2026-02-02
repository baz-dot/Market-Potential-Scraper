"""
测试30天数据获取
诊断为什么30天数据无法保存
"""

import os
import time
import logging
from dataeye_scraper import DataEyeScraper

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('test_30days.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


def test_30days_capture():
    """测试30天数据获取"""
    logger.info("="*60)
    logger.info("测试30天数据获取")
    logger.info("="*60)

    # 测试剧名
    test_drama = "天降萌宝老祖，孝子贤孙都跪下"

    try:
        with DataEyeScraper(headless=False) as scraper:
            # 登录
            logger.info("\n步骤 1: 登录 DataEye 平台")
            if not scraper.login():
                logger.error("登录失败，退出程序")
                return

            # 访问目标页面
            logger.info("\n步骤 2: 访问短剧素材页面...")
            scraper.page.goto(scraper.target_url, timeout=60000)
            time.sleep(3)

            # 点击海外短剧版本
            logger.info("\n步骤 3: 点击海外短剧版本...")
            scraper._click_overseas_version()
            time.sleep(2)

            # 输入搜索关键词
            logger.info("\n步骤 4: 输入搜索关键词...")
            if not scraper._input_search_keyword(test_drama):
                logger.error("✗ 输入搜索关键词失败")
                return

            # 点击搜索按钮
            logger.info("\n步骤 5: 点击搜索按钮...")
            scraper._click_search_button()
            time.sleep(5)  # 等待搜索结果加载

            logger.info("\n✓ 搜索完成，现在页面显示的是2年数据")
            logger.info("请手动检查页面，确认搜索结果已加载")
            input("\n按回车键继续测试30天筛选...")

            # 尝试点击"近30天"按钮
            logger.info("\n步骤 6: 尝试点击近30天筛选...")

            # 方法1: 直接点击
            logger.info("方法1: 直接点击近30天按钮")
            if scraper._click_time_filter_30d():
                logger.info("✓ 成功点击近30天按钮")
                time.sleep(3)

                logger.info("\n请手动检查页面是否切换到30天数据")
                input("按回车键继续...")

                # 尝试捕获API
                logger.info("\n步骤 7: 尝试捕获30天API响应...")
                logger.info("注意: 如果页面已经加载完成，可能无法捕获API")

            else:
                logger.error("✗ 点击近30天按钮失败")
                logger.info("\n请手动点击页面上的'近30天'按钮")
                input("点击完成后按回车键...")

            # 保持浏览器打开
            logger.info("\n测试完成，浏览器将保持打开状态")
            logger.info("请手动检查页面状态")
            input("按回车键关闭浏览器...")

    except KeyboardInterrupt:
        logger.info("\n用户中断程序")
    except Exception as e:
        logger.error(f"\n程序出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_30days_capture()
