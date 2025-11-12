"""数据验证工具"""
import pandas as pd
from typing import Dict, List, Any, Tuple


class DataValidator:
    """数据验证类"""

    @staticmethod
    def validate_excel_data(df: pd.DataFrame) -> Tuple[bool, str]:
        """
        验证Excel数据的基本格式

        Args:
            df: pandas DataFrame

        Returns:
            (是否有效, 错误信息)
        """
        if df.empty:
            return False, "Excel文件为空"

        if len(df.columns) == 0:
            return False, "Excel文件没有列"

        if len(df) == 0:
            return False, "Excel文件没有数据行"

        return True, ""

    @staticmethod
    def validate_single_choice_data(
        df: pd.DataFrame, question_text: str, options: List[str]
    ) -> Tuple[bool, str]:
        """
        验证单选题数据

        Args:
            df: pandas DataFrame
            question_text: 问题文本
            options: 选项列表

        Returns:
            (是否有效, 错误信息)
        """
        if question_text not in df.columns:
            return False, f"问题 '{question_text}' 在数据中不存在"

        # 检查数据值范围
        data = df[question_text].dropna()
        if len(data) == 0:
            return False, f"问题 '{question_text}' 没有有效数据"

        # 尝试转换为数值
        try:
            numeric_data = pd.to_numeric(data, errors='coerce')
            valid_data = numeric_data.dropna()

            if len(valid_data) == 0:
                return False, f"问题 '{question_text}' 的数据无法转换为数值"

            # 检查值是否在有效范围内（1到选项数量）
            min_val = valid_data.min()
            max_val = valid_data.max()

            if min_val < 1 or max_val > len(options):
                return (
                    False,
                    f"问题 '{question_text}' 的数据值超出范围 (1-{len(options)}), 实际范围: ({min_val}-{max_val})",
                )

        except Exception as e:
            return False, f"问题 '{question_text}' 的数据验证失败: {str(e)}"

        return True, ""

    @staticmethod
    def validate_multiple_choice_data(
        df: pd.DataFrame, question_text: str, options: List[str]
    ) -> Tuple[bool, str]:
        """
        验证多选题数据

        Args:
            df: pandas DataFrame
            question_text: 问题文本
            options: 选项列表

        Returns:
            (是否有效, 错误信息)
        """
        if question_text not in df.columns:
            return False, f"问题 '{question_text}' 在数据中不存在"

        # 定位选项列
        try:
            question_column_idx = df.columns.get_loc(question_text)
            option_columns = df.columns[
                question_column_idx + 1 : question_column_idx + 1 + len(options)
            ]

            if len(option_columns) < len(options):
                return (
                    False,
                    f"问题 '{question_text}' 的选项列数量不足，期望{len(options)}列，实际{len(option_columns)}列",
                )

            # 验证选项列名是否匹配
            for i, (expected_option, actual_column) in enumerate(
                zip(options, option_columns)
            ):
                if expected_option != actual_column:
                    return (
                        False,
                        f"问题 '{question_text}' 的第{i+1}个选项名称不匹配，期望'{expected_option}'，实际'{actual_column}'",
                    )

            # 验证数据值（应该是0或1）
            for option_column in option_columns:
                data = df[option_column].dropna()
                numeric_data = pd.to_numeric(data, errors='coerce')
                valid_data = numeric_data.dropna()

                if len(valid_data) > 0:
                    unique_values = set(valid_data.unique())
                    if not unique_values.issubset({0, 1, 0.0, 1.0}):
                        return (
                            False,
                            f"选项列 '{option_column}' 包含非0/1的值: {unique_values}",
                        )

        except Exception as e:
            return False, f"问题 '{question_text}' 的数据验证失败: {str(e)}"

        return True, ""

    @staticmethod
    def get_data_summary(df: pd.DataFrame, question_text: str, question_type: str) -> Dict[str, Any]:
        """
        获取数据摘要信息

        Args:
            df: pandas DataFrame
            question_text: 问题文本
            question_type: 问题类型

        Returns:
            数据摘要字典
        """
        summary = {
            "question": question_text,
            "type": question_type,
            "total_rows": len(df),
        }

        if question_type == "single":
            data = df[question_text]
            summary["null_count"] = data.isna().sum()
            summary["valid_count"] = data.notna().sum()
            summary["null_percentage"] = round(summary["null_count"] / len(df) * 100, 2)

        elif question_type == "multiple":
            # 多选题的有效响应数（至少选择一个选项的人数）
            question_column_idx = df.columns.get_loc(question_text)
            # 假设紧跟着的列都是选项列，这里需要知道选项数量
            # 这个方法可能需要改进
            pass

        return summary
