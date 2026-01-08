# DeepAgents 爬虫代码生成 Agent 规划

## 1. 项目概述

### 1.1 目标
构建一个智能爬虫代码生成 Agent，能够根据用户的自然语言描述，自动生成可运行的爬虫代码。

### 1.2 核心能力
- **理解需求**：解析用户描述的爬虫需求
- **网页分析**：分析目标网站结构，识别数据选择器
- **代码生成**：生成完整可运行的爬虫代码
- **代码测试**：自动测试生成的代码
- **调试优化**：处理错误并优化代码

---

## 2. 架构设计

### 2.1 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Main Agent (主代理)                       │
│  - 理解用户需求                                              │
│  - 任务规划与分解                                            │
│  - 协调子代理                                                │
│  - 整合结果                                                  │
└────────────────┬────────────────────────────────────────────┘
                 │
        ┌────────┼────────┬────────────┬────────────┐
        │        │        │            │            │
        ▼        ▼        ▼            ▼            ▼
    ┌────────┐ ┌──────┐ ┌────────┐ ┌────────┐ ┌────────┐
    │ 网页   │ │选择器│ │ 代码   │ │ 测试   │ │ 优化   │
    │ 分析   │ │识别  │ │ 生成   │ │ 验证   │ │ 调试   │
    │ 子代理 │ │子代理│ │ 子代理 │ │ 子代理 │ │ 子代理 │
    └────────┘ └──────┘ └────────┘ └────────┘ └────────┘
```

### 2.2 主代理职责
- 收集用户需求信息（目标 URL、数据字段、存储方式等）
- 将任务分解并分配给专门的子代理
- 整合子代理的输出
- 向用户展示最终结果

### 2.3 子代理设计

| 子代理 | 职责 | 关键工具 |
|--------|------|----------|
| **网页分析子代理** | 获取网页内容，分析页面结构 | `fetch_page`, `analyze_structure` |
| **选择器识别子代理** | 识别目标数据的选择器（CSS/XPath） | `find_selectors`, `validate_selector` |
| **代码生成子代理** | 生成爬虫代码 | `generate_code`, `save_code` |
| **测试验证子代理** | 测试生成的代码 | `run_scraper`, `validate_output` |
| **优化调试子代理** | 处理错误，优化性能 | `debug_error`, `optimize_code` |

---

## 3. 工具设计

### 3.1 基础工具集

#### 3.1.1 网页获取工具
```python
@tool
def fetch_page(url: str, use_browser: bool = False) -> str:
    """获取网页内容

    Args:
        url: 目标网址
        use_browser: 是否使用浏览器（处理 JS 渲染）

    Returns:
        网页 HTML 内容
    """
```

#### 3.1.2 网页结构分析工具
```python
@tool
def analyze_page_structure(html: str) -> dict:
    """分析网页结构

    Returns:
        {
            "title": "页面标题",
            "lists": ["列表项1", "列表项2"],
            "tables": ["表格1", "表格2"],
            "forms": ["表单1"],
            "links": ["链接1", "链接2"]
        }
    """
```

#### 3.1.3 选择器生成工具
```python
@tool
def suggest_selectors(html: str, target_description: str) -> list:
    """根据描述建议 CSS 选择器

    Args:
        html: 网页内容
        target_description: 目标数据描述（如"文章标题"、"价格"）

    Returns:
        推荐的选择器列表
    """
```

#### 3.1.4 代码生成工具
```python
@tool
def generate_scraper_code(
    url: str,
    selectors: dict,
    output_format: str = "csv",
    framework: str = "requests"
) -> str:
    """生成爬虫代码

    Args:
        url: 目标网址
        selectors: 数据字段与选择器的映射
        output_format: 输出格式 (csv/json/xlsx/database)
        framework: 爬虫框架 (requests/scrapy/playwright)

    Returns:
        完整的爬虫代码
    """
```

#### 3.1.5 代码保存工具
```python
@tool
def save_scraper_file(filename: str, code: str, work_dir: str) -> str:
    """保存爬虫代码到文件

    Returns:
        保存的文件路径
    """
```

#### 3.1.6 代码执行测试工具
```python
@tool
def test_scraper(script_path: str, max_items: int = 5) -> dict:
    """测试爬虫脚本

    Args:
        script_path: 脚本路径
        max_items: 最大抓取数量（测试用）

    Returns:
        {
            "success": True/False,
            "data": [...],
            "error": "错误信息（如果有）"
        }
    """
```

#### 3.1.7 需求收集工具
```python
@tool
def collect_requirements(interactive: bool = True) -> dict:
    """收集爬虫需求

    Returns:
        {
            "target_url": "目标网址",
            "data_fields": ["字段1", "字段2"],
            "output_format": "csv/json/xlsx",
            "pagination": True/False,
            "delay": 1,  # 请求延迟
            "use_proxy": False
        }
    """
```

### 3.2 高级工具

#### 3.2.1 反爬虫处理工具
```python
@tool
def analyze_anti_scraper(html: str) -> dict:
    """分析反爬虫机制

    Returns:
        {
            "has_js_render": True/False,
            "has_captcha": True/False,
            "has_login": True/False,
            "rate_limit_detected": True/False,
            "recommendations": ["建议1", "建议2"]
        }
    """
```

#### 3.2.2 登录模拟工具
```python
@tool
def handle_login(url: str, credentials: dict) -> dict:
    """处理需要登录的网站

    Returns:
        {
            "success": True/False,
            "cookies": {...},
            "session_info": "..."
        }
    """
```

#### 3.2.3 代理配置工具
```python
@tool
def setup_proxy(proxy_list: list[str]) -> dict:
    """设置代理池

    Returns:
        代理配置信息
    """
```

---

## 4. 实现步骤

### 4.1 Phase 1: 基础功能 (MVP)

**目标**: 实现简单的静态页面爬虫生成

| 步骤 | 任务 | 说明 |
|------|------|------|
| 1.1 | 定义基础工具 | 实现 `fetch_page`, `generate_code`, `save_code` |
| 1.2 | 创建主 Agent | 需求收集 + 代码生成 |
| 1.3 | 实现 prompts | 优化代码生成的 prompt |
| 1.4 | 测试验证 | 测试常见网站（新闻、博客、电商） |

### 4.2 Phase 2: 智能分析

**目标**: 自动识别页面元素和数据选择器

| 步骤 | 任务 | 说明 |
|------|------|------|
| 2.1 | 网页结构分析 | 实现页面结构识别工具 |
| 2.2 | 选择器识别 | AI 辅助选择器生成和验证 |
| 2.3 | 创建分析子代理 | 专门的网页分析子代理 |
| 2.4 | 交互式选择 | 让用户确认选择器是否正确 |

### 4.3 Phase 3: 高级功能

**目标**: 处理复杂场景

| 步骤 | 任务 | 说明 |
|------|------|------|
| 3.1 | 动态页面支持 | 集成 Playwright/Selenium |
| 3.2 | 反爬虫处理 | 验证码、IP 轮换、User-Agent |
| 3.3 | 登录支持 | Cookie 管理、表单提交 |
| 3.4 | 分页处理 | 自动识别和跟随分页 |

### 4.4 Phase 4: 生产优化

**目标**: 生产可用

| 步骤 | 任务 | 说明 |
|------|------|------|
| 4.1 | 错误处理 | 完善异常捕获和重试机制 |
| 4.2 | 性能优化 | 异步爬取、并发控制 |
| 4.3 | 数据存储 | 支持多种存储方式 |
| 4.4 | 监控日志 | 爬取进度、错误日志 |

---

## 5. 技术选型

### 5.1 爬虫框架

| 框架 | 适用场景 | 优点 | 缺点 |
|------|----------|------|------|
| **requests + BeautifulSoup** | 静态页面 | 简单轻量 | 不支持 JS |
| **Playwright** | 动态页面 | 功能强大 | 资源占用大 |
| **Scrapy** | 大规模爬取 | 高性能 | 学习曲线陡 |
| **Selenium** | 兼容性好 | 成熟稳定 | 较慢 |

### 5.2 选择策略
```python
def recommend_framework(url: str, requirements: dict) -> str:
    """根据需求推荐框架"""
    if requirements.get("js_render"):
        return "playwright"
    elif requirements.get("large_scale"):
        return "scrapy"
    elif requirements.get("simple"):
        return "requests"
    else:
        return "playwright"  # 默认推荐
```

### 5.3 依赖包

```toml
[project.dependencies]
deepagents = ">=0.3.0"
langchain-openai = ">=0.3.0"
requests = ">=2.31.0"
beautifulsoup4 = ">=4.12.0"
playwright = ">=1.40.0"
lxml = ">=5.0.0"
pandas = ">=2.0.0"
openpyxl = ">=3.1.0"  # Excel 支持
```

---

## 6. 使用场景示例

### 6.1 场景 1: 爬取新闻文章
```
用户: 帮我写一个爬虫，爬取某新闻网站的文章标题、链接和发布时间
```

**Agent 工作流程**:
1. 收集需求：目标 URL、数据字段
2. 分析页面结构
3. 识别选择器（标题、链接、时间）
4. 生成代码（requests + BeautifulSoup）
5. 测试并保存

### 6.2 场景 2: 爬取电商商品
```
用户: 帮我爬取某电商网站的商品信息，包括名称、价格、评分
```

**Agent 工作流程**:
1. 分析页面（可能需要浏览器）
2. 处理分页
3. 生成代码（Playwright）
4. 添加反爬虫措施

### 6.3 场景 3: 爬取社交媒体
```
用户: 需要登录才能爬取的社交媒体数据
```

**Agent 工作流程**:
1. 收集登录信息
2. 模拟登录
3. 保持会话
4. 爬取数据

---

## 7. 文件结构

```
lc-deepagents/
├── scraper_agent/
│   ├── __init__.py
│   ├── main.py           # 主 Agent 入口
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── web_tools.py      # 网页获取和分析
│   │   ├── selector_tools.py # 选择器识别
│   │   ├── code_tools.py     # 代码生成
│   │   └── test_tools.py     # 测试验证
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── analyzer.py       # 分析子代理
│   │   ├── generator.py      # 代码生成子代理
│   │   └── tester.py         # 测试子代理
│   ├── templates/            # 代码模板
│   │   ├── requests_template.py
│   │   ├── playwright_template.py
│   │   └── scrapy_template.py
│   └── prompts/              # Prompt 模板
│       ├── main_agent.txt
│       ├── analyzer.txt
│       └── generator.txt
├── examples/                 # 使用示例
├── output/                   # 生成的代码
└── SCRAPER_AGENT_PLAN.md    # 本文档
```

---

## 8. Prompt 设计

### 8.1 主 Agent Prompt

```markdown
你是一个智能爬虫代码生成助手。你的任务是：

1. **理解需求**：仔细倾听用户的爬虫需求，必要时询问细节
2. **分析网页**：使用工具分析目标网站的结构
3. **生成代码**：根据分析结果生成可运行的爬虫代码
4. **测试验证**：测试生成的代码，确保它能正常工作
5. **优化改进**：如果有错误，分析原因并修复

工作流程：
- 首先收集完整的需求信息（目标 URL、需要的数据字段、存储格式等）
- 然后分析目标网页，识别数据选择器
- 生成代码后，自动测试并修复问题
- 向用户提供清晰的说明和使用指南

注意事项：
- 遵守网站的 robots.txt 和使用条款
- 添加适当的延迟避免过度请求
- 处理常见的异常情况
- 生成清晰、有注释的代码
```

### 8.2 代码生成 Prompt

```markdown
你是爬虫代码生成专家。请根据以下信息生成爬虫代码：

**需求信息**：
- 目标 URL: {url}
- 数据字段: {fields}
- 选择器: {selectors}
- 输出格式: {output_format}
- 框架: {framework}

**代码要求**：
1. 结构清晰，有完整注释
2. 包含错误处理
3. 添加适当的延迟（建议 1-2 秒）
4. 支持断点续传（如果数据量大）
5. 输出进度信息
6. 遵守最佳实践

请生成完整、可直接运行的代码。
```

---

## 9. 风险与限制

### 9.1 技术限制
- **复杂反爬虫**: 验证码、加密参数、指纹识别
- **动态内容**: 复杂的 JS 渲染和异步加载
- **结构变化**: 网站结构变化导致选择器失效

### 9.2 法律合规
- 必须遵守 robots.txt
- 不要爬取受版权保护的内容
- 遵守网站使用条款
- 控制请求频率

### 9.3 应对措施
```python
@tool
def check_robots_txt(url: str) -> dict:
    """检查 robots.txt 是否允许爬取"""

@tool
def add_rate_limit(delay: float = 1.0):
    """添加请求延迟"""

@tool
def add_user_agent_rotation():
    """轮换 User-Agent"""
```

---

## 10. 开发计划

### Week 1: 基础框架
- [ ] 定义工具接口
- [ ] 实现基础工具
- [ ] 创建主 Agent
- [ ] 测试简单场景

### Week 2: 智能分析
- [ ] 实现网页分析工具
- [ ] 创建分析子代理
- [ ] 优化选择器识别

### Week 3: 高级功能
- [ ] 集成 Playwright
- [ ] 实现反爬虫处理
- [ ] 添加登录支持

### Week 4: 优化完善
- [ ] 完善错误处理
- [ ] 性能优化
- [ ] 编写文档和示例

---

## 11. 成功指标

| 指标 | 目标 |
|------|------|
| 代码生成成功率 | > 90% |
| 一次运行成功率 | > 80% |
| 平均生成时间 | < 2 分钟 |
| 支持的网站类型 | > 10 种 |

---

## 12. 下一步

1. **立即开始**: 实现 Phase 1 基础功能
2. **工具准备**: 先实现 `fetch_page` 和 `generate_scraper_code`
3. **测试验证**: 用简单网站测试（如 example.com）
4. **迭代优化**: 根据测试结果优化 prompts
