"""Data loader module for medical consortium reconciliation."""

import json
from pathlib import Path
from typing import Optional

import yaml

from .data_models import Member, ExpenseRecord, PatientFlow


class DataValidationError(Exception):
    """数据校验异常"""
    pass


class DataLoader:
    """数据加载器"""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self._members: Optional[list[Member]] = None
        self._expenses: Optional[list[ExpenseRecord]] = None
        self._patient_flow: Optional[list[PatientFlow]] = None
        self._rules: Optional[dict] = None

    def load_members(self, filepath: Optional[str] = None) -> list[Member]:
        """加载医共体成员数据"""
        if filepath is None:
            filepath = self.data_dir / "sample_members.json"
        else:
            filepath = Path(filepath)

        try:
            with open(filepath, encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            raise DataValidationError(f"文件不存在: {filepath}")
        except json.JSONDecodeError as e:
            raise DataValidationError(f"JSON格式错误: {e}")

        members = []
        for item in data:
            required_fields = ["id", "name", "type", "level"]
            for field in required_fields:
                if field not in item:
                    raise DataValidationError(f"成员数据缺少必填字段: {field}")

            members.append(Member(
                id=item["id"],
                name=item["name"],
                type=item["type"],
                level=item["level"]
            ))

        self._members = members
        return members

    def load_expenses(self, filepath: Optional[str] = None) -> list[ExpenseRecord]:
        """加载费用明细数据"""
        if filepath is None:
            filepath = self.data_dir / "sample_expenses.json"
        else:
            filepath = Path(filepath)

        try:
            with open(filepath, encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            raise DataValidationError(f"文件不存在: {filepath}")
        except json.JSONDecodeError as e:
            raise DataValidationError(f"JSON格式错误: {e}")

        expenses = []
        for item in data:
            required_fields = ["expense_id", "member_id", "patient_id", "service_item", "amount", "date", "category"]
            for field in required_fields:
                if field not in item:
                    raise DataValidationError(f"费用记录缺少必填字段: {field}")

            expenses.append(ExpenseRecord(
                expense_id=item["expense_id"],
                member_id=item["member_id"],
                patient_id=item["patient_id"],
                service_item=item["service_item"],
                amount=float(item["amount"]),
                date=item["date"],
                category=item["category"]
            ))

        self._expenses = expenses
        return expenses

    def load_patient_flow(self, filepath: Optional[str] = None) -> list[PatientFlow]:
        """加载患者流向数据"""
        if filepath is None:
            filepath = self.data_dir / "sample_patient_flow.json"
        else:
            filepath = Path(filepath)

        try:
            with open(filepath, encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            raise DataValidationError(f"文件不存在: {filepath}")
        except json.JSONDecodeError as e:
            raise DataValidationError(f"JSON格式错误: {e}")

        flows = []
        for item in data:
            required_fields = ["patient_id", "from_member_id", "to_member_id", "date", "referral_reason"]
            for field in required_fields:
                if field not in item:
                    raise DataValidationError(f"患者流向记录缺少必填字段: {field}")

            flows.append(PatientFlow(
                patient_id=item["patient_id"],
                from_member_id=item["from_member_id"],
                to_member_id=item["to_member_id"],
                date=item["date"],
                referral_reason=item["referral_reason"]
            ))

        self._patient_flow = flows
        return flows

    def load_rules(self, filepath: Optional[str] = None) -> dict:
        """加载规则配置"""
        if filepath is None:
            filepath = self.data_dir / "rules.yaml"
        else:
            filepath = Path(filepath)

        try:
            with open(filepath, encoding="utf-8") as f:
                data = yaml.safe_load(f)
        except FileNotFoundError:
            raise DataValidationError(f"文件不存在: {filepath}")
        except yaml.YAMLError as e:
            raise DataValidationError(f"YAML格式错误: {e}")

        if "rules" not in data:
            raise DataValidationError("规则配置缺少 'rules' 字段")

        self._rules = data
        return data

    def validate_data(self) -> bool:
        """校验数据完整性"""
        if self._members is None:
            raise DataValidationError("成员数据未加载，请先调用 load_members()")
        if self._expenses is None:
            raise DataValidationError("费用数据未加载，请先调用 load_expenses()")
        if self._patient_flow is None:
            raise DataValidationError("患者流向数据未加载，请先调用 load_patient_flow()")
        if self._rules is None:
            raise DataValidationError("规则配置未加载，请先调用 load_rules()")

        member_ids = {m.id for m in self._members}

        for expense in self._expenses:
            if expense.member_id not in member_ids:
                raise DataValidationError(f"费用记录中存在未知的成员ID: {expense.member_id}")

        for flow in self._patient_flow:
            if flow.from_member_id not in member_ids:
                raise DataValidationError(f"患者流向记录中存在未知的来源成员ID: {flow.from_member_id}")
            if flow.to_member_id not in member_ids:
                raise DataValidationError(f"患者流向记录中存在未知的目标成员ID: {flow.to_member_id}")

        return True

    def get_members(self) -> list[Member]:
        """获取成员列表"""
        if self._members is None:
            return self.load_members()
        return self._members

    def get_expenses(self) -> list[ExpenseRecord]:
        """获取费用列表"""
        if self._expenses is None:
            return self.load_expenses()
        return self._expenses

    def get_patient_flow(self) -> list[PatientFlow]:
        """获取患者流向列表"""
        if self._patient_flow is None:
            return self.load_patient_flow()
        return self._patient_flow

    def get_rules(self) -> dict:
        """获取规则配置"""
        if self._rules is None:
            return self.load_rules()
        return self._rules