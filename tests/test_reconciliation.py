"""Tests for reconciliation module."""

import pytest

from src.data_models import ExpenseRecord


def test_reconcile_basic(reconciliation_engine, sample_expenses):
    """Test basic reconciliation."""
    expenses = [ExpenseRecord(**e) for e in sample_expenses[:5]]
    results = reconciliation_engine.reconcile(expenses)

    assert len(results) == 5
    assert all(r.expected_total >= 0 for r in results.values())


def test_compute_discrepancies(reconciliation_engine, sample_expenses):
    """Test computing discrepancies."""
    expenses = [ExpenseRecord(**e) for e in sample_expenses]
    reconciliation_engine.reconcile(expenses)

    results = reconciliation_engine.reconcile(expenses)
    discrepancies = reconciliation_engine.compute_discrepancies(results)

    assert isinstance(discrepancies, list)


def test_dispute_level_none(reconciliation_engine):
    """Test dispute level 'none' for small discrepancies."""
    assert reconciliation_engine._get_dispute_level(0.005) == "none"


def test_dispute_level_small(reconciliation_engine):
    """Test dispute level 'small' for 1-5% discrepancies."""
    assert reconciliation_engine._get_dispute_level(0.02) == "small"
    assert reconciliation_engine._get_dispute_level(0.04) == "small"


def test_dispute_level_large(reconciliation_engine):
    """Test dispute level 'large' for >5% discrepancies."""
    assert reconciliation_engine._get_dispute_level(0.06) == "large"
    assert reconciliation_engine._get_dispute_level(0.10) == "large"


def test_generate_discrepancy_report(reconciliation_engine, sample_expenses):
    """Test generating discrepancy report."""
    expenses = [ExpenseRecord(**e) for e in sample_expenses]
    results = reconciliation_engine.reconcile(expenses)

    report = reconciliation_engine.generate_discrepancy_report(results)

    assert "total_discrepancy_amount" in report
    assert "discrepancy_count" in report
    assert "large_dispute_count" in report
    assert "small_dispute_count" in report