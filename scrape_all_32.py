"""
重新爬取所有32部剧的2年和30天数据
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
        logging.FileHandler("scrape_all_32_dramas.log", encoding="utf-8")
    ]
)
logger = logging.getLogger(__name__)


def scrape_drama(scraper: DataEyeScraper, drama_name: str) -> dict:
    """爬取单个剧目的2年和30天数据"""
    logger.info(f"\n{'='*60}")
    logger.info(f"开始爬取: {drama_name}")
    logger.info(f"{'='*60}")
    
    try:
        # 1. 访问目标页面
        scraper.page.goto(scraper.target_url, timeout=60000)
        time.sleep(3)
        
        # 2. 点击"海外短剧版本"
        scraper._click_overseas_version()
        
        # 3. 输入搜索关键词
        if not scraper._input_search_keyword(drama_name):
            return {"success": False, "drama_name": drama_name, "error": "输入关键词失败"}
        
        # 4. 捕获2年数据
        logger.info("捕获2年数据...")
        data_2y = scraper._capture_api_with_action(
            drama_name, "2年",
            lambda: scraper._click_search_button(),
            enable_pagination=True
        )
        
        # 5. 捕获30天数据
        logger.info("捕获30天数据...")
        time.sleep(2)
        data_30d = scraper._capture_api_with_action(
            drama_name, "30天",
            lambda: scraper._click_time_filter_30d(),
            enable_pagination=True
        )
        
        # 6. 合并数据
        result = scraper._merge_time_window_data(drama_name, data_2y, data_30d)
        
        # 检查文件
        safe_name = drama_name.replace('/', '_').replace('\\', '_')
        file_2y = f"{scraper.result_dir}/{safe_name}_2年.json"
        file_30d = f"{scraper.result_dir}/{safe_name}_30天.json"
        
        if os.path.exists(file_2y) and os.path.exists(file_30d):
            logger.info(f"✓ {drama_name} - 文件保存成功")
        
        return result
        
    except Exception as e:
        logger.error(f"✗ {drama_name} - 出错: {e}")
        return {"success": False, "drama_name": drama_name, "error": str(e)}


def main():
    logger.info("="*60)
    logger.info("重新爬取所有32部剧的ADX数据")
    logger.info("="*60)
    
    # 加载剧目列表
    with open("dramas_config.json", "r", encoding="utf-8") as f:
        config = json.load(f)
    dramas = [d["name"] for d in config["dramas"]]
    logger.info(f"共 {len(dramas)} 部剧")
    
    # 统计
    success = 0
    failed = []
    
    try:
        with DataEyeScraper(headless=False) as scraper:
            # 登录
            logger.info("\n登录中...")
            if not scraper.login():
                logger.error("登录失败")
                return
            logger.info("✓ 登录成功\n")
            
            # 爬取每部剧
            for idx, drama in enumerate(dramas, 1):
                logger.info(f"\n进度: [{idx}/{len(dramas)}]")
                
                result = scrape_drama(scraper, drama)
                
                if result.get("success"):
                    success += 1
                    logger.info(f"✓ [{idx}/{len(dramas)}] {drama} - 成功")
                else:
                    failed.append(drama)
                    logger.warning(f"✗ [{idx}/{len(dramas)}] {drama} - 失败")
                
                # 间隔
                if idx < len(dramas):
                    time.sleep(3)
            
            # 统计
            logger.info("\n" + "="*60)
            logger.info("完成！")
            logger.info("="*60)
            logger.info(f"成功: {success}/{len(dramas)}")
            logger.info(f"失败: {len(failed)}/{len(dramas)}")
            
            if failed:
                logger.info("\n失败的剧目:")
                for d in failed:
                    logger.info(f"  - {d}")
    
    except KeyboardInterrupt:
        logger.info("\n用户中断")
    except Exception as e:
        logger.error(f"程序出错: {e}")


if __name__ == "__main__":
    main()

