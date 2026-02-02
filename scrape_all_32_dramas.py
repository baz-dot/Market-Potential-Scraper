"""
批量爬取32部剧的ADX数据（包括30天和2年的数据）
从 dramas_config.json 读取剧目列表，使用 DataEye 爬虫进行数据采集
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


def load_dramas_from_config(config_file: str = "dramas_config.json"):
    """
    从配置文件加载剧目列表
    
    Args:
        config_file: 配置文件路径
        
    Returns:
        剧目列表
    """
    try:
        with open(config_file, "r", encoding="utf-8") as f:
            config = json.load(f)
        
        dramas = config.get("dramas", [])
        logger.info(f"从 {config_file} 加载了 {len(dramas)} 部剧")
        
        return dramas
    except Exception as e:
        logger.error(f"加载配置文件失败: {e}")
        return []


def scrape_all_dramas(dramas: list, headless: bool = False):
    """
    批量爬取所有剧目的数据
    
    Args:
        dramas: 剧目列表
        headless: 是否使用无头模式
    """
    logger.info("="*80)
    logger.info(f"开始批量爬取 {len(dramas)} 部剧的ADX数据")
    logger.info("="*80)
    
    # 创建结果目录
    result_dir = f"result/{datetime.now().strftime('%Y%m%d')}"
    os.makedirs(result_dir, exist_ok=True)
    
    # 统计信息
    success_count = 0
    failed_count = 0
    failed_dramas = []
    
    try:
        with DataEyeScraper(headless=headless) as scraper:
            # 登录
            logger.info("\n步骤 1: 登录 DataEye 平台")
            if not scraper.login():
                logger.error("登录失败，退出程序")
                return
            
            logger.info("✓ 登录成功")
            
            # 遍历所有剧目
            for idx, drama_info in enumerate(dramas, 1):
                drama_name = drama_info.get("name", "")
                provider = drama_info.get("provider", "")
                genre = drama_info.get("genre", "")
                
                logger.info("\n" + "="*80)
                logger.info(f"进度: [{idx}/{len(dramas)}] 正在爬取: {drama_name}")
                logger.info(f"版权方: {provider} | 题材: {genre}")
                logger.info("="*80)
                
                try:
                    # 搜索剧目数据（包括30天和2年的数据）
                    result = scraper.search_drama(drama_name)
                    
                    if result and result.get("success"):
                        success_count += 1
                        logger.info(f"✓ [{idx}/{len(dramas)}] {drama_name} - 爬取成功")
                    else:
                        failed_count += 1
                        failed_dramas.append(drama_name)
                        logger.warning(f"✗ [{idx}/{len(dramas)}] {drama_name} - 爬取失败")
                    
                    # 每爬取一部剧后休息一下，避免被封
                    if idx < len(dramas):
                        wait_time = 3
                        logger.info(f"等待 {wait_time} 秒后继续...")
                        time.sleep(wait_time)
                
                except Exception as e:
                    failed_count += 1
                    failed_dramas.append(drama_name)
                    logger.error(f"✗ [{idx}/{len(dramas)}] {drama_name} - 爬取出错: {e}")
                    continue
            
            # 输出统计信息
            logger.info("\n" + "="*80)
            logger.info("爬取完成！统计信息：")
            logger.info("="*80)
            logger.info(f"总计: {len(dramas)} 部剧")
            logger.info(f"成功: {success_count} 部")
            logger.info(f"失败: {failed_count} 部")
            
            if failed_dramas:
                logger.info("\n失败的剧目列表：")
                for drama in failed_dramas:
                    logger.info(f"  - {drama}")
            
            # 保存统计信息
            summary_file = f"{result_dir}/scrape_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            summary = {
                "total": len(dramas),
                "success": success_count,
                "failed": failed_count,
                "failed_dramas": failed_dramas,
                "timestamp": datetime.now().isoformat()
            }
            
            with open(summary_file, "w", encoding="utf-8") as f:
                json.dump(summary, f, indent=2, ensure_ascii=False)
            
            logger.info(f"\n✓ 统计信息已保存到: {summary_file}")
            logger.info(f"✓ 数据文件保存在: {result_dir}/")
    
    except KeyboardInterrupt:
        logger.info("\n用户中断程序")
    except Exception as e:
        logger.error(f"\n程序出错: {e}")
        import traceback
        traceback.print_exc()


def main():
    """主函数"""
    # 加载剧目列表
    dramas = load_dramas_from_config("dramas_config.json")
    
    if not dramas:
        logger.error("没有找到剧目数据，退出程序")
        return
    
    # 开始爬取（使用有头模式，方便调试）
    scrape_all_dramas(dramas, headless=False)


if __name__ == "__main__":
    main()

