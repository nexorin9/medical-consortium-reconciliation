"""CLI main entry for medical consortium reconciliation."""

import sys
from pathlib import Path

import click

from .data_loader import DataLoader, DataValidationError
from .rule_engine import RuleEngine
from .reconciliation import ReconciliationEngine
from .appeal_draft import AppealDraftGenerator
from .rich_report import RichReportGenerator
from .csv_exporter import CSVExporter
from .ascii_art import get_banner


@click.command()
@click.option(
    "--expenses",
    type=click.Path(exists=True),
    default="data/sample_expenses.json",
    help="费用数据文件路径 (JSON)"
)
@click.option(
    "--rules",
    type=click.Path(exists=True),
    default="data/rules.yaml",
    help="规则配置文件路径 (YAML)"
)
@click.option(
    "--output",
    type=click.Path(),
    default=None,
    help="输出CSV文件路径（可选）"
)
@click.option(
    "--format",
    type=click.Choice(["cli", "csv", "json"]),
    default="cli",
    help="输出格式：cli(彩色终端)、csv(导出文件)、json(结构化)"
)
@click.option(
    "--data-dir",
    type=click.Path(exists=True),
    default="data",
    help="数据目录路径"
)
@click.version_option(version="1.0.0")
def main(expenses, rules, output, format, data_dir):
    """医共体横向费用对账引擎

    读取医共体内部各成员的费用明细数据，基于规则库自动计算费用归属，
    生成横向差异台账，输出可提交医保办/卫健委的申诉材料草稿。
    """
    click.echo(get_banner())

    try:
        data_loader = DataLoader(data_dir=data_dir)

        members = data_loader.load_members()
        click.echo(f"[+] 已加载 {len(members)} 个医共体成员")

        expense_records = data_loader.load_expenses(expenses)
        click.echo(f"[+] 已加载 {len(expense_records)} 条费用记录")

        patient_flows = data_loader.load_patient_flow()
        click.echo(f"[+] 已加载 {len(patient_flows)} 条患者流向记录")

        rules_config = data_loader.load_rules(rules)
        click.echo(f"[+] 已加载 {len(rules_config.get('rules', []))} 条费用归属规则")

        data_loader.validate_data()
        click.echo("[+] 数据校验通过")

        rule_engine = RuleEngine(rules_config)
        rule_engine.set_patient_flow(patient_flows)

        reconciliation_engine = ReconciliationEngine(rule_engine, members)
        reconciliation_results = reconciliation_engine.reconcile(expense_records)

        click.echo(f"[+] 对账完成，共处理 {len(reconciliation_results)} 个成员")

        if format == "cli":
            report_generator = RichReportGenerator()
            report_generator.render_full_report(reconciliation_results)

            discrepancies = reconciliation_engine.compute_discrepancies(reconciliation_results)
            if discrepancies:
                click.echo(f"\n[!] 发现 {len(discrepancies)} 个差异项")

                appeal_gen = AppealDraftGenerator(rule_engine)
                large_disputes = [d for d in discrepancies if d.dispute_level == "large"]
                if large_disputes:
                    click.echo(f"[!] 其中 {len(large_disputes)} 个大差异项（>5%）可生成申诉草稿")

        elif format == "csv":
            exporter = CSVExporter()

            if output:
                output_path = Path(output)
            else:
                output_path = Path("reconciliation_result.csv")

            exporter.export_summary(reconciliation_results, output_path)
            click.echo(f"[+] 汇总表已导出到: {output_path}")

            discrepancies = reconciliation_engine.compute_discrepancies(reconciliation_results)
            if discrepancies:
                disc_path = output_path.parent / f"{output_path.stem}_discrepancies.csv"
                exporter.export_discrepancies(discrepancies, disc_path)
                click.echo(f"[+] 差异明细已导出到: {disc_path}")

            large_disputes = [d for d in discrepancies if d.dispute_level == "large"]
            if large_disputes:
                appeals_path = output_path.parent / f"{output_path.stem}_appeals.csv"
                exporter.export_appeals(large_disputes, appeals_path, reconciliation_engine, members)
                click.echo(f"[+] 申诉草稿已导出到: {appeals_path}")

        elif format == "json":
            import json
            result = {
                "summary": {
                    "total_members": len(reconciliation_results),
                    "total_expenses": len(expense_records),
                    "members": []
                },
                "discrepancies": []
            }

            for member_id, recon_result in reconciliation_results.items():
                result["summary"]["members"].append({
                    "member_id": member_id,
                    "member_name": recon_result.member_name,
                    "expected_total": recon_result.expected_total,
                    "actual_total": recon_result.actual_total,
                    "discrepancy": recon_result.discrepancy,
                    "discrepancy_ratio": recon_result.discrepancy_ratio,
                    "dispute_level": recon_result.dispute_level
                })

            discrepancies = reconciliation_engine.compute_discrepancies(reconciliation_results)
            for d in discrepancies:
                result["discrepancies"].append({
                    "member_id": d.member_id,
                    "expected_amount": d.expected_amount,
                    "actual_amount": d.actual_amount,
                    "difference": d.difference,
                    "difference_ratio": d.difference_ratio,
                    "dispute_level": d.dispute_level
                })

            click.echo(json.dumps(result, ensure_ascii=False, indent=2))

        if output and format != "csv":
            click.echo(f"[+] 结果已输出到: {output}")

    except DataValidationError as e:
        click.echo(f"[-] 数据校验错误: {e}", err=True)
        sys.exit(1)
    except FileNotFoundError as e:
        click.echo(f"[-] 文件不存在: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"[-] 发生错误: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()