"""文件处理工具"""
import os
import json
import pandas as pd
from typing import Dict, List, Any, Tuple
from pathlib import Path


class FileHandler:
    """文件处理类"""

    @staticmethod
    def read_excel(file_path: str) -> pd.DataFrame:
        """
        读取Excel文件

        Args:
            file_path: Excel文件路径

        Returns:
            pandas DataFrame
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")

        # 读取Excel文件
        df = pd.read_excel(file_path)

        return df

    @staticmethod
    def read_json_structure(file_path: str) -> Dict[str, Any]:
        """
        读取问卷结构JSON文件

        Args:
            file_path: JSON文件路径

        Returns:
            问卷结构字典
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")

        with open(file_path, 'r', encoding='utf-8') as f:
            structure = json.load(f)

        # 验证必需字段
        if 'survey_name' not in structure:
            raise ValueError("JSON结构缺少 'survey_name' 字段")
        if 'questions' not in structure:
            raise ValueError("JSON结构缺少 'questions' 字段")
        if not isinstance(structure['questions'], list):
            raise ValueError("'questions' 必须是数组")
        if len(structure['questions']) == 0:
            raise ValueError("'questions' 数组不能为空")

        # 验证每个问题
        for i, q in enumerate(structure['questions']):
            if 'question' not in q:
                raise ValueError(f"问题 {i+1} 缺少 'question' 字段")
            if 'options' not in q:
                raise ValueError(f"问题 {i+1} 缺少 'options' 字段")
            if not isinstance(q['options'], list):
                raise ValueError(f"问题 {i+1} 的 'options' 必须是数组")

            # 检测题型：如果是文本题，允许选项数量为0或1
            question_type = FileHandler.detect_question_type(q['question'], q['options'])
            if question_type == 'text':
                # 文本题可以没有选项或只有占位选项
                continue
            elif len(q['options']) < 2:
                # 选择题（单选/多选）必须至少有2个选项
                raise ValueError(f"问题 {i+1} '{q['question']}' 是选择题，选项数量至少为2个。如果是文本输入题，请在题目中添加【文本】标记")

        return structure

    @staticmethod
    def validate_data_structure(df: pd.DataFrame, structure: Dict[str, Any]) -> Tuple[bool, str]:
        """
        验证Excel数据与JSON结构的匹配性

        Args:
            df: pandas DataFrame
            structure: 问卷结构

        Returns:
            (是否有效, 错误信息)
        """
        questions = structure['questions']
        df_columns = df.columns.tolist()

        # 检查每个问题是否在Excel中存在
        for question in questions:
            question_text = question['question']

            if question_text not in df_columns:
                return False, f"问题 '{question_text}' 在Excel中不存在"

        return True, ""

    @staticmethod
    def detect_question_type(question_text: str, options: List[str] = None) -> str:
        """
        检测问题类型

        Args:
            question_text: 问题文本
            options: 选项列表（可选，用于自动推断）

        Returns:
            'single' | 'multiple' | 'text'
        """
        # 显式标记优先
        if '【单选】' in question_text or '【单选题】' in question_text:
            return 'single'
        elif '【多选】' in question_text or '【多选题】' in question_text or '【可多选】' in question_text:
            return 'multiple'
        elif '【文本】' in question_text or '【文本题】' in question_text:
            return 'text'

        # 如果提供了选项列表，通过选项数量和内容推断
        if options is not None:
            # 如果选项为空或只有1个占位选项，很可能是文本题
            if len(options) == 0 or (len(options) == 1 and options[0] in ['1', '无', '-', '']):
                return 'text'

        # 默认为单选
        return 'single'

    @staticmethod
    def save_json(data: Any, file_path: str):
        """
        保存数据为JSON文件

        Args:
            data: 要保存的数据
            file_path: 保存路径
        """
        # 确保目录存在
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @staticmethod
    def save_csv(df: pd.DataFrame, file_path: str):
        """
        保存DataFrame为CSV文件

        Args:
            df: pandas DataFrame
            file_path: 保存路径
        """
        # 确保目录存在
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        df.to_csv(file_path, index=False, encoding='utf-8-sig')

    @staticmethod
    def get_file_extension(filename: str) -> str:
        """获取文件扩展名"""
        return Path(filename).suffix.lower()

    @staticmethod
    def is_excel_file(filename: str) -> bool:
        """判断是否为Excel文件"""
        ext = FileHandler.get_file_extension(filename)
        return ext in ['.xlsx', '.xls']

    @staticmethod
    def is_json_file(filename: str) -> bool:
        """判断是否为JSON文件"""
        ext = FileHandler.get_file_extension(filename)
        return ext == '.json'
