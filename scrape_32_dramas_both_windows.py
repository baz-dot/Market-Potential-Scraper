"""
批量爬取32部剧的ADX数据（同时获取2年和30天数据）
从 dramas_config.json 读取剧目列表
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
        logging.FileHandler("scrape_32_dramas_both.log", encoding="utf-8")
    ]
)
logger = logging.getLogger(__name__)


def scrape_drama_both_windows(scraper: DataEyeScraper, drama_name: str) -> dict:
    """
    爬取单个剧目的2年和30天数据
    
    Args:
        scraper: DataEyeScraper 实例
        drama_name: 短剧名称
        
    Returns:
        包含2年和30天数据的字典
    """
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
        
        # 4. 点击搜索按钮并捕获2年数据（默认）
        logger.info("步骤 4: 点击搜索按钮并捕获2年数据...")
        data_2y = scraper._capture_api_with_action(
            drama_name, "2年",
            lambda: scraper._click_search_button(),
            enable_pagination=True  # 启用自动翻页
        )
        
        if not data_2y:
            logger.warning("⚠ 获取2年数据失败")
        else:
            logger.info(f"✓ 2年数据获取成功")
        
        # 5. 点击"近30天"筛选并捕获30天数据
        logger.info("步骤 5: 点击近30天筛选并捕获30天数据...")
        time.sleep(2)  # 等待页面稳定
        
        data_30d = scraper._capture_api_with_action(
            drama_name, "30天",
            lambda: scraper._click_time_filter_30d(),
            enable_pagination=True  # 启用自动翻页
        )
        
        if not data_30d:
            logger.warning("⚠ 获取30天数据失败")
        else:
            logger.info(f"✓ 30天数据获取成功")
        
        # 6. 合并两个时间窗口的数据
        logger.info("步骤 6: 合并数据...")
        result = scraper._merge_time_window_data(drama_name, data_2y, data_30d)
        
        if result.get("success"):
            logger.info(f"✓ {drama_name} 爬取完成")
            logger.info(f"  - 2年数据: {result.get('total_records_2y', 0)} 条记录")
            logger.info(f"  - 30天数据: {result.get('total_records_30d', 0)} 条记录")
        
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
    logger.info("批量爬取32部剧的ADX数据（2年 + 30天）")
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
    
    # 2. 创建结果目录
    result_dir = f"result/{datetime.now().strftime('%Y%m%d')}"
    os.makedirs(result_dir, exist_ok=True)
    
    # 3. 统计信息
    success_count = 0
    failed_count = 0
    failed_dramas = []
    all_results = []

    # 4. 开始爬取
    try:
        with DataEyeScraper(headless=False) as scraper:
            # 登录
            logger.info("\n步骤 1: 登录 DataEye 平台")
            if not scraper.login():
                logger.error("✗ 登录失败，退出程序")
                return

            logger.info("✓ 登录成功\n")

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
                    # 爬取该剧的2年和30天数据
                    result = scrape_drama_both_windows(scraper, drama_name)
                    all_results.append(result)

                    if result and result.get("success"):
                        success_count += 1
                        logger.info(f"✓ [{idx}/{len(dramas)}] {drama_name} - 爬取成功")
                    else:
                        failed_count += 1
                        failed_dramas.append(drama_name)
                        logger.warning(f"✗ [{idx}/{len(dramas)}] {drama_name} - 爬取失败")

                    # 每爬取一部剧后休息，避免被封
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

            # 5. 保存汇总结果
            logger.info("\n" + "="*80)
            logger.info("保存汇总结果...")
            logger.info("="*80)

            summary_file = f"{result_dir}/all_dramas_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(summary_file, "w", encoding="utf-8") as f:
                json.dump(all_results, f, indent=2, ensure_ascii=False)

            logger.info(f"✓ 汇总结果已保存: {summary_file}")

            # 6. 输出统计信息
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

            # 7. 保存统计信息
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

    except KeyboardInterrupt:
        logger.info("\n⚠ 用户中断程序")
    except Exception as e:
        logger.error(f"\n✗ 程序出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

