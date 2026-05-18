"""Tests for rule_engine module."""

import pytest

from src.rule_engine import RuleEngine, Rule
from src.data_models import ExpenseRecord, PatientFlow


def test_rule_engine_init(rules_config):
    """Test RuleEngine initialization."""
    engine = RuleEngine(rules_config)
    assert len(engine.rules) == 5
    assert engine.default_allocation is not None


def test_set_patient_flow(rule_engine, sample_patient_flow):
    """Test setting patient flow data."""
    flows = [PatientFlow(**pf) for pf in sample_patient_flow]
    rule_engine.set_patient_flow(flows)
    assert len(rule_engine.patient_flow_map) > 0


def test_match_rule_by_category(rule_engine):
    """Test rule matching by category."""
    expense = ExpenseRecord(
        expense_id="TEST001",
        member_id="county_hospital_001",
        patient_id="P001",
        service_item="CT检查",
        amount=350.0,
        date="2026-05-10",
        category="examination"
    )
    matched = rule_engine.match_rule(expense)
    assert matched is not None
    assert matched.category == "examination"


def test_match_rule_no_match(rule_engine):
    """Test rule matching when no rule matches."""
    expense = ExpenseRecord(
        expense_id="TEST002",
        member_id="county_hospital_001",
        patient_id="P999",  # Use a patient ID that doesn't exist in patient_flow
        service_item="服务",
        amount=100.0,
        date="2026-05-10",
        category="unknown_category"
    )
    matched = rule_engine.match_rule(expense)
    assert matched is None


def test_get_allocation(rule_engine):
    """Test getting allocation for an expense."""
    expense = ExpenseRecord(
        expense_id="TEST003",
        member_id="county_hospital_001",
        patient_id="P001",
        service_item="MRI检查",
        amount=800.0,
        date="2026-05-10",
        category="examination"
    )
    allocation = rule_engine.get_allocation(expense)
    assert allocation is not None
    assert isinstance(allocation, str)


def test_priority_ordering(rules_config):
    """Test that rules are sorted by priority."""
    engine = RuleEngine(rules_config)
    priorities = [r.priority for r in engine.rules]
    assert priorities == sorted(priorities, reverse=True)