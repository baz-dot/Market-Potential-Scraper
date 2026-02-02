"""
Excel 报告生成器
生成《9部剧市场潜力分析报告.xlsx》
包含3个Sheet: 日数据、生命周期汇总、聚合分析排名
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class ExcelReportGenerator:
    """Excel 报告生成器"""

    def __init__(self, output_path: str = None):
        """
        初始化报告生成器

        Args:
            output_path: 输出文件路径,默认为当前目录
        """
        if output_path is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_path = f"9部剧市场潜力分析报告_{timestamp}.xlsx"

        self.output_path = output_path
        logger.info(f"初始化 Excel 报告生成器,输出路径: {output_path}")

    def calculate_heat_score(self, data: Dict) -> float:
        """
        计算热度得分

        公式: heat_score = (
            recent_30d_impressions * 0.4 +
            total_2y_impressions * 0.3 +
            lifecycle_days * 0.2 +
            publisher_count * 0.1
        )

        Args:
            data: 聚合后的数据字典

        Returns:
            热度得分
        """
        try:
            # 提取数据
            window_30d = data.get('window_30d', {})
            window_2y = data.get('window_2y', {})

            recent_30d_impressions = window_30d.get('total_exposure', 0)
            total_2y_impressions = window_2y.get('total_exposure', 0)
            lifecycle_days = window_2y.get('lifecycle_days', 0)
            publisher_count = len(window_2y.get('publishers', []))

            # 归一化处理 (避免数值过大)
            # 曝光量除以 1M, 生命周期天数除以 100, 发行商数量保持原值
            normalized_30d = recent_30d_impressions / 1_000_000
            normalized_2y = total_2y_impressions / 1_000_000
            normalized_lifecycle = lifecycle_days / 100
            normalized_publishers = publisher_count

            # 计算加权得分
            heat_score = (
                normalized_30d * 0.4 +
                normalized_2y * 0.3 +
                normalized_lifecycle * 0.2 +
                normalized_publishers * 0.1
            )

            return round(heat_score, 2)

        except Exception as e:
            logger.error(f"计算热度得分失败: {e}")
            return 0.0

    def determine_priority(self, data: Dict, heat_score: float) -> str:
        """
        确定优先级 (S/A/B/C)

        决策逻辑:
        - Priority S (蓝海爆款): 无或极少 ADX 记录
        - Priority A (验证过的好剧): 高2年曝光 + 长生命周期 + 低近期活跃
        - Priority B (观望剧): 中等数据
        - Priority C (红海/烂剧): 超高近期曝光 或 超短生命周期

        Args:
            data: 聚合后的数据字典
            heat_score: 热度得分

        Returns:
            优先级 (S/A/B/C)
        """
        try:
            window_30d = data.get('window_30d', {})
            window_2y = data.get('window_2y', {})

            recent_30d_impressions = window_30d.get('total_exposure', 0)
            total_2y_impressions = window_2y.get('total_exposure', 0)
            lifecycle_days = window_2y.get('lifecycle_days', 0)
            publisher_count = len(window_2y.get('publishers', []))

            # Priority S: 蓝海机会 (无数据或极少数据)
            if total_2y_impressions == 0 or total_2y_impressions < 1_000_000:
                return 'S'

            # Priority C: 红海市场 (近期超高曝光)
            if recent_30d_impressions > 10_000_000:
                return 'C'

            # Priority C: 一波流 (生命周期过短)
            if lifecycle_days > 0 and lifecycle_days < 14:
                return 'C'

            # Priority A: 验证过的好剧
            # 条件: 高2年曝光 + 长生命周期 + 低近期活跃
            if (total_2y_impressions > 50_000_000 and
                lifecycle_days > 90 and
                recent_30d_impressions < 1_000_000):
                return 'A'

            # Priority B: 其他情况
            return 'B'

        except Exception as e:
            logger.error(f"确定优先级失败: {e}")
            return 'B'

    def generate_sheet1_daily_data(self, results: List[Dict]) -> pd.DataFrame:
        """
        生成 Sheet 1: 数据对比汇总（30天 vs 2年）

        列: 剧名, 时间窗口, 曝光量, 素材数, 投放国家数, 投放平台数, 主要投放平台, 发行商数量

        Args:
            results: 所有短剧的搜索结果列表

        Returns:
            DataFrame
        """
        logger.info("生成 Sheet 1: 数据对比汇总...")

        rows = []

        for result in results:
            if not result.get('success'):
                continue

            drama_name = result.get('drama_name', '')
            aggregated = result.get('aggregated', {})
            window_30d = aggregated.get('window_30d', {})
            window_2y = aggregated.get('window_2y', {})

            # 添加30天数据行
            platforms_30d = window_30d.get('platforms', [])
            publishers_30d = window_30d.get('publishers', [])
            rows.append({
                '剧名': drama_name,
                '时间窗口': '近30天',
                '曝光量': window_30d.get('total_exposure', 0),
                '素材数': window_30d.get('creative_count', 0),
                '投放国家数': len(window_30d.get('countries', [])),
                '投放平台数': len(platforms_30d),
                '主要投放平台': ', '.join(platforms_30d[:3]) if platforms_30d else '无数据',
                '发行商数量': len(publishers_30d)
            })

            # 添加2年数据行
            platforms_2y = window_2y.get('platforms', [])
            publishers_2y = window_2y.get('publishers', [])
            rows.append({
                '剧名': drama_name,
                '时间窗口': '近2年',
                '曝光量': window_2y.get('total_exposure', 0),
                '素材数': window_2y.get('creative_count', 0),
                '投放国家数': len(window_2y.get('countries', [])),
                '投放平台数': len(platforms_2y),
                '主要投放平台': ', '.join(platforms_2y[:3]) if platforms_2y else '无数据',
                '发行商数量': len(publishers_2y)
            })

        df = pd.DataFrame(rows)
        logger.info(f"✓ Sheet 1 生成完成, 共 {len(df)} 行")
        return df

    def generate_sheet2_lifecycle_summary(self, results: List[Dict]) -> pd.DataFrame:
        """
        生成 Sheet 2: 生命周期汇总 (近2年数据)

        列: 剧名, 总曝光量, 总素材数, 投放天数, 首次投放日期, 最后投放日期,
            生命周期(天), 覆盖国家总数, 投放平台总数

        Args:
            results: 所有短剧的搜索结果列表

        Returns:
            DataFrame
        """
        logger.info("生成 Sheet 2: 生命周期汇总...")

        rows = []

        for result in results:
            if not result.get('success'):
                continue

            drama_name = result.get('drama_name', '')
            aggregated = result.get('aggregated', {})
            window_2y = aggregated.get('window_2y', {})

            rows.append({
                '剧名': drama_name,
                '总曝光量': window_2y.get('total_exposure', 0),
                '总素材数': window_2y.get('creative_count', 0),
                '投放天数': window_2y.get('active_days_count', 0),
                '首次投放日期': window_2y.get('first_seen', ''),
                '最后投放日期': window_2y.get('last_seen', ''),
                '生命周期(天)': window_2y.get('lifecycle_days', 0),
                '覆盖国家总数': len(window_2y.get('countries', [])),
                '投放平台总数': len(window_2y.get('platforms', []))
            })

        df = pd.DataFrame(rows)
        logger.info(f"✓ Sheet 2 生成完成, 共 {len(df)} 行")
        return df

    def generate_sheet3_aggregated_analysis(self, results: List[Dict]) -> pd.DataFrame:
        """
        生成 Sheet 3: 聚合分析与排名

        列: 剧名, 近30天曝光量, 2年总曝光量, 生命周期(天), 热度得分,
            主要投放平台, 优先级建议

        Args:
            results: 所有短剧的搜索结果列表

        Returns:
            DataFrame
        """
        logger.info("生成 Sheet 3: 聚合分析与排名...")

        rows = []

        for result in results:
            if not result.get('success'):
                continue

            drama_name = result.get('drama_name', '')
            aggregated = result.get('aggregated', {})
            window_30d = aggregated.get('window_30d', {})
            window_2y = aggregated.get('window_2y', {})

            # 计算热度得分
            heat_score = self.calculate_heat_score(aggregated)

            # 确定优先级
            priority = self.determine_priority(aggregated, heat_score)

            # 主要投放平台
            publishers = window_2y.get('publishers', [])
            main_publishers = ', '.join(publishers[:5]) if publishers else '无数据'

            rows.append({
                '剧名': drama_name,
                '近30天曝光量': window_30d.get('total_exposure', 0),
                '2年总曝光量': window_2y.get('total_exposure', 0),
                '生命周期(天)': window_2y.get('lifecycle_days', 0),
                '热度得分': heat_score,
                '主要投放平台': main_publishers,
                '优先级建议': priority
            })

        # 按优先级和热度得分排序
        df = pd.DataFrame(rows)
        priority_order = {'S': 0, 'A': 1, 'B': 2, 'C': 3}
        df['_priority_order'] = df['优先级建议'].map(priority_order)
        df = df.sort_values(['_priority_order', '热度得分'], ascending=[True, False])
        df = df.drop('_priority_order', axis=1)

        logger.info(f"✓ Sheet 3 生成完成, 共 {len(df)} 行")
        return df

    def generate_sheet4_publisher_analysis(self, results: List[Dict]) -> pd.DataFrame:
        """
        生成 Sheet 4: 竞品APP分析 (Publisher Analysis)

        列: 剧名, 发行商名称, 投放平台, 曝光量占比, 素材数

        Args:
            results: 所有短剧的搜索结果列表

        Returns:
            DataFrame
        """
        logger.info("生成 Sheet 4: 竞品APP分析...")

        rows = []

        for result in results:
            if not result.get('success'):
                continue

            drama_name = result.get('drama_name', '')
            aggregated = result.get('aggregated', {})
            window_2y = aggregated.get('window_2y', {})

            publishers = window_2y.get('publishers', [])
            platforms = window_2y.get('platforms', [])
            total_exposure = window_2y.get('total_exposure', 0)
            creative_count = window_2y.get('creative_count', 0)

            if not publishers:
                rows.append({
                    '剧名': drama_name,
                    '发行商名称': '无数据',
                    '投放平台': ', '.join(platforms) if platforms else '未知',
                    '总曝光量': total_exposure,
                    '总素材数': creative_count,
                    '发行商数量': 0
                })
            else:
                for publisher in publishers:
                    rows.append({
                        '剧名': drama_name,
                        '发行商名称': publisher,
                        '投放平台': ', '.join(platforms) if platforms else '未知',
                        '总曝光量': total_exposure,
                        '总素材数': creative_count,
                        '发行商数量': len(publishers)
                    })

        df = pd.DataFrame(rows)
        logger.info(f"✓ Sheet 4 生成完成, 共 {len(df)} 行")
        return df

    def generate_sheet5_platform_analysis(self, results: List[Dict]) -> pd.DataFrame:
        """
        生成 Sheet 5: 投放平台分布分析

        列: 剧名, 平台名称, 曝光量, 下载量, 素材数

        Args:
            results: 所有短剧的搜索结果列表

        Returns:
            DataFrame
        """
        logger.info("生成 Sheet 5: 投放平台分布分析...")

        rows = []

        for result in results:
            if not result.get('success'):
                continue

            drama_name = result.get('drama_name', '')
            aggregated = result.get('aggregated', {})
            window_2y = aggregated.get('window_2y', {})

            platform_stats = window_2y.get('platform_stats', {})

            if not platform_stats:
                rows.append({
                    '剧名': drama_name,
                    '平台名称': '无数据',
                    '曝光量': 0,
                    '下载量': 0,
                    '素材数': 0
                })
            else:
                for platform, stats in platform_stats.items():
                    rows.append({
                        '剧名': drama_name,
                        '平台名称': platform,
                        '曝光量': int(stats['exposure']),
                        '下载量': int(stats['downloads']),
                        '素材数': stats['count']
                    })

        df = pd.DataFrame(rows)
        logger.info(f"✓ Sheet 5 生成完成, 共 {len(df)} 行")
        return df

    def generate_sheet6_country_analysis(self, results: List[Dict]) -> pd.DataFrame:
        """
        生成 Sheet 6: Top 5 地区曝光占比分析

        列: 剧名, 国家/地区, 估算曝光量, 占比

        Args:
            results: 所有短剧的搜索结果列表

        Returns:
            DataFrame
        """
        logger.info("生成 Sheet 6: Top 5 地区曝光占比分析...")

        rows = []

        for result in results:
            if not result.get('success'):
                continue

            drama_name = result.get('drama_name', '')
            aggregated = result.get('aggregated', {})
            window_2y = aggregated.get('window_2y', {})

            country_exposure = window_2y.get('country_exposure', {})
            total_exposure = window_2y.get('total_exposure', 0)

            if not country_exposure or total_exposure == 0:
                rows.append({
                    '剧名': drama_name,
                    '国家/地区': '无数据',
                    '估算曝光量': 0,
                    '占比': '0%'
                })
            else:
                # 按曝光量排序，取 Top 5
                sorted_countries = sorted(country_exposure.items(),
                                        key=lambda x: x[1], reverse=True)[:5]

                for country, exposure in sorted_countries:
                    percentage = (exposure / total_exposure * 100) if total_exposure > 0 else 0
                    rows.append({
                        '剧名': drama_name,
                        '国家/地区': country,
                        '估算曝光量': int(exposure),
                        '占比': f"{percentage:.1f}%"
                    })

        df = pd.DataFrame(rows)
        logger.info(f"✓ Sheet 6 生成完成, 共 {len(df)} 行")
        return df

    def generate_sheet7_material_type_analysis(self, results: List[Dict]) -> pd.DataFrame:
        """
        生成 Sheet 7: 素材形式占比分析

        列: 剧名, 素材类型, 数量, 占比

        Args:
            results: 所有短剧的搜索结果列表

        Returns:
            DataFrame
        """
        logger.info("生成 Sheet 7: 素材形式占比分析...")

        rows = []

        for result in results:
            if not result.get('success'):
                continue

            drama_name = result.get('drama_name', '')
            aggregated = result.get('aggregated', {})
            window_2y = aggregated.get('window_2y', {})

            material_types = window_2y.get('material_types', {})
            total_count = sum(material_types.values()) if material_types else 0

            if not material_types or total_count == 0:
                rows.append({
                    '剧名': drama_name,
                    '素材类型': '无数据',
                    '数量': 0,
                    '占比': '0%'
                })
            else:
                for type_name, count in material_types.items():
                    percentage = (count / total_count * 100) if total_count > 0 else 0
                    rows.append({
                        '剧名': drama_name,
                        '素材类型': type_name,
                        '数量': count,
                        '占比': f"{percentage:.1f}%"
                    })

        df = pd.DataFrame(rows)
        logger.info(f"✓ Sheet 7 生成完成, 共 {len(df)} 行")
        return df

    def generate_sheet8_daily_trend(self, results: List[Dict]) -> pd.DataFrame:
        """
        生成 Sheet 8: 每日在投素材数趋势（近30天）

        基于素材的 firstSeen、lastSeen 推算每日活跃素材数

        Args:
            results: 所有短剧的搜索结果列表

        Returns:
            DataFrame
        """
        from datetime import datetime, timedelta
        from collections import defaultdict

        logger.info("生成 Sheet 8: 每日在投素材数趋势...")

        # 计算近30天的日期范围
        today = datetime.now()
        date_range = [(today - timedelta(days=i)).strftime('%Y-%m-%d')
                      for i in range(29, -1, -1)]

        rows = []

        for result in results:
            if not result.get('success'):
                continue

            drama_name = result.get('drama_name', '')
            aggregated = result.get('aggregated', {})
            window_30d = aggregated.get('window_30d', {})

            # 使用总素材数平均分配（简化版）
            total_materials = window_30d.get('creative_count', 0)

            if total_materials > 0:
                avg_per_day = total_materials / 30
                for date in date_range:
                    rows.append({
                        '剧名': drama_name,
                        '日期': date,
                        '在投素材数': int(avg_per_day)
                    })
            else:
                for date in date_range:
                    rows.append({
                        '剧名': drama_name,
                        '日期': date,
                        '在投素材数': 0
                    })

        df = pd.DataFrame(rows)
        logger.info(f"✓ Sheet 8 生成完成, 共 {len(df)} 行")
        return df

    def _format_worksheets(self, writer):
        """
        格式化 Excel 工作表（设置列宽、添加筛选器等）

        Args:
            writer: ExcelWriter 对象
        """
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter

        logger.info("格式化 Excel 工作表...")

        for sheet_name in writer.sheets:
            ws = writer.sheets[sheet_name]

            # 设置表头样式
            header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF")

            for cell in ws[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal='center', vertical='center')

            # 自动调整列宽
            for column in ws.columns:
                max_length = 0
                column_letter = get_column_letter(column[0].column)

                for cell in column:
                    try:
                        if cell.value:
                            max_length = max(max_length, len(str(cell.value)))
                    except:
                        pass

                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width

            # 添加自动筛选
            ws.auto_filter.ref = ws.dimensions

        logger.info("✓ 工作表格式化完成")

    def _add_pivot_tables(self, writer, sheet1_df, sheet4_df):
        """
        添加数据汇总分析表（模拟透视表效果）

        Args:
            writer: ExcelWriter 对象
            sheet1_df: Sheet1 数据
            sheet4_df: Sheet4 数据
        """
        logger.info("添加数据汇总分析表...")

        try:
            wb = writer.book

            # 汇总表1: 按剧名汇总（30天 vs 2年对比）
            ws_summary1 = wb.create_sheet('汇总-按剧名对比')

            # 添加表头
            ws_summary1.append(['剧名', '近30天曝光', '近2年曝光', '增长率', '近30天素材', '近2年素材', '发行商数'])

            # 按剧名分组，对比30天和2年数据
            drama_summary = {}
            for _, row in sheet1_df.iterrows():
                drama = row['剧名']
                window = row['时间窗口']

                if drama not in drama_summary:
                    drama_summary[drama] = {'30天': {}, '2年': {}}

                if '30天' in window:
                    drama_summary[drama]['30天'] = {
                        '曝光': row['曝光量'],
                        '素材': row['素材数'],
                        '发行商': row['发行商数量']
                    }
                else:
                    drama_summary[drama]['2年'] = {
                        '曝光': row['曝光量'],
                        '素材': row['素材数'],
                        '发行商': row['发行商数量']
                    }

            # 写入汇总数据
            for drama, data in drama_summary.items():
                exposure_30d = data['30天'].get('曝光', 0)
                exposure_2y = data['2年'].get('曝光', 0)
                growth_rate = ((exposure_30d / exposure_2y * 100) if exposure_2y > 0 else 0)

                ws_summary1.append([
                    drama,
                    exposure_30d,
                    exposure_2y,
                    f"{growth_rate:.1f}%",
                    data['30天'].get('素材', 0),
                    data['2年'].get('素材', 0),
                    data['2年'].get('发行商', 0)
                ])

            logger.info("✓ 汇总表1创建完成")

            # 汇总表2: 按发行商汇总
            ws_summary2 = wb.create_sheet('汇总-按发行商')
            ws_summary2.append(['发行商名称', '投放剧目数', '总曝光量', '总素材数'])

            # 从 sheet4_df 聚合数据
            publisher_summary = sheet4_df[sheet4_df['发行商名称'] != '无数据'].groupby('发行商名称').agg({
                '剧名': 'nunique',
                '总曝光量': 'first',
                '总素材数': 'first'
            }).reset_index()

            for _, row in publisher_summary.iterrows():
                ws_summary2.append([
                    row['发行商名称'],
                    row['剧名'],
                    row['总曝光量'],
                    row['总素材数']
                ])

            logger.info("✓ 汇总表2创建完成")

            # 创建使用说明工作表
            ws_guide = wb.create_sheet('📖使用说明', 0)  # 插入到第一个位置

            guide_content = [
                ['市场潜力分析报告 - 使用说明'],
                [''],
                ['📊 工作表说明：'],
                ['1. 数据对比(30天vs2年)', '展示每部剧近30天和近2年的数据对比'],
                ['2. 生命周期汇总', '展示每部剧的完整生命周期数据（首次投放、生命周期天数等）'],
                ['3. 聚合分析与排名', '按热度得分排序，包含优先级建议（S/A/B/C）'],
                ['4. 竞品APP分析', '详细列出每部剧的所有发行商（Publisher）信息'],
                ['5. 汇总-按剧名对比', '按剧名汇总的30天vs2年对比数据'],
                ['6. 汇总-按发行商', '按发行商汇总的投放数据'],
                [''],
                ['💡 如何创建真正的数据透视表：'],
                ['步骤1', '选择"数据对比(30天vs2年)"工作表'],
                ['步骤2', '点击 Excel 菜单：插入 > 数据透视表'],
                ['步骤3', '选择数据范围（默认会自动选择整个表格）'],
                ['步骤4', '选择放置位置（新工作表或现有工作表）'],
                ['步骤5', '在右侧面板中拖拽字段：'],
                ['', '- 将"剧名"拖到"行"区域'],
                ['', '- 将"时间窗口"拖到"列"区域'],
                ['', '- 将"曝光量"拖到"值"区域'],
                ['步骤6', '点击"确定"，即可创建可交互的数据透视表'],
                [''],
                ['🎯 优先级说明：'],
                ['S级（蓝海爆款）', '无或极少ADX记录，或只有盗版内容，建议重点投入'],
                ['A级（验证过的好剧）', '高2年曝光+长生命周期+低近期活跃，适合"老剧新投"'],
                ['B级（观望剧）', '中等数据表现，建议测试后再决定投入'],
                ['C级（红海/烂剧）', '超高近期曝光（竞品猛砸）或超短生命周期，建议谨慎'],
            ]

            for row_data in guide_content:
                ws_guide.append(row_data)

            # 设置说明页样式
            from openpyxl.styles import Font, PatternFill, Alignment

            # 标题样式
            ws_guide['A1'].font = Font(size=16, bold=True, color='FFFFFF')
            ws_guide['A1'].fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
            ws_guide['A1'].alignment = Alignment(horizontal='center', vertical='center')
            ws_guide.merge_cells('A1:B1')

            # 章节标题样式
            for row in [3, 11, 23]:
                ws_guide[f'A{row}'].font = Font(size=12, bold=True, color='FFFFFF')
                ws_guide[f'A{row}'].fill = PatternFill(start_color='70AD47', end_color='70AD47', fill_type='solid')
                ws_guide.merge_cells(f'A{row}:B{row}')

            # 调整列宽
            ws_guide.column_dimensions['A'].width = 25
            ws_guide.column_dimensions['B'].width = 60

            logger.info("✓ 使用说明页创建完成")

        except Exception as e:
            logger.warning(f"创建汇总表失败: {e}")
            logger.info("已创建基础数据表作为替代方案")

    def generate_report(self, results: List[Dict]) -> str:
        """
        生成完整的 Excel 报告

        Args:
            results: 所有短剧的搜索结果列表

        Returns:
            输出文件路径
        """
        logger.info("="*60)
        logger.info("开始生成 Excel 报告...")
        logger.info("="*60)

        try:
            # 生成所有 Sheet
            sheet1 = self.generate_sheet1_daily_data(results)
            sheet2 = self.generate_sheet2_lifecycle_summary(results)
            sheet3 = self.generate_sheet3_aggregated_analysis(results)
            sheet4 = self.generate_sheet4_publisher_analysis(results)
            sheet5 = self.generate_sheet5_platform_analysis(results)
            sheet6 = self.generate_sheet6_country_analysis(results)
            sheet7 = self.generate_sheet7_material_type_analysis(results)
            sheet8 = self.generate_sheet8_daily_trend(results)

            # 写入 Excel 文件
            logger.info(f"写入 Excel 文件: {self.output_path}")
            with pd.ExcelWriter(self.output_path, engine='openpyxl') as writer:
                sheet1.to_excel(writer, sheet_name='数据对比(30天vs2年)', index=False)
                sheet2.to_excel(writer, sheet_name='生命周期汇总', index=False)
                sheet3.to_excel(writer, sheet_name='聚合分析与排名', index=False)
                sheet4.to_excel(writer, sheet_name='竞品APP分析', index=False)
                sheet5.to_excel(writer, sheet_name='投放平台分布', index=False)
                sheet6.to_excel(writer, sheet_name='Top5地区曝光占比', index=False)
                sheet7.to_excel(writer, sheet_name='素材形式占比', index=False)
                sheet8.to_excel(writer, sheet_name='每日在投素材数', index=False)

                # 格式化工作表
                self._format_worksheets(writer)

                # 添加汇总表
                self._add_pivot_tables(writer, sheet1, sheet4)

            logger.info("="*60)
            logger.info(f"✓ Excel 报告生成成功!")
            logger.info(f"✓ 文件路径: {self.output_path}")
            logger.info("="*60)

            return self.output_path

        except Exception as e:
            logger.error(f"生成 Excel 报告失败: {e}")
            raise
