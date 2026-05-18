"""Tests for csv_exporter module."""

import csv
import os
import tempfile
from pathlib import Path

import pytest

from src.csv_exporter import CSVExporter
from src.data_models import ReconciliationResult, DiscrepancyItem


def test_export_summary(reconciliation_engine, sample_expenses):
    """Test exporting summary CSV."""
    from src.data_models import ExpenseRecord

    expenses = [ExpenseRecord(**e) for e in sample_expenses]
    results = reconciliation_engine.reconcile(expenses)

    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv", encoding="utf-8") as f:
        filepath = f.name

    try:
        exporter = CSVExporter()
        exporter.export_summary(results, filepath)

        assert Path(filepath).exists()

        with open(filepath, encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            rows = list(reader)
            assert len(rows) == 6  # header + 5 members
            assert rows[0] == ["成员ID", "成员名称", "应分配金额", "实际记账金额", "差异金额", "差异比例", "争议等级"]
    finally:
        os.unlink(filepath)


def test_export_discrepancies(reconciliation_engine, sample_expenses):
    """Test exporting discrepancies CSV."""
    from src.data_models import ExpenseRecord

    expenses = [ExpenseRecord(**e) for e in sample_expenses]
    results = reconciliation_engine.reconcile(expenses)
    discrepancies = reconciliation_engine.compute_discrepancies(results)

    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv", encoding="utf-8") as f:
        filepath = f.name

    try:
        exporter = CSVExporter()
        exporter.export_discrepancies(discrepancies, filepath)

        assert Path(filepath).exists()

        with open(filepath, encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            rows = list(reader)
            assert rows[0] == ["成员ID", "实际记账金额", "应分配金额", "差异金额", "差异比例", "争议等级"]
    finally:
        os.unlink(filepath)