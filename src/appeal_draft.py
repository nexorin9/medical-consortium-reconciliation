"""Appeal draft generator module for medical consortium reconciliation."""

import os
from typing import Optional

from .data_models import DiscrepancyItem


class AppealDraftGenerator:
    """申诉草稿生成器"""

    def __init__(self, rule_engine=None):
        self.rule_engine = rule_engine
        self.api_key = os.environ.get("ANTHROPIC_API_KEY")

    def generate_appeal_text(self, discrepancy_item: DiscrepancyItem) -> str:
        """生成申诉说明文本"""
        if self.api_key:
            return self._generate_with_llm(discrepancy_item)
        else:
            return self._generate_template_based(discrepancy_item)

    def _generate_template_based(self, item: DiscrepancyItem) -> str:
        """基于模板生成申诉说明（无LLM时使用）"""
        dispute_level_desc = {
            "small": "小差异（1%-5%）",
            "large": "大差异（>5%）"
        }.get(item.dispute_level, "未知差异")

        template = f"""申诉说明

一、差异概况
- 成员ID：{item.member_id}
- 实际记账金额：{item.actual_amount:.2f}元
- 应分配金额：{item.expected_amount:.2f}元
- 差异金额：{item.difference:.2f}元
- 差异比例：{item.difference_ratio*100:.2f}%
- 争议等级：{dispute_level_desc}

二、差异原因分析
（此处需要人工填写具体原因）

三、佐证材料
1. 费用明细清单
2. 患者流向记录
3. 规则配置截图

四、申诉请求
恳请医保办核实上述差异原因，并按照实际服务情况进行费用调整。

五、联系人信息
联系人：___
联系电话：___
"""

        return template

    def _generate_with_llm(self, item: DiscrepancyItem) -> str:
        """使用LLM生成申诉说明（可选功能）"""
        try:
            import anthropic
        except ImportError:
            return self._generate_template_based(item)

        if not self.api_key:
            return self._generate_template_based(item)

        dispute_level_desc = {
            "small": "小差异（1%-5%）",
            "large": "大差异（>5%）"
        }.get(item.dispute_level, "未知差异")

        prompt = f"""请为以下医共体费用对账差异生成一份申诉说明草稿：

成员ID：{item.member_id}
实际记账金额：{item.actual_amount:.2f}元
应分配金额：{item.expected_amount:.2f}元
差异金额：{item.difference:.2f}元
差异比例：{item.difference_ratio*100:.2f}%
争议等级：{dispute_level_desc}

请用专业、客观的语言生成一份申诉说明，包含：
1. 差异概况
2. 差异原因分析（合理推测）
3. 佐证材料清单
4. 申诉请求

语言风格：专业、简洁，符合中国医院医保办沟通习惯
"""

        try:
            client = anthropic.Anthropic(api_key=self.api_key)
            response = client.messages.create(
                model="claude-sonnet-4-6-20250501",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text
        except Exception:
            return self._generate_template_based(item)