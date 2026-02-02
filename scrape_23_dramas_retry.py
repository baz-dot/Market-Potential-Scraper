"""
重新爬取23部需要重新爬取的剧目（21部无数据 + 2部失败）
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
        logging.FileHandler("scrape_23_dramas_retry.log", encoding="utf-8")
    ]
)
logger = logging.getLogger(__name__)

# 需要重新爬取的23部剧
DRAMAS_TO_RETRY = [
    # 21部无投放数据的剧（需要重新确认）
    "假太监,太后乐疯了",
    "全息游戏我靠回溯赢到最后",
    "全民系统：我能吸收万物",
    "全球淹没我背负文明",
    "别惹肥妃她可是五核驱动",
    "哭包的真香实录",
    "囚麟百万年：我在诡异时代成帝",
    "婉心计",
    "开局手搓核聚变，道友请留步",
    "开局饕餮血统，我吞噬一切",
    "我从诡域中走来",
    "我在三界直播带货（第一季）",
    "末世，我的植物比丧尸凶",
    "武财神觉醒，我靠氪金修成仙",
    "纯A男团混进了一个omega",
    "血月之下，我掌无限吞噬",
    "让你改装汽车，竟改出越野王者",
    "重生末世我有无限卡牌",
    "重生田园：我靠灵泉制霸批发市场",
    "高武:我能转移副作用",
    "假太监:从后宫开始权倾朝野",
    # 2部文件不存在的剧
    "国运擂台：神英复苏碾压万洲/神英纪：英灵复苏镇万洲",
    "穿成老头乐：致富九零年代/从一辆老头乐开始的致富之路"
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
            # 检查是否有数据
            content_2y = data_2y.get("content", {}) if data_2y else {}
            content_30d = data_30d.get("content", {}) if data_30d else {}
            total_2y = content_2y.get("totalRecord", 0) if content_2y else 0
            total_30d = content_30d.get("totalRecord", 0) if content_30d else 0
            
            if total_2y == 0 and total_30d == 0:
                logger.info(f"💎 {drama_name} 无投放数据（蓝海机会）")
            else:
                logger.info(f"📊 {drama_name} - 2年: {total_2y}条, 30天: {total_30d}条")
        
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
    logger.info(f"重新爬取23部剧的ADX数据（2年 + 30天）")
    logger.info("="*80)
    logger.info(f"包括:")
    logger.info(f"  - 21部无投放数据的剧（重新确认）")
    logger.info(f"  - 2部文件不存在的剧")
    logger.info("="*80)
    
    result_dir = "result/20260119"
    os.makedirs(result_dir, exist_ok=True)
    
    success_count = 0
    failed_count = 0
    failed_dramas = []
    blue_ocean_dramas = []
    has_data_dramas = []
    all_results = []
    
    try:
        with DataEyeScraper(headless=False) as scraper:
            # 登录
            logger.info("\n步骤 1: 登录 DataEye 平台")
            if not scraper.login():
                logger.error("✗ 登录失败，退出程序")
                logger.error("请确保:")
                logger.error("1. Cookie有效（运行 python quick_save_cookies.py 保存新Cookie）")
                logger.error("2. 或在 .env 文件中配置账号密码")
                return
            
            logger.info("✓ 登录成功\n")
            
            # 遍历所有需要重新爬取的剧目
            for idx, drama_name in enumerate(DRAMAS_TO_RETRY, 1):
                logger.info("\n" + "="*80)
                logger.info(f"进度: [{idx}/{len(DRAMAS_TO_RETRY)}]")
                logger.info(f"剧名: {drama_name}")
                logger.info("="*80)
                
                try:
                    result = scrape_drama_both_windows(scraper, drama_name)
                    all_results.append(result)
                    
                    if result and result.get("success"):
                        success_count += 1
                        logger.info(f"✓ [{idx}/{len(DRAMAS_TO_RETRY)}] {drama_name} - 爬取成功")
                        
                        # 分类统计
                        window_2y = result.get("window_2y", {})
                        window_30d = result.get("window_30d", {})
                        total_2y = result.get("total_records_2y", 0)
                        total_30d = result.get("total_records_30d", 0)
                        
                        if total_2y == 0 and total_30d == 0:
                            blue_ocean_dramas.append(drama_name)
                        else:
                            has_data_dramas.append({
                                "name": drama_name,
                                "records_2y": total_2y,
                                "records_30d": total_30d
                            })
                    else:
                        failed_count += 1
                        failed_dramas.append(drama_name)
                        logger.warning(f"✗ [{idx}/{len(DRAMAS_TO_RETRY)}] {drama_name} - 爬取失败")
                    
                    # 每爬取一部剧后休息
                    if idx < len(DRAMAS_TO_RETRY):
                        wait_time = 5
                        logger.info(f"\n⏳ 等待 {wait_time} 秒后继续...\n")
                        time.sleep(wait_time)
                
                except Exception as e:
                    failed_count += 1
                    failed_dramas.append(drama_name)
                    logger.error(f"✗ [{idx}/{len(DRAMAS_TO_RETRY)}] {drama_name} - 爬取出错: {e}")
                    all_results.append({
                        "success": False,
                        "drama_name": drama_name,
                        "error": str(e)
                    })
                    continue

            # 输出统计
            logger.info("\n" + "="*80)
            logger.info("爬取完成！统计信息：")
            logger.info("="*80)
            logger.info(f"总计: {len(DRAMAS_TO_RETRY)} 部剧")
            logger.info(f"成功: {success_count} 部 ({success_count/len(DRAMAS_TO_RETRY)*100:.1f}%)")
            logger.info(f"失败: {failed_count} 部 ({failed_count/len(DRAMAS_TO_RETRY)*100:.1f}%)")
            logger.info(f"  - 蓝海机会（无数据）: {len(blue_ocean_dramas)} 部")
            logger.info(f"  - 有投放数据: {len(has_data_dramas)} 部")

            if blue_ocean_dramas:
                logger.info("\n💎 蓝海机会剧目（无投放数据）：")
                for i, drama in enumerate(blue_ocean_dramas, 1):
                    logger.info(f"  {i}. {drama}")

            if has_data_dramas:
                logger.info("\n📊 有投放数据的剧目：")
                for i, drama in enumerate(has_data_dramas, 1):
                    logger.info(f"  {i}. {drama['name']} - 2年: {drama['records_2y']}条, 30天: {drama['records_30d']}条")

            if failed_dramas:
                logger.info("\n❌ 仍然失败的剧目：")
                for i, drama in enumerate(failed_dramas, 1):
                    logger.info(f"  {i}. {drama}")
            else:
                logger.info("\n🎉 所有剧目都已成功爬取！")

            # 保存结果
            summary_file = os.path.join(result_dir, f"retry_23_dramas_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
            with open(summary_file, "w", encoding="utf-8") as f:
                json.dump({
                    "total": len(DRAMAS_TO_RETRY),
                    "success": success_count,
                    "failed": failed_count,
                    "blue_ocean": blue_ocean_dramas,
                    "has_data": has_data_dramas,
                    "failed_dramas": failed_dramas,
                    "all_results": all_results
                }, f, indent=2, ensure_ascii=False)

            logger.info(f"\n✓ 结果已保存: {summary_file}")
            logger.info("="*80)

    except KeyboardInterrupt:
        logger.info("\n⚠ 用户中断程序")
    except Exception as e:
        logger.error(f"\n✗ 程序出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

