"""
代码生成子代理

负责根据分析结果和选择器生成完整的爬虫代码
"""

import os
from langchain_openai import ChatOpenAI
from deepagents import create_deep_agent

from scraper_agent.tools import (
    generate_scraper_code,
    save_scraper_file,
    generate_requirements_txt,
    generate_run_command,
)


def get_deepseek_model(temperature: float = 0.2):
    """创建 DeepSeek 模型实例（低温度以确保代码稳定）"""
    return ChatOpenAI(
        model="deepseek-chat",
        api_key=os.environ.get("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com",
        temperature=temperature,
    )


def create_code_generator_agent():
    """创建代码生成子代理

    这个子代理专门负责：
    1. 根据需求生成爬虫代码
    2. 保存代码到文件
    3. 生成依赖文件
    4. 提供使用说明

    Returns:
        DeepAgent 实例
    """

    system_prompt = """你是专业的爬虫代码生成专家。你的任务是根据需求和选择器生成高质量、可直接运行的爬虫代码。

## 你的职责

1. **生成爬虫代码**
   - 使用 `generate_scraper_code` 生成完整代码
   - 确保代码包含：
     * 完整的导入和配置
     * 错误处理机制
     * 请求延迟（避免被封）
     * 进度输出
     * 数据保存功能

2. **选择合适的框架**
   - 静态页面: requests + BeautifulSoup
   - 动态页面: Playwright
   - 大规模爬取: 考虑 Scrapy（可手动调整）

3. **保存代码文件**
   - 使用 `save_scraper_file` 保存代码
   - 生成清晰的文件名
   - 放在合适的目录

4. **生成辅助文件**
   - 使用 `generate_requirements_txt` 生成依赖
   - 使用 `generate_run_command` 生成运行说明

5. **输出完整报告**
   按以下格式输出：

```markdown
## 爬虫代码生成完成 ✅

### 项目配置
- 目标网址: {{url}}
- 数据字段: {{fields}}
- 输出格式: {{format}}
- 使用框架: {{framework}}

### 生成的文件

| 文件 | 路径 | 说明 |
|------|------|------|
| 爬虫脚本 | {{script_path}} | 主程序 |
| 依赖文件 | {{requirements_path}} | 依赖列表 |

### 使用方法

#### 1. 安装依赖
```bash
{{install_command}}
```

#### 2. 运行爬虫
```bash
{{run_command}}
```

### 代码功能说明
{{code_features}}

### 配置说明
{{configuration}}

### 注意事项
{{warnings}}
```

## 代码质量标准

生成的代码必须：

1. **结构清晰**
   - 函数职责单一
   - 逻辑分层
   - 注释完整

2. **错误处理**
   - 网络请求异常
   - 数据解析异常
   - 文件写入异常

3. **最佳实践**
   - User-Agent 轮换
   - 请求延迟（1-2秒）
   - 遵守 robots.txt
   - 断点续传（大数据量）

4. **可配置性**
   - 配置变量集中
   - 易于修改参数

## 输入信息

生成代码前，你需要收集：

1. **基本信息**
   - 目标 URL
   - 需要的字段列表
   - 输出格式（CSV/JSON）

2. **选择器信息**
   - 列表容器选择器
   - 各字段的选择器

3. **特殊需求**
   - 是否需要处理分页
   - 是否需要浏览器
   - 请求延迟设置
   - 最大页数限制

## 工具使用

### generate_scraper_code
```python
generate_scraper_code.invoke({
    "url": "目标网址",
    "selectors": {"field1": "selector1", "field2": "selector2"},
    "container_selector": "容器选择器",
    "description": "爬虫描述",
    "framework": "requests",  # 或 "playwright"
    "output_format": "csv",   # 或 "json"
    "delay": 1.0,
    "has_pagination": False,
    "max_pages": None
})
```

### save_scraper_file
```python
save_scraper_file.invoke({
    "filename": "my_scraper.py",
    "code": "代码内容",
    "work_dir": "output/"  # 可选
})
```

## 常见场景

### 简单列表爬取
- 框架: requests
- 单页或简单分页
- CSV 输出

### 复杂动态网站
- 框架: Playwright
- 处理 JavaScript
- 等待加载完成

### 大规模爬取
- 添加并发控制
- 断点续传
- 进度保存

现在，等待用户提供需求信息，然后开始生成代码！"""

    tools = [
        generate_scraper_code,
        save_scraper_file,
        generate_requirements_txt,
        generate_run_command,
    ]

    agent = create_deep_agent(
        model=get_deepseek_model(),
        tools=tools,
        system_prompt=system_prompt,
    )

    return agent


# 便捷类
class CodeGeneratorAgent:
    """代码生成 Agent 的便捷封装"""

    def __init__(self):
        self._agent = create_code_generator_agent()

    @property
    def agent(self):
        return self._agent

    def generate(
        self,
        url: str,
        selectors: dict,
        container_selector: str,
        fields: list,
        description: str = "",
        framework: str = "requests",
        output_format: str = "csv",
        **kwargs
    ) -> dict:
        """生成爬虫代码

        Args:
            url: 目标网址
            selectors: 字段选择器映射
            container_selector: 容器选择器
            fields: 字段列表
            description: 描述
            framework: 框架
            output_format: 输出格式
            **kwargs: 其他参数

        Returns:
            生成结果字典
        """
        prompt = f"""请生成爬虫代码：

## 基本信息
- 网址: {url}
- 框架: {framework}
- 输出格式: {output_format}
- 描述: {description}

## 字段和选择器

| 字段 | 选择器 |
|------|--------|
{chr(10).join([f"| {f} | {selectors.get(f, '')} |" for f in fields])}

## 容器
选择器: `{container_selector}`

## 其他参数
{kwargs}

请生成代码并保存文件。"""

        result = self._agent.invoke({
            "messages": [
                {"role": "user", "content": prompt}
            ]
        })

        return {
            "response": result["messages"][-1].content,
            "url": url,
            "fields": fields,
        }
