"""Tests for data_loader module."""

import pytest
from pathlib import Path

from src.data_loader import DataLoader, DataValidationError
from src.data_models import Member, ExpenseRecord, PatientFlow


def test_load_members(data_loader):
    """Test loading members data."""
    members = data_loader.load_members()
    assert len(members) == 5
    assert all(isinstance(m, Member) for m in members)
    assert any(m.id == "county_hospital_001" for m in members)


def test_load_expenses(data_loader):
    """Test loading expenses data."""
    expenses = data_loader.load_expenses()
    assert len(expenses) == 50
    assert all(isinstance(e, ExpenseRecord) for e in expenses)


def test_load_patient_flow(data_loader):
    """Test loading patient flow data."""
    flows = data_loader.load_patient_flow()
    assert len(flows) == 15
    assert all(isinstance(f, PatientFlow) for f in flows)


def test_load_rules(data_loader):
    """Test loading rules configuration."""
    rules = data_loader.load_rules()
    assert "rules" in rules
    assert len(rules["rules"]) == 5


def test_validate_data(data_loader):
    """Test data validation."""
    data_loader.load_members()
    data_loader.load_expenses()
    data_loader.load_patient_flow()
    data_loader.load_rules()
    assert data_loader.validate_data() is True


def test_file_not_found():
    """Test FileNotFoundError handling."""
    loader = DataLoader(data_dir="nonexistent")
    with pytest.raises(DataValidationError):
        loader.load_members()


def test_get_methods(data_loader):
    """Test getter methods."""
    members = data_loader.get_members()
    assert len(members) == 5

    expenses = data_loader.get_expenses()
    assert len(expenses) == 50

    flows = data_loader.get_patient_flow()
    assert len(flows) == 15

    rules = data_loader.get_rules()
    assert "rules" in rules