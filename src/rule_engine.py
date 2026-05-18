"""Rule engine module for medical consortium reconciliation."""

from typing import Optional

from .data_models import ExpenseRecord, PatientFlow


class Rule:
    """规则对象"""

    def __init__(self, rule_data: dict):
        self.id = rule_data.get("id", "")
        self.name = rule_data.get("name", "")
        self.description = rule_data.get("description", "")
        self.category = rule_data.get("category", "general")
        self.condition = rule_data.get("condition", {})
        self.allocated_to = rule_data.get("allocated_to", "")
        self.priority = rule_data.get("priority", 0)


class RuleEngine:
    """规则引擎"""

    def __init__(self, rules_config: dict):
        self.rules = []
        self.patient_flow_map: dict[str, PatientFlow] = {}
        self.default_allocation = rules_config.get("default_allocation", {})

        for rule_data in rules_config.get("rules", []):
            self.rules.append(Rule(rule_data))

        self.rules.sort(key=lambda r: r.priority, reverse=True)

    def load_rules(self, rules_config: dict) -> None:
        """加载规则配置"""
        self.rules = []
        for rule_data in rules_config.get("rules", []):
            self.rules.append(Rule(rule_data))
        self.rules.sort(key=lambda r: r.priority, reverse=True)
        self.default_allocation = rules_config.get("default_allocation", {})

    def set_patient_flow(self, flows: list[PatientFlow]) -> None:
        """设置患者流向数据，构建查找映射"""
        self.patient_flow_map = {}
        for flow in flows:
            if flow.patient_id not in self.patient_flow_map:
                self.patient_flow_map[flow.patient_id] = []
            self.patient_flow_map[flow.patient_id].append(flow)

    def parse_rule(self, rule: Rule) -> dict:
        """解析规则条件"""
        return rule.condition

    def match_rule(self, expense_record: ExpenseRecord) -> Optional[Rule]:
        """匹配单条费用记录到规则"""
        for rule in self.rules:
            condition = rule.condition

            # Check if rule category matches expense category or is "general"
            if rule.category != "general" and rule.category != expense_record.category:
                continue

            if condition.get("type") == "category_match":
                if expense_record.category == condition.get("value"):
                    return rule

            elif condition.get("type") == "first_visit":
                patient_id = expense_record.patient_id
                if patient_id in self.patient_flow_map:
                    flows = self.patient_flow_map[patient_id]
                    if flows:
                        first_flow = min(flows, key=lambda f: f.date)
                        if first_flow.from_member_id == expense_record.member_id:
                            return rule

            elif condition.get("type") == "referral":
                patient_id = expense_record.patient_id
                if patient_id in self.patient_flow_map:
                    flows = self.patient_flow_map[patient_id]
                    for flow in flows:
                        if flow.to_member_id == expense_record.member_id:
                            return rule

        return None

    def get_allocation(self, expense_record: ExpenseRecord) -> str:
        """综合多条规则输出最终归属建议"""
        matched_rule = self.match_rule(expense_record)

        if matched_rule is None:
            return self.default_allocation.get("type", "actual_member")

        allocation_type = matched_rule.allocated_to

        if allocation_type == "ordering_unit":
            return expense_record.member_id
        elif allocation_type == "first_visit_member":
            patient_id = expense_record.patient_id
            if patient_id in self.patient_flow_map and self.patient_flow_map[patient_id]:
                first_flow = min(self.patient_flow_map[patient_id], key=lambda f: f.date)
                return first_flow.from_member_id
            return expense_record.member_id
        elif allocation_type == "receiving_unit":
            patient_id = expense_record.patient_id
            if patient_id in self.patient_flow_map and self.patient_flow_map[patient_id]:
                latest_flow = max(self.patient_flow_map[patient_id], key=lambda f: f.date)
                return latest_flow.to_member_id
            return expense_record.member_id
        elif allocation_type == "performing_unit":
            return expense_record.member_id
        else:
            return expense_record.member_id