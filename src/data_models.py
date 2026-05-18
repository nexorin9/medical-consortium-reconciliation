"""Data models for medical consortium reconciliation."""

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Member:
    """医共体成员"""
    id: str
    name: str
    type: str  # county_hospital, township_clinic, community_health_center
    level: str  # county, township, community


@dataclass
class ExpenseRecord:
    """费用记录"""
    expense_id: str
    member_id: str
    patient_id: str
    service_item: str
    amount: float
    date: str  # ISO format YYYY-MM-DD
    category: str  # examination, lab, medication, surgery, etc.


@dataclass
class PatientFlow:
    """患者流向/转诊记录"""
    patient_id: str
    from_member_id: str
    to_member_id: str
    date: str  # ISO format YYYY-MM-DD
    referral_reason: str


@dataclass
class DiscrepancyItem:
    """差异项"""
    expense_id: str
    member_id: str
    expected_amount: float
    actual_amount: float
    difference: float
    difference_ratio: float  # 差异比例
    dispute_level: str  # none, small, large


@dataclass
class ReconciliationResult:
    """对账结果"""
    member_id: str
    member_name: str
    expected_total: float
    actual_total: float
    discrepancy: float
    discrepancy_ratio: float
    dispute_level: str
    expenses: list[ExpenseRecord]
    appeals: list[str]