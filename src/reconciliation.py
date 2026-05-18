"""Reconciliation engine module for medical consortium reconciliation."""

from typing import Optional

from .data_models import (
    ExpenseRecord,
    ReconciliationResult,
    DiscrepancyItem,
)


class ReconciliationEngine:
    """对账引擎"""

    SMALL_THRESHOLD = 0.01  # 1%
    LARGE_THRESHOLD = 0.05  # 5%

    def __init__(self, rule_engine, members: list):
        self.rule_engine = rule_engine
        self.members = {m.id: m for m in members}
        self.results: dict[str, ReconciliationResult] = {}

    def reconcile(self, expenses: list[ExpenseRecord]) -> dict[str, ReconciliationResult]:
        """执行对账，返回每个成员的应分配金额和实际记账金额"""
        allocated_amounts: dict[str, float] = {}
        actual_amounts: dict[str, float] = {}

        for member_id in self.members:
            allocated_amounts[member_id] = 0.0
            actual_amounts[member_id] = 0.0

        for expense in expenses:
            actual_amounts[expense.member_id] += expense.amount

            allocated_member_id = self.rule_engine.get_allocation(expense)
            if allocated_member_id in allocated_amounts:
                allocated_amounts[allocated_member_id] += expense.amount
            else:
                allocated_amounts[allocated_member_id] = expense.amount

        self.results = {}
        for member_id in self.members:
            expected = allocated_amounts.get(member_id, 0.0)
            actual = actual_amounts.get(member_id, 0.0)
            discrepancy = actual - expected
            discrepancy_ratio = discrepancy / actual if actual > 0 else 0.0

            dispute_level = self._get_dispute_level(discrepancy_ratio)

            member_name = self.members[member_id].name if member_id in self.members else member_id

            self.results[member_id] = ReconciliationResult(
                member_id=member_id,
                member_name=member_name,
                expected_total=expected,
                actual_total=actual,
                discrepancy=discrepancy,
                discrepancy_ratio=discrepancy_ratio,
                dispute_level=dispute_level,
                expenses=[e for e in expenses if e.member_id == member_id],
                appeals=[]
            )

        return self.results

    def compute_discrepancies(self, reconciliation_result: dict[str, ReconciliationResult]) -> list[DiscrepancyItem]:
        """计算差异并标注争议等级"""
        discrepancies = []

        for member_id, result in reconciliation_result.items():
            if abs(result.discrepancy_ratio) >= self.SMALL_THRESHOLD:
                item = DiscrepancyItem(
                    expense_id="",
                    member_id=member_id,
                    expected_amount=result.expected_total,
                    actual_amount=result.actual_total,
                    difference=result.discrepancy,
                    difference_ratio=result.discrepancy_ratio,
                    dispute_level=result.dispute_level
                )
                discrepancies.append(item)

        discrepancies.sort(key=lambda x: abs(x.difference_ratio), reverse=True)
        return discrepancies

    def generate_discrepancy_report(self, reconciliation_result: dict[str, ReconciliationResult]) -> dict:
        """生成结构化差异台账"""
        discrepancies = self.compute_discrepancies(reconciliation_result)

        total_discrepancy = sum(abs(d.difference) for d in discrepancies)
        large_disputes = [d for d in discrepancies if d.dispute_level == "large"]
        small_disputes = [d for d in discrepancies if d.dispute_level == "small"]

        return {
            "total_discrepancy_amount": total_discrepancy,
            "discrepancy_count": len(discrepancies),
            "large_dispute_count": len(large_disputes),
            "small_dispute_count": len(small_disputes),
            "discrepancies": discrepancies,
            "summary": {
                "total_members": len(reconciliation_result),
                "members_with_disputes": sum(1 for r in reconciliation_result.values() if r.dispute_level != "none")
            }
        }

    def _get_dispute_level(self, ratio: float) -> str:
        """根据差异比例判断争议等级"""
        abs_ratio = abs(ratio)
        if abs_ratio < self.SMALL_THRESHOLD:
            return "none"
        elif abs_ratio < self.LARGE_THRESHOLD:
            return "small"
        else:
            return "large"