"""多选题分析服务"""
import pandas as pd
from typing import Dict, List, Any


class MultipleChoiceAnalyzer:
    """多选题分析器"""

    @staticmethod
    def analyze(
        data: pd.DataFrame, question_text: str, options: List[str]
    ) -> Dict[str, Any]:
        """
        分析多选题

        Args:
            data: pandas DataFrame
            question_text: 问题文本
            options: 选项列表

        Returns:
            分析结果字典
        """
        # 步骤1：定位选项列（紧跟在问题列后）
        try:
            question_column_idx = data.columns.get_loc(question_text)
            option_columns = data.columns[
                question_column_idx + 1 : question_column_idx + 1 + len(options)
            ]
        except KeyError:
            raise ValueError(f"问题 '{question_text}' 在数据中不存在")

        if len(option_columns) < len(options):
            raise ValueError(
                f"选项列数量不足，期望{len(options)}列，实际{len(option_columns)}列"
            )

        # 步骤2：数值化处理（0/1）
        for option_column in option_columns:
            data[option_column] = (
                pd.to_numeric(data[option_column], errors='coerce')
                .fillna(0)
                .astype(int)
            )

        # 步骤3：计算基数（至少选择一个选项的人数）
        # 每行求和，大于0表示至少选择了一个选项
        valid_response_mask = data[option_columns].sum(axis=1) > 0
        total_responses = valid_response_mask.sum()

        if total_responses == 0:
            # 没有有效响应
            return {
                "sample_size": 0,
                "distribution": {},
                "counts": {},
            }

        # 步骤4：统计每个选项的选中数
        option_counts = {}
        for option, option_column in zip(options, option_columns):
            count = data[option_column].sum()
            option_counts[option] = int(count)

        # 步骤5：计算百分比（基于有效响应数）
        distribution = {}
        for option, count in option_counts.items():
            percentage = round((count / total_responses) * 100, 2)
            distribution[option] = percentage

        result = {
            "sample_size": int(total_responses),
            "distribution": distribution,
            "counts": option_counts,
        }

        return result

    @staticmethod
    def analyze_detailed(
        data: pd.DataFrame, question_text: str, options: List[str]
    ) -> Dict[str, Any]:
        """
        分析多选题（详细版本）

        Args:
            data: pandas DataFrame
            question_text: 问题文本
            options: 选项列表

        Returns:
            详细分析结果
        """
        basic_result = MultipleChoiceAnalyzer.analyze(data, question_text, options)

        # 添加额外信息
        total_rows = len(data)

        # 计算选项列
        question_column_idx = data.columns.get_loc(question_text)
        option_columns = data.columns[
            question_column_idx + 1 : question_column_idx + 1 + len(options)
        ]

        # 计算无效响应数（所有选项都是0的行）
        invalid_count = (data[option_columns].sum(axis=1) == 0).sum()

        detailed_result = {
            **basic_result,
            "total_rows": total_rows,
            "invalid_count": int(invalid_count),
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

    @staticmethod
    def get_selection_statistics(
        data: pd.DataFrame, question_text: str, options: List[str]
    ) -> Dict[str, Any]:
        """
        获取多选题的选择统计（每人平均选择几项等）

        Args:
            data: pandas DataFrame
            question_text: 问题文本
            options: 选项列表

        Returns:
            选择统计信息
        """
        # 定位选项列
        question_column_idx = data.columns.get_loc(question_text)
        option_columns = data.columns[
            question_column_idx + 1 : question_column_idx + 1 + len(options)
        ]

        # 数值化处理
        for option_column in option_columns:
            data[option_column] = (
                pd.to_numeric(data[option_column], errors='coerce')
                .fillna(0)
                .astype(int)
            )

        # 计算每行选择的选项数
        selections_per_row = data[option_columns].sum(axis=1)

        # 过滤有效响应（至少选择一项）
        valid_selections = selections_per_row[selections_per_row > 0]

        if len(valid_selections) == 0:
            return {
                "avg_selections": 0,
                "min_selections": 0,
                "max_selections": 0,
                "selection_distribution": {},
            }

        # 统计信息
        stats = {
            "avg_selections": round(valid_selections.mean(), 2),
            "min_selections": int(valid_selections.min()),
            "max_selections": int(valid_selections.max()),
            "selection_distribution": valid_selections.value_counts()
            .sort_index()
            .to_dict(),
        }

        # 转换为int类型（JSON序列化兼容）
        stats["selection_distribution"] = {
            int(k): int(v) for k, v in stats["selection_distribution"].items()
        }

        return stats
