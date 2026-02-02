"""
使用手动登录方式爬取32部剧的2年和30天数据
这个脚本会打开浏览器，等待你手动登录后，再开始爬取
"""

import os
import json
import time
import logging
from datetime import datetime
from playwright.sync_api import sync_playwright

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("manual_scrape.log", encoding="utf-8")
    ]
)
logger = logging.getLogger(__name__)


def main():
    """主函数"""
    logger.info("="*80)
    logger.info("批量爬取32部剧的ADX数据（2年 + 30天）- 手动登录模式")
    logger.info("="*80)
    
    # 1. 加载剧目列表
    try:
        with open("dramas_config.json", "r", encoding="utf-8") as f:
            config = json.load(f)
        dramas = config.get("dramas", [])
        logger.info(f"✓ 从配置文件加载了 {len(dramas)} 部剧")
    except Exception as e:
        logger.error(f"✗ 加载配置文件失败: {e}")
        return
    
    if not dramas:
        logger.error("✗ 没有找到剧目数据")
        return
    
    # 2. 启动浏览器
    logger.info("\n启动浏览器...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, args=["--start-maximized"])
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = context.new_page()
        
        # 3. 打开DataEye登录页面
        logger.info("打开 DataEye 登录页面...")
        page.goto("https://oversea-v2.dataeye.com/playlet/playlet-material")
        
        # 4. 等待用户手动登录
        logger.info("\n" + "="*80)
        logger.info("请在浏览器中手动登录 DataEye 平台")
        logger.info("登录成功后，请回到这里按回车键继续...")
        logger.info("="*80)
        input("\n按回车键继续...")
        
        # 5. 保存Cookie
        logger.info("\n保存登录状态...")
        cookies = context.cookies()
        with open("dataeye_cookies.json", "w", encoding="utf-8") as f:
            json.dump(cookies, f, indent=2, ensure_ascii=False)
        logger.info(f"✓ 已保存 {len(cookies)} 个 Cookie")
        
        # 6. 开始爬取
        logger.info("\n" + "="*80)
        logger.info("开始爬取数据...")
        logger.info("="*80)
        
        # 导入爬虫类
        from dataeye_scraper import DataEyeScraper
        
        # 创建爬虫实例（使用当前浏览器上下文）
        scraper = DataEyeScraper(headless=False)
        scraper.browser = browser
        scraper.page = page
        
        # 创建结果目录
        result_dir = f"result/{datetime.now().strftime('%Y%m%d')}"
        os.makedirs(result_dir, exist_ok=True)
        
        # 统计信息
        success_count = 0
        failed_count = 0
        failed_dramas = []
        all_results = []
        
        # 遍历所有剧目
        for idx, drama_info in enumerate(dramas, 1):
            drama_name = drama_info.get("name", "")
            provider = drama_info.get("provider", "")
            genre = drama_info.get("genre", "")
            
            logger.info("\n" + "="*80)
            logger.info(f"进度: [{idx}/{len(dramas)}]")
            logger.info(f"剧名: {drama_name}")
            logger.info(f"版权方: {provider}")
            logger.info(f"题材: {genre}")
            logger.info("="*80)
            
            try:
                # 使用 scrape_drama_both_windows 函数爬取
                from scrape_32_dramas_both_windows import scrape_drama_both_windows
                result = scrape_drama_both_windows(scraper, drama_name)
                all_results.append(result)
                
                if result and result.get("success"):
                    success_count += 1
                    logger.info(f"✓ [{idx}/{len(dramas)}] {drama_name} - 爬取成功")
                else:
                    failed_count += 1
                    failed_dramas.append(drama_name)
                    logger.warning(f"✗ [{idx}/{len(dramas)}] {drama_name} - 爬取失败")
                
                # 每爬取一部剧后休息
                if idx < len(dramas):
                    wait_time = 5
                    logger.info(f"\n⏳ 等待 {wait_time} 秒后继续...\n")
                    time.sleep(wait_time)
            
            except Exception as e:
                failed_count += 1
                failed_dramas.append(drama_name)
                logger.error(f"✗ [{idx}/{len(dramas)}] {drama_name} - 爬取出错: {e}")
                all_results.append({
                    "success": False,
                    "drama_name": drama_name,
                    "error": str(e)
                })
                continue
        
        # 7. 保存结果
        logger.info("\n" + "="*80)
        logger.info("保存结果...")
        logger.info("="*80)

        summary_file = f"{result_dir}/all_dramas_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(summary_file, "w", encoding="utf-8") as f:
            json.dump(all_results, f, indent=2, ensure_ascii=False)

        logger.info(f"✓ 汇总结果已保存: {summary_file}")

        # 8. 输出统计信息
        logger.info("\n" + "="*80)
        logger.info("爬取完成！统计信息：")
        logger.info("="*80)
        logger.info(f"总计: {len(dramas)} 部剧")
        logger.info(f"成功: {success_count} 部 ({success_count/len(dramas)*100:.1f}%)")
        logger.info(f"失败: {failed_count} 部 ({failed_count/len(dramas)*100:.1f}%)")

        if failed_dramas:
            logger.info("\n失败的剧目列表：")
            for i, drama in enumerate(failed_dramas, 1):
                logger.info(f"  {i}. {drama}")

        # 9. 保存统计信息
        stats_file = f"{result_dir}/scrape_statistics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        statistics = {
            "total": len(dramas),
            "success": success_count,
            "failed": failed_count,
            "success_rate": f"{success_count/len(dramas)*100:.1f}%",
            "failed_dramas": failed_dramas,
            "timestamp": datetime.now().isoformat(),
            "result_dir": result_dir
        }

        with open(stats_file, "w", encoding="utf-8") as f:
            json.dump(statistics, f, indent=2, ensure_ascii=False)

        logger.info(f"\n✓ 统计信息已保存: {stats_file}")
        logger.info(f"✓ 所有数据文件保存在: {result_dir}/")
        logger.info("\n" + "="*80)
        logger.info("🎉 全部完成！")
        logger.info("="*80)

        # 10. 关闭浏览器
        input("\n按回车键关闭浏览器...")
        browser.close()


if __name__ == "__main__":
    main()

