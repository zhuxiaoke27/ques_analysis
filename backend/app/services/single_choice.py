"""单选题分析服务"""
import pandas as pd
from typing import Dict, List, Any


class SingleChoiceAnalyzer:
    """单选题分析器"""

    @staticmethod
    def analyze(
        data: pd.DataFrame, question_text: str, options: List[str]
    ) -> Dict[str, Any]:
        """
        分析单选题

        Args:
            data: pandas DataFrame
            question_text: 问题文本
            options: 选项列表

        Returns:
            分析结果字典
        """
        # 步骤1：数值化处理
        data[question_text] = pd.to_numeric(data[question_text], errors='coerce')

        # 步骤2：剔除空值
        valid_responses = data[question_text].dropna()
        total_responses = len(valid_responses)

        if total_responses == 0:
            # 没有有效响应
            return {
                "sample_size": 0,
                "distribution": {},
                "counts": {},
            }

        # 步骤3：统计各选项数量
        option_counts = valid_responses.value_counts().to_dict()

        # 步骤4：按选项序号排序
        sorted_counts = sorted(option_counts.items(), key=lambda x: x[0])

        # 步骤5：计算百分比并生成结果
        distribution = {}
        counts = {}

        for option_num, count in sorted_counts:
            try:
                option_index = int(option_num) - 1  # 选项序号从1开始
                if 0 <= option_index < len(options):
                    option_text = options[option_index]
                    percentage = round((count / total_responses) * 100, 2)
                    distribution[option_text] = percentage
                    counts[option_text] = int(count)
            except (ValueError, IndexError):
                # 忽略无效的选项序号
                continue

        result = {
            "sample_size": total_responses,
            "distribution": distribution,
            "counts": counts,
        }

        return result

    @staticmethod
    def analyze_detailed(
        data: pd.DataFrame, question_text: str, options: List[str]
    ) -> Dict[str, Any]:
        """
        分析单选题（详细版本，包含原始数据）

        Args:
            data: pandas DataFrame
            question_text: 问题文本
            options: 选项列表

        Returns:
            详细分析结果
        """
        basic_result = SingleChoiceAnalyzer.analyze(data, question_text, options)

        # 添加额外信息
        total_rows = len(data)
        null_count = data[question_text].isna().sum()

        detailed_result = {
            **basic_result,
            "total_rows": total_rows,
            "null_count": int(null_count),
            "valid_count": basic_result["sample_size"],
            "response_rate": round(
                (basic_result["sample_size"] / total_rows * 100), 2
            )
            if total_rows > 0
            else 0,
        }

        return detailed_result

    @staticmethod
    def format_for_report(result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        格式化为报告格式

        Args:
            result: 分析结果

        Returns:
            报告格式的数据列表
        """
        formatted = []

        distribution = result.get("distribution", {})
        counts = result.get("counts", {})

        for option_text, percentage in distribution.items():
            formatted.append(
                {
                    "text": option_text,
                    "value": counts.get(option_text, 0),
                    "percentage": f"{percentage}%",
                }
            )

        return formatted
