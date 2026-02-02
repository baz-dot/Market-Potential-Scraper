"""
重新爬取2部包含斜杠的剧目
这2部剧之前因为文件名包含 / 导致保存失败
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
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("scrape_2_slash_dramas.log", encoding="utf-8")
    ]
)
logger = logging.getLogger(__name__)

# 需要重新爬取的2部剧（包含斜杠）
DRAMAS_WITH_SLASH = [
    "国运擂台：神英复苏碾压万洲/神英纪：英灵复苏镇万洲",
    "穿成老头乐：致富九零年代/从一辆老头乐开始的致富之路"
]


def scrape_drama_both_windows(scraper: DataEyeScraper, drama_name: str) -> dict:
    """爬取单个剧目的2年和30天数据"""
    logger.info(f"\n{'='*80}")
    logger.info(f"开始爬取: {drama_name}")
    logger.info(f"{'='*80}")
    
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
            return {"success": False, "drama_name": drama_name, "error": "无法输入搜索关键词"}
        
        # 4. 点击搜索按钮并捕获2年数据
        logger.info("步骤 4: 捕获2年数据...")
        data_2y = scraper._capture_api_with_action(
            drama_name, "2年",
            lambda: scraper._click_search_button(),
            enable_pagination=True
        )
        logger.info(f"✓ 2年数据: {'成功' if data_2y else '失败'}")
        
        # 5. 点击"近30天"筛选并捕获30天数据
        logger.info("步骤 5: 捕获30天数据...")
        time.sleep(2)
        data_30d = scraper._capture_api_with_action(
            drama_name, "30天",
            lambda: scraper._click_time_filter_30d(),
            enable_pagination=True
        )
        logger.info(f"✓ 30天数据: {'成功' if data_30d else '失败'}")
        
        # 6. 合并数据
        result = scraper._merge_time_window_data(drama_name, data_2y, data_30d)
        
        # 检查文件是否保存成功
        safe_name = drama_name.replace('/', '_').replace('\\', '_')
        file_2y = f"{scraper.result_dir}/{safe_name}_2年.json"
        file_30d = f"{scraper.result_dir}/{safe_name}_30天.json"
        
        if os.path.exists(file_2y) and os.path.exists(file_30d):
            logger.info(f"✓ 文件保存成功:")
            logger.info(f"  - {file_2y}")
            logger.info(f"  - {file_30d}")
        else:
            logger.warning(f"⚠ 文件可能未保存成功")
        
        return result
        
    except Exception as e:
        logger.error(f"✗ 爬取出错: {e}")
        import traceback
        traceback.print_exc()
        return {"success": False, "drama_name": drama_name, "error": str(e)}


def main():
    logger.info("="*80)
    logger.info("重新爬取2部包含斜杠的剧目")
    logger.info("="*80)
    
    try:
        with DataEyeScraper(headless=False) as scraper:
            # 登录
            logger.info("\n登录 DataEye 平台...")
            if not scraper.login():
                logger.error("✗ 登录失败")
                return
            logger.info("✓ 登录成功\n")
            
            # 爬取
            for idx, drama_name in enumerate(DRAMAS_WITH_SLASH, 1):
                logger.info(f"\n进度: [{idx}/{len(DRAMAS_WITH_SLASH)}]")
                result = scrape_drama_both_windows(scraper, drama_name)
                
                if result.get("success"):
                    logger.info(f"✓ {drama_name} - 成功")
                else:
                    logger.warning(f"✗ {drama_name} - 失败")
                
                if idx < len(DRAMAS_WITH_SLASH):
                    time.sleep(5)
            
            logger.info("\n" + "="*80)
            logger.info("🎉 完成！")
            logger.info("="*80)
    
    except Exception as e:
        logger.error(f"程序出错: {e}")


if __name__ == "__main__":
    main()

