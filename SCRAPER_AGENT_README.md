# 爬虫代码生成 Agent - 使用文档

## 简介

这是一个基于 DeepAgents 框架的智能爬虫代码生成系统，采用**子代理架构**，通过协调专业的子代理来完成爬虫代码的生成。

## 架构设计

```
┌─────────────────────────────────────────────────────────┐
│                    Main Agent (主代理)                   │
│  负责任务协调、流程控制、结果整合                         │
└─────────────────────────────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
        ▼                  ▼                  ▼
┌───────────────┐  ┌───────────────┐  ┌───────────────┐
│web-analyzer   │  │selector-expert│  │code-generator │
│网页分析专家   │  │CSS选择器专家  │  │代码生成专家   │
└───────────────┘  └───────────────┘  └───────────────┘
```

### 子代理职责

| 子代理 | 职责 | 工具 |
|--------|------|------|
| **web-analyzer** | 网页分析、结构识别、框架推荐 | fetch_page, analyze_page_structure, detect_content_type |
| **selector-expert** | 选择器识别、验证、数据提取 | suggest_selectors, validate_selector, extract_sample_data |
| **code-generator** | 代码生成、文件保存 | generate_scraper_code, save_scraper_file |

## 项目结构

```
scraper_agent/
├── __init__.py           # 包初始化
├── main.py               # 主 Agent 入口
├── agents/
│   ├── __init__.py       # 子代理导出
│   ├── analyzer.py       # 网页分析子代理
│   ├── selector_agent.py # 选择器识别子代理
│   └── generator.py      # 代码生成子代理
└── tools/
    ├── __init__.py       # 工具导出
    ├── web_tools.py      # 网页获取和分析
    ├── selector_tools.py # 选择器识别
    └── code_tools.py     # 代码生成
```

## 快速开始

### 交互式使用

```bash
# 设置 API Key
export DEEPSEEK_API_KEY=your_api_key_here

# 启动交互式 Agent
uv run python -m scraper_agent.main
```

### 代码中使用

```python
from scraper_agent.main import create_scraper_agent

# 创建 Agent（自动包含子代理）
agent = create_scraper_agent()

# 提出需求，主 Agent 会协调子代理完成任务
result = agent.invoke({
    "messages": [
        {"role": "user", "content": "帮我写一个爬虫，爬取 https://example.com 的标题和描述"}
    ]
})

print(result["messages"][-1].content)
```

### 直接使用子代理

```python
from scraper_agent.agents import WebAnalyzerAgent, SelectorAgent, CodeGeneratorAgent

# 使用网页分析子代理
analyzer = WebAnalyzerAgent()
report = analyzer.analyze("https://example.com")
print(report)

# 使用选择器识别子代理
selector = SelectorAgent()
result = selector.identify_selectors(html, ["标题", "链接"])
print(result)

# 使用代码生成子代理
generator = CodeGeneratorAgent()
code = generator.generate(
    url="https://example.com",
    selectors={"title": "h1", "desc": "p"},
    container_selector=".item",
    fields=["title", "desc"],
)
print(code)
```

### 直接使用工具

```python
from scraper_agent.tools import fetch_page, analyze_page_structure

# 获取网页
html = fetch_page.invoke({"url": "https://example.com"})

# 分析结构
structure = analyze_page_structure.invoke({"html": html})
print(structure)
```

## 工作流程

### 完整流程示例

```
用户: 帮我写一个爬虫，爬取某新闻网站的文章标题和链接

主 Agent: 好的，让我来帮你。首先我需要分析一下这个网站。
  ↓ 调用 web-analyzer 子代理
web-analyzer: 网页分析完成...
  - 静态页面，推荐使用 requests
  - 找到了 30 个文章项

主 Agent: 现在让我识别选择器。
  ↓ 调用 selector-expert 子代理
selector-expert: 选择器识别完成...
  - 容器: tr.athing
  - 标题: span.titleline > a
  - 链接: span.titleline > a[href]

主 Agent: 选择器已确认，现在生成代码。
  ↓ 调用 code-generator 子代理
code-generator: 代码生成完成...
  - 脚本已保存到: output/news_scraper.py

主 Agent: 爬虫代码生成完成！请查看...
```

## 子代理详解

### 1. web-analyzer（网页分析专家）

**功能**：
- 获取网页内容
- 分析页面结构
- 检测内容类型
- 推荐合适的框架

**工具**：
- `fetch_page` - 获取静态网页
- `fetch_page_with_browser` - 获取动态网页
- `analyze_page_structure` - 分析页面结构
- `detect_content_type` - 检测内容类型
- `check_robots_txt` - 检查爬取许可

### 2. selector-expert（CSS 选择器专家）

**功能**：
- 根据字段描述建议选择器
- 验证选择器有效性
- 提取示例数据
- 查找列表容器

**工具**：
- `suggest_selectors` - 建议选择器
- `validate_selector` - 验证选择器
- `extract_sample_data` - 提取示例数据
- `find_list_container` - 查找列表容器
- `generate_xpath_by_text` - 根据文本生成 XPath

### 3. code-generator（代码生成专家）

**功能**：
- 生成完整爬虫代码
- 保存代码文件
- 生成依赖文件
- 提供使用说明

**工具**：
- `generate_scraper_code` - 生成爬虫代码
- `save_scraper_file` - 保存文件
- `generate_requirements_txt` - 生成依赖
- `generate_run_command` - 生成运行命令

## 生成的代码特点

### requests + BeautifulSoup 模板
- 轻量级，适合静态网页
- 包含错误处理
- 支持分页
- 自动延迟
- CSV/JSON 输出

### Playwright 模板
- 处理 JavaScript 渲染
- 支持复杂交互
- 等待页面加载完成

## 配置选项

### 代码生成参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `url` | 目标网址 | - |
| `selectors` | 字段选择器映射 | - |
| `container_selector` | 列表容器选择器 | - |
| `framework` | 框架 (requests/playwright) | requests |
| `output_format` | 输出格式 (csv/json) | csv |
| `delay` | 请求延迟（秒） | 1.0 |
| `has_pagination` | 是否处理分页 | False |
| `max_pages` | 最大页数 | None |

## 测试

```bash
# 测试工具功能
uv run python -c "from scraper_agent.tools import fetch_page; print(fetch_page.invoke({'url': 'https://example.com'}))"

# 测试子代理（需要 API Key）
export DEEPSEEK_API_KEY=your_key
uv run python test_subagent_arch.py
```

## 依赖

- deepagents >= 0.3.0
- langchain-openai >= 0.3.0
- requests >= 2.31.0
- beautifulsoup4 >= 4.12.0
- lxml >= 5.0.0
- jinja2 >= 3.1.0
- playwright >= 1.40.0 (可选)

## 开发状态

当前实现：

- [x] 子代理架构
- [x] 网页分析子代理
- [x] 选择器识别子代理
- [x] 代码生成子代理
- [x] 主 Agent 协调

待扩展：

- [ ] 测试验证子代理
- [ ] 反爬虫处理子代理
- [ ] 性能优化子代理

## 常见问题

### Q: 为什么使用子代理架构？
A: 子代理架构有以下优势：
- **职责分离**：每个子代理专注于特定领域
- **上下文隔离**：避免主代理上下文过大
- **可扩展性**：易于添加新的子代理
- **可维护性**：独立开发和测试

### Q: 如何添加新的子代理？
A: 在 `agents/` 目录创建新文件，定义子代理类，然后在主 Agent 中添加配置。

### Q: 生成的代码能直接运行吗？
A: 大部分情况下可以，但可能需要根据具体情况微调选择器。

### Q: 支持哪些输出格式？
A: 目前支持 CSV 和 JSON。

## 许可

本项目仅供学习和研究使用。
