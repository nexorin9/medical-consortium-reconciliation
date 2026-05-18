"""CSV exporter module for medical consortium reconciliation."""

import csv
from pathlib import Path
from typing import List

from .data_models import ReconciliationResult, DiscrepancyItem


class CSVExporter:
    """CSV导出器"""

    def export_summary(self, reconciliation_results: dict, filepath: str) -> None:
        """导出成员费用汇总表"""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)

        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow([
                "成员ID", "成员名称", "应分配金额", "实际记账金额",
                "差异金额", "差异比例", "争议等级"
            ])

            for member_id, result in reconciliation_results.items():
                writer.writerow([
                    result.member_id,
                    result.member_name,
                    f"{result.expected_total:.2f}",
                    f"{result.actual_total:.2f}",
                    f"{result.discrepancy:.2f}",
                    f"{result.discrepancy_ratio:.4f}",
                    result.dispute_level
                ])

    def export_discrepancies(self, discrepancy_list: List, filepath: str) -> None:
        """导出差异明细表"""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)

        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow([
                "成员ID", "实际记账金额", "应分配金额",
                "差异金额", "差异比例", "争议等级"
            ])

            for d in discrepancy_list:
                writer.writerow([
                    d.member_id,
                    f"{d.actual_amount:.2f}",
                    f"{d.expected_amount:.2f}",
                    f"{d.difference:.2f}",
                    f"{d.difference_ratio:.4f}",
                    d.dispute_level
                ])

    def export_appeals(self, discrepancy_list: List, filepath: str, reconciliation_engine, members: List) -> None:
        """导出申诉草稿汇总表"""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)

        from .appeal_draft import AppealDraftGenerator

        appeal_gen = AppealDraftGenerator()

        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow([
                "成员ID", "成员名称", "差异金额", "差异比例",
                "争议等级", "申诉草稿"
            ])

            member_map = {m.id: m for m in members}

            for d in discrepancy_list:
                member_name = member_map.get(d.member_id, {}).name if isinstance(member_map.get(d.member_id), object) else d.member_id
                appeal_text = appeal_gen.generate_appeal_text(d)

                writer.writerow([
                    d.member_id,
                    member_name,
                    f"{d.difference:.2f}",
                    f"{d.difference_ratio:.4f}",
                    d.dispute_level,
                    appeal_text.replace("\n", " ").replace("\r", "")
                ])