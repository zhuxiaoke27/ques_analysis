"""综合分析服务 - 整合所有分析功能"""
import pandas as pd
import json
from typing import Dict, List, Any, Tuple
from .single_choice import SingleChoiceAnalyzer
from .multiple_choice import MultipleChoiceAnalyzer
from .cross_analysis import CrossAnalyzer
from .sorting_service import SortingService
from ..utils import FileHandler


class QuestionnaireAnalyzer:
    """问卷综合分析器"""

    def __init__(self, excel_path: str, json_structure_path: str):
        """
        初始化分析器

        Args:
            excel_path: Excel数据文件路径
            json_structure_path: JSON问卷结构文件路径
        """
        self.excel_path = excel_path
        self.json_structure_path = json_structure_path

        # 加载数据
        self.data = FileHandler.read_excel(excel_path)
        self.structure = FileHandler.read_json_structure(json_structure_path)

        self.survey_name = self.structure["survey_name"]
        self.questions = self.structure["questions"]

    def analyze_all_questions(self) -> Dict[str, Any]:
        """
        分析所有问题（描述统计）

        Returns:
            完整的分析结果
        """
        results = {
            "project_name": self.survey_name,
            "questions": [],
        }

        for question_info in self.questions:
            question_text = question_info["question"]
            options = question_info["options"]
            question_type = FileHandler.detect_question_type(question_text, options)

            try:
                if question_type == "single":
                    analysis_result = SingleChoiceAnalyzer.analyze_detailed(
                        self.data.copy(), question_text, options
                    )
                elif question_type == "multiple":
                    analysis_result = MultipleChoiceAnalyzer.analyze_detailed(
                        self.data.copy(), question_text, options
                    )
                else:
                    # 暂不支持文本题
                    continue

                # 构建问题结果
                question_result = {
                    "question_text": question_text,
                    "question_type": question_type,
                    "base_data": [
                        {
                            "sample_size": analysis_result["sample_size"],
                            "distribution": analysis_result["distribution"],
                        }
                    ],
                }

                results["questions"].append(question_result)

            except Exception as e:
                print(f"警告: 分析问题 '{question_text}' 时出错: {str(e)}")
                continue

        return results

    def perform_cross_analysis(
        self, cross_pairs: List[Dict[str, str]]
    ) -> List[Dict[str, Any]]:
        """
        执行交叉分析

        Args:
            cross_pairs: 交叉分析对列表
                [{"question_1": "维度问题", "question_2": "分析问题"}]

        Returns:
            交叉分析结果列表
        """
        # 构建问题信息字典
        questions_info = {}
        for question_info in self.questions:
            question_text = question_info["question"]
            options = question_info["options"]
            questions_info[question_text] = {
                "options": options,
                "type": FileHandler.detect_question_type(question_text, options),
            }

        # 批量执行交叉分析
        cross_results = CrossAnalyzer.batch_analyze(
            self.data.copy(), cross_pairs, questions_info
        )

        return cross_results

    def apply_sorting(
        self,
        descriptive_stats: Dict[str, Any],
        sorting_rules: Dict[str, List[str]] = None,
        auto_sort: bool = True,
    ) -> Dict[str, Any]:
        """
        应用排序规则

        Args:
            descriptive_stats: 描述统计结果
            sorting_rules: 排序规则 {问题文本: [排除选项]}
            auto_sort: 是否自动排序（默认排除"其他"等常见选项）

        Returns:
            排序后的结果
        """
        if sorting_rules is None and auto_sort:
            # 自动生成排序规则
            sorting_rules = {}
            for question in descriptive_stats.get("questions", []):
                question_text = question["question_text"]

                # 获取选项列表
                if "base_data" in question and len(question["base_data"]) > 0:
                    distribution = question["base_data"][0].get("distribution", {})
                    options = list(distribution.keys())

                    # 自动检测排除选项
                    exclude_options = SortingService.auto_detect_exclude_options(options)
                    if exclude_options:
                        sorting_rules[question_text] = exclude_options

        if sorting_rules:
            return SortingService.apply_sorting_rules(descriptive_stats, sorting_rules)

        return descriptive_stats

    def combine_results(
        self,
        descriptive_stats: Dict[str, Any],
        cross_results: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        合并描述统计和交叉分析结果

        Args:
            descriptive_stats: 描述统计结果
            cross_results: 交叉分析结果列表

        Returns:
            合并后的完整结果
        """
        # 为每个问题添加交叉分析结果
        for question in descriptive_stats.get("questions", []):
            question_text = question["question_text"]

            # 查找该问题作为question_2的所有交叉分析结果
            for cross_result in cross_results:
                if cross_result["question_2"] == question_text:
                    # 提取维度名称（去除【单选】等标记）
                    dimension_name = cross_result["question_1"].split("【")[0].strip()
                    group_by_key = f"group_by_{dimension_name}"

                    # 转换交叉分析结果格式
                    group_by_data = []
                    for result in cross_result["results"]:
                        group_by_data.append(
                            {
                                "group": result["group"],
                                "sample_size": result["sample_size"],
                                "distribution": result["distribution"],
                            }
                        )

                    question[group_by_key] = group_by_data

        return descriptive_stats

    def generate_simplified_result(
        self, full_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        生成简化版结果（用于报告展示）

        Args:
            full_result: 完整分析结果

        Returns:
            简化版结果
        """
        simplified = {
            "project_name": full_result.get("project_name"),
            "questions": [],
        }

        for question in full_result.get("questions", []):
            simplified_question = {
                "question_text": question["question_text"],
                "options": [],
            }

            # 提取选项和百分比
            if "base_data" in question and len(question["base_data"]) > 0:
                distribution = question["base_data"][0].get("distribution", {})
                for option, percentage in distribution.items():
                    simplified_question["options"].append(
                        {"text": option, "percentage": f"{percentage}%"}
                    )

            simplified["questions"].append(simplified_question)

        return simplified

    def export_to_csv(self, cross_results: List[Dict[str, Any]], output_path: str):
        """
        导出交叉分析结果为CSV

        Args:
            cross_results: 交叉分析结果
            output_path: 输出路径
        """
        all_dfs = []

        for cross_result in cross_results:
            df = CrossAnalyzer.format_for_csv(cross_result)
            all_dfs.append(df)

        if all_dfs:
            combined_df = pd.concat(all_dfs, ignore_index=True)
            FileHandler.save_csv(combined_df, output_path)

    def get_questions_info(self) -> Dict[str, Dict[str, Any]]:
        """
        获取所有问题的信息（供其他服务使用）

        Returns:
            问题信息字典 {问题文本: {"options": [...], "type": "..."}}
        """
        questions_info = {}
        for question_info in self.questions:
            question_text = question_info["question"]
            options = question_info["options"]
            questions_info[question_text] = {
                "options": options,
                "type": FileHandler.detect_question_type(question_text, options),
            }
        return questions_info

    @staticmethod
    def validate_cross_analysis_config(
        cross_pairs: List[Dict[str, str]], questions_info: Dict[str, Dict[str, Any]]
    ) -> Tuple[bool, str]:
        """
        验证交叉分析配置的有效性

        Args:
            cross_pairs: 交叉分析对列表
            questions_info: 问题信息字典

        Returns:
            (是否有效, 错误信息)
        """
        for pair in cross_pairs:
            q1 = pair.get("question_1")
            q2 = pair.get("question_2")

            if not q1 or not q2:
                return False, "交叉分析配置缺少question_1或question_2"

            if q1 not in questions_info:
                return False, f"维度问题 '{q1}' 在问卷结构中不存在"

            if q2 not in questions_info:
                return False, f"分析问题 '{q2}' 在问卷结构中不存在"

            # 检查question_1必须是单选题
            if questions_info[q1]["type"] != "single":
                return False, f"维度问题 '{q1}' 必须是单选题"

        return True, ""
