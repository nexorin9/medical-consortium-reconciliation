"""Rich report generator module for medical consortium reconciliation."""

from typing import Dict, List

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.tree import Tree


class RichReportGenerator:
    """Rich彩色报告生成器"""

    def __init__(self, console=None):
        self.console = console or Console()

    def render_summary_table(self, reconciliation_results: Dict) -> None:
        """输出成员费用汇总Rich Table"""
        table = Table(title="医共体成员费用汇总", show_header=True, header_style="bold magenta")
        table.add_column("成员ID", style="cyan")
        table.add_column("成员名称", style="cyan")
        table.add_column("应分配金额", justify="right", style="green")
        table.add_column("实际记账金额", justify="right", style="yellow")
        table.add_column("差异金额", justify="right", style="red")
        table.add_column("差异比例", justify="right")
        table.add_column("争议等级", style="bold")

        for member_id, result in reconciliation_results.items():
            dispute_color = self._get_dispute_color(result.dispute_level)
            diff_sign = "+" if result.discrepancy >= 0 else ""

            table.add_row(
                result.member_id,
                result.member_name,
                f"¥{result.expected_total:,.2f}",
                f"¥{result.actual_total:,.2f}",
                f"{diff_sign}¥{result.discrepancy:,.2f}",
                f"{result.discrepancy_ratio*100:.2f}%",
                f"[{dispute_color}]{result.dispute_level}[/{dispute_color}]"
            )

        self.console.print(table)

    def render_discrepancy_top10(self, discrepancies: list) -> None:
        """输出差异TOP10列表"""
        table = Table(title="差异 TOP 10（按差异比例排序）", show_header=True, header_style="bold red")
        table.add_column("排名", justify="right", style="dim")
        table.add_column("成员ID", style="cyan")
        table.add_column("实际记账", justify="right", style="yellow")
        table.add_column("应分配", justify="right", style="green")
        table.add_column("差异", justify="right", style="red")
        table.add_column("比例", justify="right")
        table.add_column("等级", style="bold")

        sorted_disc = sorted(discrepancies, key=lambda x: abs(x.difference_ratio), reverse=True)[:10]

        for i, d in enumerate(sorted_disc, 1):
            dispute_color = self._get_dispute_color(d.dispute_level)
            diff_sign = "+" if d.difference >= 0 else ""

            table.add_row(
                str(i),
                d.member_id,
                f"¥{d.actual_amount:,.2f}",
                f"¥{d.expected_amount:,.2f}",
                f"{diff_sign}¥{d.difference:,.2f}",
                f"{d.difference_ratio*100:.2f}%",
                f"[{dispute_color}]{d.dispute_level}[/{dispute_color}]"
            )

        self.console.print(table)

    def render_trend_chart(self, reconciliation_results: dict) -> None:
        """按日期输出差异走势（简化版本）"""
        self.console.print("\n[bold]差异金额走势（按成员）[/bold]")
        for member_id, result in reconciliation_results.items():
            bar_width = int(abs(result.discrepancy) / 1000)
            if bar_width > 50:
                bar_width = 50

            if result.discrepancy >= 0:
                bar = "[green]" + "█" * bar_width + "[/green]"
            else:
                bar = "[red]" + "█" * bar_width + "[/red]"

            self.console.print(f"  {result.member_name[:15]:<15} {bar} ¥{result.discrepancy:,.2f}")

    def render_full_report(self, reconciliation_results: Dict) -> None:
        """整合所有组件输出完整报告"""
        self.console.print(Panel.fit(
            "[bold cyan]医共体横向费用对账报告[/bold cyan]\n"
            f"共 {len(reconciliation_results)} 个成员参与对账",
            border_style="cyan"
        ))

        self.console.print("\n")
        self.render_summary_table(reconciliation_results)

        dispute_results = [r for r in reconciliation_results.values() if r.dispute_level != "none"]
        if dispute_results:
            self.console.print(f"\n[bold yellow]注意：[/bold yellow] 发现 {len(dispute_results)} 个成员存在差异")

        self.console.print("\n")


    def _get_dispute_color(self, dispute_level: str) -> str:
        """获取争议等级对应的颜色"""
        colors = {
            "none": "green",
            "small": "yellow",
            "large": "red bold"
        }
        return colors.get(dispute_level, "white")