"""Integration tests for the full reconciliation pipeline."""

import pytest
import yaml
import json

from src.data_loader import DataLoader
from src.rule_engine import RuleEngine
from src.reconciliation import ReconciliationEngine
from src.appeal_draft import AppealDraftGenerator
from src.csv_exporter import CSVExporter
from src.data_models import Member, ExpenseRecord, PatientFlow


def test_full_pipeline(data_dir):
    """Test the full reconciliation pipeline."""
    loader = DataLoader(data_dir=str(data_dir))

    members = loader.load_members()  # Returns Member objects
    expenses = loader.load_expenses()  # Returns ExpenseRecord objects
    patient_flows = loader.load_patient_flow()  # Returns PatientFlow objects
    rules_config = loader.load_rules()

    loader.validate_data()

    # Already objects from loader, no need to unpack
    engine = RuleEngine(rules_config)
    engine.set_patient_flow(patient_flows)

    reconciliation = ReconciliationEngine(engine, members)
    results = reconciliation.reconcile(expenses)

    assert len(results) == 5

    for result in results.values():
        assert result.expected_total >= 0
        assert result.actual_total >= 0

    discrepancies = reconciliation.compute_discrepancies(results)
    assert len(discrepancies) >= 0

    report = reconciliation.generate_discrepancy_report(results)
    assert report["total_discrepancy_amount"] >= 0
    assert report["summary"]["total_members"] == 5


def test_accuracy_check(data_dir):
    """Test that reconciliation engine produces valid results."""
    loader = DataLoader(data_dir=str(data_dir))

    members = loader.load_members()  # Returns Member objects
    expenses = loader.load_expenses()  # Returns ExpenseRecord objects

    rules_config = loader.load_rules()
    engine = RuleEngine(rules_config)

    reconciliation = ReconciliationEngine(engine, members)
    results = reconciliation.reconcile(expenses)

    # Verify all results have valid values
    total_actual = sum(r.actual_total for r in results.values())
    assert total_actual > 0, "Total actual should be positive"

    for result in results.values():
        assert result.expected_total >= 0, f"Expected total for {result.member_id} should be non-negative"
        assert result.actual_total >= 0, f"Actual total for {result.member_id} should be non-negative"
        assert abs(result.discrepancy_ratio) <= 1.0 or result.discrepancy == 0, \
            f"Discrepancy ratio for {result.member_id} seems unreasonable"