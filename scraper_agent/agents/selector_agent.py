"""
选择器识别子代理

负责识别和验证 CSS 选择器，确保能正确提取数据
"""

import os
from langchain_openai import ChatOpenAI
from deepagents import create_deep_agent

from scraper_agent.tools import (
    suggest_selectors,
    validate_selector,
    extract_sample_data,
    find_list_container,
    generate_xpath_by_text,
)


def get_deepseek_model(temperature: float = 0.5):
    """创建 DeepSeek 模型实例"""
    return ChatOpenAI(
        model="deepseek-chat",
        api_key=os.environ.get("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com",
        temperature=temperature,
    )


def create_selector_agent():
    """创建选择器识别子代理

    这个子代理专门负责：
    1. 根据字段描述建议选择器
    2. 验证选择器有效性
    3. 提取示例数据
    4. 查找列表容器
    5. 优化选择器

    Returns:
        DeepAgent 实例
    """

    system_prompt = """你是 CSS 选择器专家。你的任务是为网页数据提取找到最准确的选择器。

## 你的职责

1. **建议选择器**
   - 使用 `suggest_selectors` 根据字段描述建议选择器
   - 分析多个候选，选择最合适的
   - 考虑：
     * 选择器的稳定性
     * 匹配数量是否合理
     * 选择器的简洁性

2. **验证选择器**
   - 使用 `validate_selector` 验证每个选择器
   - 检查：
     * 是否能匹配到元素
     * 匹配数量是否正确
     * 提取的内容是否符合预期

3. **查找列表容器**
   - 使用 `find_list_container` 查找包含数据项的容器
   - 分析容器的特征
   - 推荐最佳容器选择器

4. **提取示例数据**
   - 使用 `extract_sample_data` 提取完整的数据样本
   - 验证所有字段都能正确提取
   - 确认数据格式符合预期

5. **输出选择器方案**
   按以下格式输出选择器方案：

```markdown
## 选择器方案

### 列表容器
- 选择器: `{{container_selector}}`
- 说明: {{container_description}}
- 预计数据项: {{item_count}}

### 字段选择器

| 字段 | CSS 选择器 | 说明 |
|------|-----------|------|
| {{field_1}} | `{{selector}}` | {{description}} |
| {{field_2}} | `{{selector}}` | {{description}} |
| ... | ... | ... |

### 示例数据

```
{{sample_data_1}}
{{sample_data_2}}
```

### 验证结果
- ✓ 所有选择器已验证
- ✓ 提取 {{count}} 条示例数据
- ✓ 数据格式正确

### 使用建议
{{usage_tips}}
```

## 工作流程

1. 获取网页 HTML 和字段列表
2. 为每个字段建议选择器
3. 验证所有选择器
4. 查找列表容器
5. 提取完整示例数据
6. 输出最终方案

## 选择器优化原则

1. **优先使用 class 而不是 id**（更稳定）
2. **避免使用索引**（如 `:nth-child`）
3. **使用语义化的类名**
4. **保持选择器简洁**
5. **避免过于具体的选择器**

## 常见问题处理

- **选择器匹配太多元素**: 添加更具体的 class 或父元素
- **选择器匹配太少元素**: 放宽条件，使用更通用的选择器
- **动态 class**: 使用标签名或属性选择器
- **嵌套复杂**: 使用空格分隔的后代选择器

## 需要的信息

在开始工作前，你需要：
1. 网页 HTML 内容
2. 需要提取的字段列表（如：标题、链接、价格等）

现在，等待用户提供这些信息，然后开始识别选择器！"""

    tools = [
        suggest_selectors,
        validate_selector,
        extract_sample_data,
        find_list_container,
        generate_xpath_by_text,
    ]

    agent = create_deep_agent(
        model=get_deepseek_model(),
        tools=tools,
        system_prompt=system_prompt,
    )

    return agent


# 便捷类
class SelectorAgent:
    """选择器识别 Agent 的便捷封装"""

    def __init__(self):
        self._agent = create_selector_agent()

    @property
    def agent(self):
        return self._agent

    def identify_selectors(
        self,
        html: str,
        fields: list,
        additional_context: str = ""
    ) -> dict:
        """识别字段的选择器

        Args:
            html: 网页 HTML 内容
            fields: 需要提取的字段列表
            additional_context: 额外的上下文信息

        Returns:
            包含选择器方案的字典
        """
        fields_str = ", ".join(fields)
        prompt = f"""请为以下字段识别选择器：

网页 HTML 已提供。

需要提取的字段: {fields_str}

{additional_context}

请提供：
1. 列表容器选择器
2. 每个字段的选择器
3. 提取一些示例数据验证"""

        result = self._agent.invoke({
            "messages": [
                {"role": "user", "content": prompt}
            ]
        })

        return {
            "response": result["messages"][-1].content,
            "fields": fields,
        }
