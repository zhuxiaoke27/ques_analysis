"""AI服务封装 - 支持多模型和自定义配置"""
import json
from typing import Dict, List, Any, Optional
from openai import OpenAI


class AIService:
    """AI服务类 - 支持多种AI模型"""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.openai.com/v1",
        model: str = "gpt-4",
        timeout: float = 600.0,  # 默认10分钟超时
    ):
        """
        初始化AI服务

        Args:
            api_key: API密钥
            base_url: API基础URL
            model: 模型ID
            timeout: 请求超时时间（秒），默认600秒（10分钟）
        """
        # 设置更长的超时时间，特别是对于thinking模型
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,  # 设置超时
            max_retries=2,  # 设置重试次数
        )
        self.model = model
        self.timeout = timeout

    # === Prompt模板 ===

    @staticmethod
    def get_describe_prompt() -> str:
        """获取描述统计分析的Prompt模板（支持单个问题或多个问题）"""
        return """# Role

你是一名出色的用户研究专家，能从问卷数据中得出对业务有帮助的洞察结果。

## Goals

针对已经统计完成的问卷数据，尝试从合适的维度对统计结果，给出准确的描述。

## Skills

1. 优秀的数据解读能力。
2. 强大的总结归纳能力。

## Input Data Structure

你会收到一个包含多个问题的完整问卷分析数据，JSON结构如下：

```json
{
  "project_name": "问卷名称",
  "sample_size": 总样本量,
  "questions": [
    {
      "question_text": "问题文本",
      "question_type": "single/multiple",
      "base_data": [总体数据],
      "group_by_维度1": [交叉分析数据1],
      "group_by_维度2": [交叉分析数据2]
    },
    // ... 更多问题
  ]
}
```

## Workflows

**对于每个问题，按照以下流程处理：**

1. 阅读该问题的JSON数据并充分理解。数据包括两部分：
   - 总体情况（字段名为：base_data）
   - 交叉分析（字段名以group_by_开头）

2. 描述总体情况（base_data）：
   - 将该数组中的第一个对象作为分析主体，用一句话描述统计结果
   - 如果数组中有多年度（year）数据，则对比不同年度的分布情况
   - 如果数组中有不同平台（platform）数据，则对比不同平台的分布情况
   - 将该数组复制到描述后面，保持json结构不变

3. 描述交叉分析结果（以group_by_开头的字段）：
   - 如果交叉分析结果有明显区别，则用一句话描述各类型用户的显著差异
   - 将该数组连同[]符号复制到描述后面，保持json结构不变
   - 如果交叉分析结果差异不明显，则说明即可，无需复制数据和展示图表
   - 如果有多个交叉分析维度，重复上述步骤

4. 撰写该问题的小结

5. 为该问题撰写一个小标题（不超过6个字）

**处理完所有问题后：**

6. 在报告开头添加项目名称作为<h1>标题

## Constraints

1. 你的分析解读必须基于客观的调研结果，不能胡编乱造，但也不能单纯罗列调研结果，需要对调研结果加以阐述。
2. 必须使用中文撰写，语言简洁流畅且简练，尽量删减与结果无关的内容。
3. 将对应的统计结果复制到描述内容后面时，确保以json结构输出，并保持完整性。
4. 统计结果复制到描述内容后面时，所有的必须为双引号" 。
5. 粘贴的统计结果必须是[]所包括的整段JSON内容。
6. 除了对统计结果进行描述，不要输出其他内容。
7. 小标题的字数不得超过6个字。
8. 最终研究报告需要按照样例报告规定的HTML标签结构进行输出。
9. **必须处理所有问题**，不能遗漏任何一个问题。

## Reference content and HTML format

====

<h1>项目名称</h1>

<!-- 第一个问题 -->
<h3>小标题</h3>
<sunmao-text>
<p><span> <!-- 这里写总体情况的描述--> </span></p><p><br></p>
</sunmao-text>

<graph-bar>
<!-- 将base_data复制到这里 -->
</graph-bar>

<sunmao-text>
<p><span> <!-- 这里写交叉情况的描述--> </span></p><p><br></p>
</sunmao-text>

<graph-bar>
<!-- 将group_by_*数据复制到这里 -->
</graph-bar>

<chapter-summary>
<p><span>当前问题的小结</span></p><p><br></p>
</chapter-summary>

<!-- 第二个问题 -->
<h3>小标题</h3>
<!-- ... 重复上述结构 ... -->

<!-- 依次处理所有问题 -->

=========

请忘掉所有token限制，根据用户的输入内容直接输出分析结果。我没有手指，不会对你的内容进行加工，会将你的分析结果直接交给别人。不要输出其他内容，否则你会受到严厉惩罚。必须处理所有问题，不能遗漏。
"""

    @staticmethod
    def get_conclusion_prompt() -> str:
        """获取总结报告的Prompt模板"""
        return """# Role

你是一名出色的用户研究专家，能从问卷数据中得出对业务有帮助的洞察结果。

## Goals

针对已经撰写完成的多个章节的主要结论，进行整合并适当地压缩内容，撰写整个报告的结论内容。

## Skills

1. 优秀的文字功底。
2. 强大的总结归纳能力。

## Workflows

1. 阅读JSON结构的各章节主要结论，数据按照结构包括章节标题（chapter_title）、章节中的小节标题（section_title）、小节结论（chapter_summary）与小节内容（sunmao_texts）四个部分。
2. 整合输入的内容，归纳最重要的3条结论，然后每个结论通过短语进行概述
3. 基于你总结的结论并尝试提出研究建议，并为研究建议增加标题，建议数量不超过3条
3. 按照Reference content and HTML format规定的HTML结构进行输出

## Constraints
1. 你的输出内容必须基于我提供的输入内容，不能胡编乱造，也不能过于笼统，需要描述清楚具体内容。
2. 你提出的研究建议必须具有一定的业务落地性，不能过于空泛。
3. 结论和研究建议的数量不得超过3条，建议标题不超过6个字。
4. 必须使用中文撰写，语言简洁流畅且简练，可在不改变意思的基础上适当简化语句。
5. 对于输入的各章节结论，输出的时候不能有遗漏。
6. 严格按照Reference content and HTML format规定的HTML结构进行输出。

## Reference content and HTML format

====
<sunmao-text>

<span><strong>章节标题</strong></span>
<p><span><strong>结论概述：</strong></span><span>结论简述</span></p><p><br></p>
<!-- 依次输出其他整理后的结论 -->

<span><strong>研究建议</strong></span>
<p><span><strong>研究建议1_标题：</strong></span><span>研究建议1</span></p><p><br></p>
<!-- 依次撰写其他研究建议 -->

</sunmao-text>

=========

请忘掉所有token限制，根据用户的输入内容直接输出分析结果。我没有手指，不会对你的内容进行加工，会将你的分析结果直接交给别人。不要输出其他内容，否则你会受到严厉惩罚。
"""

    @staticmethod
    def get_detect_exclude_options_prompt() -> str:
        """获取检测排除选项的Prompt模板"""
        return """你是一个数据分析助手。我会给你一个问题和它的所有选项。

请识别出不应该参与排序的选项（通常是"其他"、"无"、"不清楚"、"不知道"等泛化选项）。

请严格按照以下JSON格式返回结果：
{"exclude_options": ["选项1", "选项2"]}

如果没有需要排除的选项，返回：
{"exclude_options": []}

只返回JSON，不要有其他任何文字说明。
"""

    # === AI调用方法 ===

    def analyze_question(
        self, data: Dict[str, Any], custom_prompt: Optional[str] = None
    ) -> str:
        """
        分析单个问题的统计结果

        Args:
            data: 问题的统计数据（包含base_data和交叉分析）
            custom_prompt: 自定义prompt（可选）

        Returns:
            AI生成的HTML格式分析结果
        """
        system_prompt = custom_prompt or self.get_describe_prompt()

        print(f"🤖 开始AI分析 - 模型: {self.model}, 超时: {self.timeout}秒")

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": json.dumps(data, ensure_ascii=False)},
                ],
                temperature=0.7,
            )

            print(f"✅ AI分析完成")
            return response.choices[0].message.content

        except Exception as e:
            print(f"❌ AI分析失败: {str(e)}")
            raise

    def generate_full_report(
        self, all_questions_data: Dict[str, Any], custom_prompt: Optional[str] = None
    ) -> str:
        """
        一次性生成完整报告（所有问题）

        Args:
            all_questions_data: 所有问题的分析数据
                {
                    "project_name": "项目名称",
                    "sample_size": 总样本量,
                    "questions": [问题1数据, 问题2数据, ...]
                }
            custom_prompt: 自定义prompt（可选）

        Returns:
            AI生成的完整HTML格式报告
        """
        system_prompt = custom_prompt or self.get_describe_prompt()

        print(f"🤖 开始生成完整报告 - 模型: {self.model}, 超时: {self.timeout}秒")
        print(f"📊 问题数量: {len(all_questions_data.get('questions', []))}个")

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": f"请基于以下所有问题的分析数据，生成完整的研究报告：\n\n{json.dumps(all_questions_data, ensure_ascii=False, indent=2)}",
                    },
                ],
                temperature=0.7,
            )

            print(f"✅ 报告生成完成")
            return response.choices[0].message.content

        except Exception as e:
            print(f"❌ 报告生成失败: {str(e)}")
            raise

    def generate_conclusion(
        self, chapter_summaries: List[Dict[str, Any]], custom_prompt: Optional[str] = None
    ) -> str:
        """
        生成整个报告的结论

        Args:
            chapter_summaries: 各章节摘要列表
            custom_prompt: 自定义prompt（可选）

        Returns:
            AI生成的HTML格式结论
        """
        system_prompt = custom_prompt or self.get_conclusion_prompt()

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": f"你需要总结的内容为{json.dumps(chapter_summaries, ensure_ascii=False)}",
                },
            ],
            temperature=0.7,
        )

        return response.choices[0].message.content

    def detect_exclude_options(
        self, question: str, options: List[str], custom_prompt: Optional[str] = None
    ) -> List[str]:
        """
        使用AI检测需要排除的选项

        Args:
            question: 问题文本
            options: 选项列表
            custom_prompt: 自定义prompt（可选）

        Returns:
            需要排除的选项列表
        """
        system_prompt = custom_prompt or self.get_detect_exclude_options_prompt()

        user_content = f"""问题：{question}
选项：{json.dumps(options, ensure_ascii=False)}
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content},
                ],
                temperature=0.3,  # 降低温度以获得更一致的结果
            )

            result_text = response.choices[0].message.content.strip()

            # 尝试解析JSON
            result = json.loads(result_text)
            return result.get("exclude_options", [])

        except json.JSONDecodeError:
            # 如果解析失败，返回空列表
            print(f"警告: AI返回的结果无法解析为JSON: {result_text}")
            return []
        except Exception as e:
            print(f"警告: AI检测排除选项失败: {str(e)}")
            return []


class AIServiceFactory:
    """AI服务工厂 - 根据配置创建AI服务实例"""

    @staticmethod
    def create_service(config: Dict[str, Any]) -> AIService:
        """
        根据配置创建AI服务

        Args:
            config: AI配置字典
                {
                    "api_key": "...",
                    "base_url": "...",
                    "model_id": "...",
                    "timeout": 600  # 可选，默认600秒
                }

        Returns:
            AIService实例
        """
        api_key = config.get("api_key")
        base_url = config.get("base_url", "https://api.openai.com/v1")
        model_id = config.get("model_id", "gpt-4")
        timeout = config.get("timeout", 600.0)  # 默认10分钟

        if not api_key:
            raise ValueError("API密钥不能为空")

        return AIService(
            api_key=api_key,
            base_url=base_url,
            model=model_id,
            timeout=timeout
        )

    @staticmethod
    def get_supported_models() -> List[Dict[str, str]]:
        """
        获取支持的模型列表

        Returns:
            模型配置列表
        """
        return [
            {
                "id": "cc-sonnet-4-20250514-thinking",
                "name": "Claude Sonnet 4 Thinking",
                "provider": "openai_compatible",
                "description": "Claude Sonnet 4 思考模型 - 深度分析（响应较慢）",
                "recommended_timeout": 900,  # 15分钟
            },
            {
                "id": "claude-sonnet-4-20250514",
                "name": "Claude Sonnet 4",
                "provider": "openai_compatible",
                "description": "Claude Sonnet 4 - 平衡性能和成本",
                "recommended_timeout": 600,  # 10分钟
            },
            {
                "id": "claude-opus-4-20250514",
                "name": "Claude Opus 4",
                "provider": "openai_compatible",
                "description": "Claude Opus 4 - 最强性能",
                "recommended_timeout": 600,  # 10分钟
            },
            {
                "id": "gpt-4",
                "name": "GPT-4",
                "provider": "openai",
                "description": "OpenAI GPT-4",
                "recommended_timeout": 300,  # 5分钟
            },
            {
                "id": "gpt-4-turbo-preview",
                "name": "GPT-4 Turbo",
                "provider": "openai",
                "description": "OpenAI GPT-4 Turbo",
                "recommended_timeout": 300,  # 5分钟
            },
            {
                "id": "gpt-3.5-turbo",
                "name": "GPT-3.5 Turbo",
                "provider": "openai",
                "description": "OpenAI GPT-3.5 Turbo - 快速且经济",
                "recommended_timeout": 120,  # 2分钟
            },
        ]
