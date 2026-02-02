"""
重新爬取缺失的4部剧的2年和30天数据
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
        logging.FileHandler("scrape_missing_dramas.log", encoding="utf-8")
    ]
)
logger = logging.getLogger(__name__)

# 缺失的4部剧
MISSING_DRAMAS = [
    "国运擂台：神英复苏碾压万洲/神英纪：英灵复苏镇万洲",
    "假太监:从后宫开始权倾朝野",
    "穿成老头乐：致富九零年代/从一辆老头乐开始的致富之路",
    "高武:我能转移副作用"
]


def scrape_drama_both_windows(scraper: DataEyeScraper, drama_name: str) -> dict:
    """爬取单个剧目的2年和30天数据"""
    logger.info(f"\n{'='*80}")
    logger.info(f"开始爬取: {drama_name} (2年 + 30天数据)")
    logger.info(f"{'='*80}")
    
    try:
        # 1. 访问目标页面
        logger.info("步骤 1: 访问短剧素材页面...")
        scraper.page.goto(scraper.target_url, timeout=60000)
        time.sleep(3)
        
        # 2. 点击"海外短剧版本"
        logger.info("步骤 2: 点击海外短剧版本...")
        if not scraper._click_overseas_version():
            logger.error("✗ 点击海外短剧版本失败")
            return {"success": False, "drama_name": drama_name, "error": "无法点击海外短剧版本"}
        
        # 3. 输入搜索关键词
        logger.info("步骤 3: 输入搜索关键词...")
        if not scraper._input_search_keyword(drama_name):
            logger.error("✗ 输入搜索关键词失败")
            return {"success": False, "drama_name": drama_name, "error": "无法输入搜索关键词"}
        
        # 4. 点击搜索按钮并捕获2年数据
        logger.info("步骤 4: 点击搜索按钮并捕获2年数据...")
        data_2y = scraper._capture_api_with_action(
            drama_name, "2年",
            lambda: scraper._click_search_button(),
            enable_pagination=True
        )
        
        if not data_2y:
            logger.warning("⚠ 获取2年数据失败")
        else:
            logger.info(f"✓ 2年数据获取成功")
        
        # 5. 点击"近30天"筛选并捕获30天数据
        logger.info("步骤 5: 点击近30天筛选并捕获30天数据...")
        time.sleep(2)
        
        data_30d = scraper._capture_api_with_action(
            drama_name, "30天",
            lambda: scraper._click_time_filter_30d(),
            enable_pagination=True
        )
        
        if not data_30d:
            logger.warning("⚠ 获取30天数据失败")
        else:
            logger.info(f"✓ 30天数据获取成功")
        
        # 6. 合并数据
        logger.info("步骤 6: 合并数据...")
        result = scraper._merge_time_window_data(drama_name, data_2y, data_30d)
        
        if result.get("success"):
            logger.info(f"✓ {drama_name} 爬取完成")
        
        return result
        
    except Exception as e:
        logger.error(f"✗ 爬取 {drama_name} 时出错: {e}")
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "drama_name": drama_name,
            "error": str(e)
        }


def main():
    """主函数"""
    logger.info("="*80)
    logger.info("重新爬取缺失的4部剧的ADX数据（2年 + 30天）")
    logger.info("="*80)
    
    result_dir = "result/20260119"
    os.makedirs(result_dir, exist_ok=True)
    
    success_count = 0
    failed_count = 0
    failed_dramas = []
    all_results = []
    
    try:
        with DataEyeScraper(headless=False) as scraper:
            # 登录
            logger.info("\n步骤 1: 登录 DataEye 平台")
            if not scraper.login():
                logger.error("✗ 登录失败，退出程序")
                return
            
            logger.info("✓ 登录成功\n")
            
            # 遍历缺失的剧目
            for idx, drama_name in enumerate(MISSING_DRAMAS, 1):
                logger.info("\n" + "="*80)
                logger.info(f"进度: [{idx}/{len(MISSING_DRAMAS)}]")
                logger.info(f"剧名: {drama_name}")
                logger.info("="*80)
                
                try:
                    result = scrape_drama_both_windows(scraper, drama_name)
                    all_results.append(result)
                    
                    if result and result.get("success"):
                        success_count += 1
                        logger.info(f"✓ [{idx}/{len(MISSING_DRAMAS)}] {drama_name} - 爬取成功")
                    else:
                        failed_count += 1
                        failed_dramas.append(drama_name)
                        logger.warning(f"✗ [{idx}/{len(MISSING_DRAMAS)}] {drama_name} - 爬取失败")
                    
                    if idx < len(MISSING_DRAMAS):
                        wait_time = 5
                        logger.info(f"\n⏳ 等待 {wait_time} 秒后继续...\n")
                        time.sleep(wait_time)
                
                except Exception as e:
                    failed_count += 1
                    failed_dramas.append(drama_name)
                    logger.error(f"✗ [{idx}/{len(MISSING_DRAMAS)}] {drama_name} - 爬取出错: {e}")
                    continue
            
            # 输出统计
            logger.info("\n" + "="*80)
            logger.info("爬取完成！统计信息：")
            logger.info("="*80)
            logger.info(f"总计: {len(MISSING_DRAMAS)} 部剧")
            logger.info(f"成功: {success_count} 部")
            logger.info(f"失败: {failed_count} 部")
            
            if failed_dramas:
                logger.info("\n失败的剧目列表：")
                for drama in failed_dramas:
                    logger.info(f"  - {drama}")
    
    except KeyboardInterrupt:
        logger.info("\n⚠ 用户中断程序")
    except Exception as e:
        logger.error(f"\n✗ 程序出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

