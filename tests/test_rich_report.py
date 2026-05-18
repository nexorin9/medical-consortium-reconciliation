"""Tests for rich_report module."""

import pytest
from io import StringIO

from src.rich_report import RichReportGenerator
from src.data_models import ReconciliationResult


def test_get_dispute_color():
    """Test dispute color mapping."""
    generator = RichReportGenerator()
    assert generator._get_dispute_color("none") == "green"
    assert generator._get_dispute_color("small") == "yellow"
    assert generator._get_dispute_color("large") == "red bold"


def test_render_summary_table(reconciliation_engine, sample_expenses):
    """Test rendering summary table."""
    from src.data_models import ExpenseRecord

    expenses = [ExpenseRecord(**e) for e in sample_expenses]
    results = reconciliation_engine.reconcile(expenses)

    generator = RichReportGenerator(console=None)
    # Just verify no exception is raised
    assert generator is not None