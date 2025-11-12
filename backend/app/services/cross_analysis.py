"""交叉分析服务"""
import pandas as pd
from typing import Dict, List, Any
from .single_choice import SingleChoiceAnalyzer
from .multiple_choice import MultipleChoiceAnalyzer


class CrossAnalyzer:
    """交叉分析器"""

    @staticmethod
    def analyze(
        data: pd.DataFrame,
        question_1: str,
        question_1_options: List[str],
        question_2: str,
        question_2_options: List[str],
        question_1_type: str,
        question_2_type: str,
    ) -> Dict[str, Any]:
        """
        执行交叉分析

        Args:
            data: pandas DataFrame
            question_1: 维度问题（分组依据）
            question_1_options: 问题1的选项
            question_2: 分析问题
            question_2_options: 问题2的选项
            question_1_type: 问题1的类型 ('single' | 'multiple')
            question_2_type: 问题2的类型 ('single' | 'multiple')

        Returns:
            交叉分析结果
        """
        # 目前主要支持：单选×单选、单选×多选
        if question_1_type == "single" and question_2_type == "single":
            return CrossAnalyzer._analyze_single_single(
                data, question_1, question_1_options, question_2, question_2_options
            )
        elif question_1_type == "single" and question_2_type == "multiple":
            return CrossAnalyzer._analyze_single_multiple(
                data, question_1, question_1_options, question_2, question_2_options
            )
        else:
            raise ValueError(
                f"不支持的交叉分析类型组合: {question_1_type} × {question_2_type}"
            )

    @staticmethod
    def _analyze_single_single(
        data: pd.DataFrame,
        question_1: str,
        question_1_options: List[str],
        question_2: str,
        question_2_options: List[str],
    ) -> Dict[str, Any]:
        """
        单选×单选交叉分析

        使用pandas的crosstab功能
        """
        # 数值化处理
        data[question_1] = pd.to_numeric(data[question_1], errors='coerce')
        data[question_2] = pd.to_numeric(data[question_2], errors='coerce')

        # 剔除空值
        valid_data = data[[question_1, question_2]].dropna()

        if len(valid_data) == 0:
            return {
                "question_1": question_1,
                "question_2": question_2,
                "sample_size": 0,
                "results": [],
            }

        # 使用crosstab进行交叉分析
        cross_tab = pd.crosstab(valid_data[question_1], valid_data[question_2])

        # 计算百分比（行百分比）
        cross_tab_percent = cross_tab.div(cross_tab.sum(axis=1), axis=0).mul(100).round(2)

        # 构建结果
        results = []
        for q1_value in sorted(cross_tab.index):
            try:
                q1_index = int(q1_value) - 1
                if 0 <= q1_index < len(question_1_options):
                    q1_option = question_1_options[q1_index]
                    sample_size = int(cross_tab.loc[q1_value].sum())

                    # 构建分布字典
                    distribution = {}
                    for q2_value in cross_tab.columns:
                        try:
                            q2_index = int(q2_value) - 1
                            if 0 <= q2_index < len(question_2_options):
                                q2_option = question_2_options[q2_index]
                                percentage = cross_tab_percent.loc[q1_value, q2_value]
                                distribution[q2_option] = float(percentage)
                        except (ValueError, IndexError, KeyError):
                            continue

                    results.append(
                        {
                            "group": f"{q1_option} (N={sample_size})",
                            "sample_size": sample_size,
                            "distribution": distribution,
                        }
                    )
            except (ValueError, IndexError):
                continue

        return {
            "question_1": question_1,
            "question_2": question_2,
            "sample_size": len(valid_data),
            "results": results,
        }

    @staticmethod
    def _analyze_single_multiple(
        data: pd.DataFrame,
        question_1: str,
        question_1_options: List[str],
        question_2: str,
        question_2_options: List[str],
    ) -> Dict[str, Any]:
        """
        单选×多选交叉分析

        对每个question_1的选项分别计算question_2的多选统计
        """
        # 数值化处理question_1
        data[question_1] = pd.to_numeric(data[question_1], errors='coerce')

        # 定位question_2的选项列
        try:
            question_2_column_idx = data.columns.get_loc(question_2)
            option_columns = data.columns[
                question_2_column_idx + 1 : question_2_column_idx + 1 + len(question_2_options)
            ]
        except KeyError:
            raise ValueError(f"问题 '{question_2}' 在数据中不存在")

        # 数值化处理多选选项列
        for option_column in option_columns:
            data[option_column] = (
                pd.to_numeric(data[option_column], errors='coerce')
                .fillna(0)
                .astype(int)
            )

        # 标记有效响应（至少选择一个选项）
        data['valid_response_q2'] = data[option_columns].sum(axis=1) > 0

        # 对每个question_1的选项进行分析
        results = []
        for q1_value in sorted(data[question_1].dropna().unique()):
            try:
                q1_index = int(q1_value) - 1
                if 0 <= q1_index < len(question_1_options):
                    q1_option = question_1_options[q1_index]

                    # 筛选属于该组的数据
                    valid_responses = data[
                        (data[question_1] == q1_value) & (data['valid_response_q2'] == True)
                    ]
                    option_sample_size = len(valid_responses)

                    if option_sample_size == 0:
                        continue

                    # 计算每个多选项的百分比
                    distribution = {}
                    for option, column in zip(question_2_options, option_columns):
                        valid_count = valid_responses[column].sum()
                        percentage = round((valid_count / option_sample_size) * 100, 2)
                        distribution[option] = percentage

                    results.append(
                        {
                            "group": f"{q1_option} (N={option_sample_size})",
                            "sample_size": option_sample_size,
                            "distribution": distribution,
                        }
                    )
            except (ValueError, IndexError):
                continue

        # 清理临时列
        if 'valid_response_q2' in data.columns:
            data.drop('valid_response_q2', axis=1, inplace=True)

        total_sample = sum(r["sample_size"] for r in results)

        return {
            "question_1": question_1,
            "question_2": question_2,
            "sample_size": total_sample,
            "results": results,
        }

    @staticmethod
    def batch_analyze(
        data: pd.DataFrame,
        cross_pairs: List[Dict[str, str]],
        questions_info: Dict[str, Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        批量执行交叉分析

        Args:
            data: pandas DataFrame
            cross_pairs: 交叉分析对列表 [{"question_1": "...", "question_2": "..."}]
            questions_info: 问题信息字典 {question_text: {"options": [...], "type": "..."}}

        Returns:
            交叉分析结果列表
        """
        results = []

        for pair in cross_pairs:
            q1 = pair["question_1"]
            q2 = pair["question_2"]

            # 获取问题信息
            q1_info = questions_info.get(q1)
            q2_info = questions_info.get(q2)

            if not q1_info or not q2_info:
                print(f"警告: 跳过交叉分析 {q1} × {q2}，问题信息缺失")
                continue

            try:
                result = CrossAnalyzer.analyze(
                    data=data.copy(),  # 使用副本避免修改原数据
                    question_1=q1,
                    question_1_options=q1_info["options"],
                    question_2=q2,
                    question_2_options=q2_info["options"],
                    question_1_type=q1_info["type"],
                    question_2_type=q2_info["type"],
                )
                results.append(result)
            except Exception as e:
                print(f"警告: 交叉分析失败 {q1} × {q2}: {str(e)}")
                continue

        return results

    @staticmethod
    def format_for_csv(cross_result: Dict[str, Any]) -> pd.DataFrame:
        """
        将交叉分析结果格式化为CSV DataFrame

        Args:
            cross_result: 交叉分析结果

        Returns:
            pandas DataFrame
        """
        rows = []

        q1 = cross_result["question_1"]
        q2 = cross_result["question_2"]

        for result in cross_result["results"]:
            group = result["group"]
            for option, percentage in result["distribution"].items():
                rows.append(
                    {
                        "维度问题": q1,
                        "分组": group,
                        "分析问题": q2,
                        "选项": option,
                        "百分比": f"{percentage}%",
                    }
                )

        return pd.DataFrame(rows)
