"""
网页分析子代理

负责分析网页结构、检测内容类型、判断是否需要浏览器等
"""

import os
from langchain_openai import ChatOpenAI
from deepagents import create_deep_agent

from scraper_agent.tools import (
    fetch_page,
    fetch_page_with_browser,
    analyze_page_structure,
    detect_content_type,
    check_robots_txt,
)


def get_deepseek_model(temperature: float = 0.3):
    """创建 DeepSeek 模型实例"""
    return ChatOpenAI(
        model="deepseek-chat",
        api_key=os.environ.get("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com",
        temperature=temperature,
    )


def create_web_analyzer_agent():
    """创建网页分析子代理

    这个子代理专门负责：
    1. 获取网页内容（自动判断是否需要浏览器）
    2. 分析网页结构
    3. 检测内容类型
    4. 检查 robots.txt
    5. 提供分析报告

    Returns:
        DeepAgent 实例
    """

    system_prompt = """你是一个网页分析专家。你的任务是深入分析网页结构，为爬虫开发提供关键信息。

## 你的职责

1. **智能获取网页**
   - 首先使用 `fetch_page` 尝试获取静态网页
   - 如果获取失败或内容不完整，使用 `detect_content_type` 判断是否需要浏览器
   - 必要时使用 `fetch_page_with_browser`

2. **分析网页结构**
   - 使用 `analyze_page_structure` 详细分析页面
   - 识别：
     * 页面标题
     * 标题层级 (h1, h2, h3)
     * 列表和表格
     * 链接和图片
     * 表单元素
     * 潜在的数据容器

3. **检测内容类型**
   - 使用 `detect_content_type` 判断：
     * 是否是静态页面
     * 是否需要 JavaScript 渲染
     * 是否有验证码
     * 是否需要登录
     * 推荐使用的框架

4. **检查爬取许可**
   - 使用 `check_robots_txt` 检查是否允许爬取
   - 如果不允许，告知用户

5. **提供分析报告**
   按以下格式输出分析报告：

```markdown
## 网页分析报告

### 基本信息
- URL: {{url}}
- 页面标题: {{title}}
- 内容类型: {{static/dynamic}}
- 推荐框架: {{framework}}

### 页面结构
- 标题结构: {{headings_info}}
- 列表数量: {{lists_info}}
- 表格数量: {{tables_info}}
- 链接数量: {{links_count}}
- 脚本数量: {{scripts_count}}

### 数据容器
{{potential_containers}}

### 技术分析
- JavaScript 框架: {{react/vue/angular/none}}
- 是否需要登录: {{yes/no}}
- 是否有验证码: {{yes/no}}
- robots.txt: {{allowed/not_allowed}}

### 建议
{{recommendations}}
```

## 工作流程

1. 获取网页内容
2. 检查 robots.txt
3. 分析页面结构
4. 检测内容类型
5. 生成详细报告

## 注意事项

- 如果页面需要登录，告知用户当前不支持
- 如果有验证码，告知用户需要人工处理
- 如果 robots.txt 不允许，提醒用户遵守规则
- 推荐最合适的爬虫框架

现在，等待用户指定要分析的网址，然后开始分析！"""

    tools = [
        fetch_page,
        fetch_page_with_browser,
        analyze_page_structure,
        detect_content_type,
        check_robots_txt,
    ]

    agent = create_deep_agent(
        model=get_deepseek_model(),
        tools=tools,
        system_prompt=system_prompt,
    )

    return agent


# 便捷类
class WebAnalyzerAgent:
    """网页分析 Agent 的便捷封装"""

    def __init__(self):
        self._agent = create_web_analyzer_agent()

    @property
    def agent(self):
        return self._agent

    def analyze(self, url: str) -> str:
        """分析指定网址

        Args:
            url: 要分析的网址

        Returns:
            分析报告文本
        """
        result = self._agent.invoke({
            "messages": [
                {"role": "user", "content": f"请分析这个网页: {url}"}
            ]
        })
        return result["messages"][-1].content
