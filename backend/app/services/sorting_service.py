"""排序服务"""
from typing import Dict, List, Any


class SortingService:
    """排序服务类"""

    @staticmethod
    def sort_distribution(
        distribution: Dict[str, float], exclude_options: List[str] = None
    ) -> Dict[str, float]:
        """
        对分布结果进行排序

        Args:
            distribution: 分布字典 {选项: 百分比}
            exclude_options: 不参与排序的选项列表（如"其他"）

        Returns:
            排序后的分布字典
        """
        if exclude_options is None:
            exclude_options = []

        # 分离参与排序和不参与排序的选项
        to_sort = {}
        excluded = {}

        for option, value in distribution.items():
            if option in exclude_options:
                excluded[option] = value
            else:
                to_sort[option] = value

        # 按百分比降序排序
        sorted_items = sorted(to_sort.items(), key=lambda x: x[1], reverse=True)

        # 构建最终结果：排序的 + 排除的
        result = dict(sorted_items)
        result.update(excluded)

        return result

    @staticmethod
    def apply_sorting_rules(
        analysis_result: Dict[str, Any],
        sorting_rules: Dict[str, List[str]],
    ) -> Dict[str, Any]:
        """
        对分析结果应用排序规则

        Args:
            analysis_result: 分析结果（包含questions列表）
            sorting_rules: 排序规则 {问题文本: [排除选项列表]}

        Returns:
            排序后的分析结果
        """
        if "questions" not in analysis_result:
            return analysis_result

        for question in analysis_result["questions"]:
            question_text = question.get("question_text")

            if question_text in sorting_rules:
                exclude_options = sorting_rules[question_text]

                # 对base_data排序
                if "base_data" in question and len(question["base_data"]) > 0:
                    base_data = question["base_data"][0]
                    if "distribution" in base_data:
                        base_data["distribution"] = SortingService.sort_distribution(
                            base_data["distribution"], exclude_options
                        )

        return analysis_result

    @staticmethod
    def apply_sorting_to_cross_analysis(
        cross_results: List[Dict[str, Any]],
        question_order: Dict[str, List[str]],
    ) -> List[Dict[str, Any]]:
        """
        对交叉分析结果应用排序

        Args:
            cross_results: 交叉分析结果列表
            question_order: 问题选项顺序 {问题文本: [选项顺序列表]}

        Returns:
            排序后的交叉分析结果
        """
        for cross_result in cross_results:
            question_2 = cross_result.get("question_2")

            if question_2 in question_order:
                order = question_order[question_2]

                # 对每个分组的distribution重新排序
                for result in cross_result.get("results", []):
                    distribution = result.get("distribution", {})

                    # 按照指定顺序重新组织distribution
                    sorted_distribution = {}
                    for option in order:
                        if option in distribution:
                            sorted_distribution[option] = distribution[option]

                    # 添加order中没有但distribution中有的选项
                    for option, value in distribution.items():
                        if option not in sorted_distribution:
                            sorted_distribution[option] = value

                    result["distribution"] = sorted_distribution

        return cross_results

    @staticmethod
    def extract_question_order(analysis_result: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        从分析结果中提取每个问题的选项顺序

        Args:
            analysis_result: 分析结果

        Returns:
            问题选项顺序字典 {问题文本: [选项顺序]}
        """
        question_order = {}

        if "questions" not in analysis_result:
            return question_order

        for question in analysis_result["questions"]:
            question_text = question.get("question_text")

            if "base_data" in question and len(question["base_data"]) > 0:
                distribution = question["base_data"][0].get("distribution", {})
                # 提取选项顺序（即distribution的keys顺序）
                question_order[question_text] = list(distribution.keys())

        return question_order

    @staticmethod
    def get_default_exclude_options() -> List[str]:
        """
        获取默认的排除选项列表

        Returns:
            常见的排除选项
        """
        return ["其他", "其它", "无", "不清楚", "不知道", "不确定", "Other", "None"]

    @staticmethod
    def auto_detect_exclude_options(
        options: List[str], ai_detected: List[str] = None
    ) -> List[str]:
        """
        自动检测需要排除的选项

        Args:
            options: 选项列表
            ai_detected: AI检测到的排除选项（可选）

        Returns:
            排除选项列表
        """
        if ai_detected:
            return ai_detected

        # 使用默认规则
        default_excludes = SortingService.get_default_exclude_options()
        detected = []

        for option in options:
            if option in default_excludes:
                detected.append(option)

        return detected
