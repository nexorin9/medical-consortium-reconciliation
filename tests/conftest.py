"""Pytest configuration and shared fixtures."""

import json
import os
from pathlib import Path

import pytest

from src.data_loader import DataLoader
from src.rule_engine import RuleEngine
from src.reconciliation import ReconciliationEngine


@pytest.fixture
def data_dir():
    """Return the data directory path."""
    return Path("data")


@pytest.fixture
def sample_members():
    """Load sample members data."""
    with open("data/sample_members.json", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def sample_expenses():
    """Load sample expenses data."""
    with open("data/sample_expenses.json", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def sample_patient_flow():
    """Load sample patient flow data."""
    with open("data/sample_patient_flow.json", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def rules_config():
    """Load rules configuration."""
    import yaml
    with open("data/rules.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


@pytest.fixture
def data_loader(data_dir):
    """Create a DataLoader instance."""
    return DataLoader(data_dir=str(data_dir))


@pytest.fixture
def rule_engine(rules_config, sample_patient_flow):
    """Create a RuleEngine instance."""
    engine = RuleEngine(rules_config)
    from src.data_models import PatientFlow
    flows = [PatientFlow(**pf) for pf in sample_patient_flow]
    engine.set_patient_flow(flows)
    return engine


@pytest.fixture
def reconciliation_engine(rule_engine, sample_members):
    """Create a ReconciliationEngine instance."""
    from src.data_models import Member
    members = [Member(**m) for m in sample_members]
    return ReconciliationEngine(rule_engine, members)