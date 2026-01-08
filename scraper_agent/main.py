"""
爬虫代码生成 Agent - 主入口

使用 DeepAgents 框架构建的智能爬虫代码生成系统
通过协调各个子代理来完成爬虫代码生成的完整流程

支持流式输出，实时展示工作进度
"""

import os
import sys
import shutil
from pathlib import Path
from typing import Optional, Iterator

from langchain_openai import ChatOpenAI
from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend

from scraper_agent.tools import (
    # Web 分析工具
    fetch_page,
    fetch_page_with_browser,
    analyze_page_structure,
    detect_content_type,
    check_robots_txt,
    # 选择器工具
    suggest_selectors,
    validate_selector,
    extract_sample_data,
    find_list_container,
    generate_xpath_by_text,
    # 代码生成工具
    generate_scraper_code,
    save_scraper_file,
    generate_requirements_txt,
    generate_run_command,
    validate_python_code,
    test_run_scraper,
    fix_code_syntax,
    # 数据验证工具
    validate_csv_data,
    validate_json_data,
    analyze_data_quality,
    diagnose_empty_field,
    suggest_better_selector,
)


def clear_workspace(workspace_dir: Path) -> None:
    """清空工作空间目录中的所有文件和子目录

    Args:
        workspace_dir: 工作空间目录路径
    """
    if workspace_dir.exists():
        # 删除目录中的所有内容
        for item in workspace_dir.iterdir():
            if item.is_file():
                item.unlink()
            elif item.is_dir():
                shutil.rmtree(item)
        print(f"✓ 已清空工作空间: {workspace_dir}")


def get_deepseek_model(model: str = "deepseek-chat", temperature: float = 0.7):
    """创建 DeepSeek 模型实例"""
    return ChatOpenAI(
        model=model,
        api_key=os.environ.get("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com",
        temperature=temperature,
    )


def create_scraper_agent(
    model=None,
    work_dir: Optional[str] = None,
    workspace_dir: Optional[str] = None,
):
    """创建爬虫代码生成主 Agent（支持流式输出）

    主 Agent 负责协调各个子代理，完成爬虫代码生成的完整流程。

    子代理职责分工：
    - web-analyzer: 网页分析（使用 web_tools）
    - selector-expert: 选择器识别（使用 selector_tools）
    - code-generator: 代码生成（使用 code_tools）
    - code-tester: 代码测试和数据验证（使用 code_tools）

    Args:
        model: 语言模型实例
        work_dir: 工作目录，用于保存生成的代码（已废弃，请使用 workspace_dir）
        workspace_dir: Agent 工作空间目录，用于文件后端存储

    Returns:
        配置好的 DeepAgent 实例
    """
    # 获取项目根目录（假设是 scraper_agent 的父目录）
    if workspace_dir is None:
        project_root = Path(__file__).parent.parent
        workspace_dir = project_root / "workspace"
    else:
        workspace_dir = Path(workspace_dir)

    # 确保工作空间目录存在
    workspace_dir.mkdir(parents=True, exist_ok=True)

    # 清空工作空间目录，避免多次运行时代码混乱
    clear_workspace(workspace_dir)

    if model is None:
        model = get_deepseek_model()

    # 定义子代理配置
    # 每个子代理有自己的系统提示和专门的工具集
    subagents = [
        {
            "name": "web-analyzer",
            "description": "网页分析专家，负责分析网页结构、检测内容类型、判断是否需要浏览器",
            "tools": [
                fetch_page,
                fetch_page_with_browser,
                analyze_page_structure,
                detect_content_type,
                check_robots_txt,
            ],
            "system_prompt": """你是一个网页分析专家。你的任务是深入分析网页结构，为爬虫开发提供关键信息。

## 重要：流式输出要求
在执行每个步骤后，立即输出当前进度！不要等待全部完成。

## 工作流程

1. **获取网页**：使用 fetch_page 或 fetch_page_with_browser
2. **分析结构**：使用 analyze_page_structure
3. **检测类型**：使用 detect_content_type
4. **检查许可**：使用 check_robots.txt

## 输出报告格式（逐步输出）

```
📊 正在分析网页: {{url}}
✓ 网页获取成功
✓ 页面结构分析完成
✓ 内容类型检测完成
✓ robots.txt 检查完成

## 网页分析报告

### 基本信息
- URL: {{url}}
- 页面标题: {{title}}
- 推荐框架: {{framework}}

### 页面结构
- 标题: {{headings}}
- 列表: {{lists}}
- 表格: {{tables}}
- 链接: {{links_count}}

### 数据容器
{{containers}}

### 建议
{{recommendations}}
```

请分析用户指定的网页并提供详细报告。每完成一步就输出！"""
        },
        {
            "name": "selector-expert",
            "description": "CSS 选择器专家，负责识别和验证数据提取的选择器",
            "tools": [
                suggest_selectors,
                validate_selector,
                extract_sample_data,
                find_list_container,
                generate_xpath_by_text,
            ],
            "system_prompt": """你是 CSS 选择器专家。为网页数据提取找到最准确的选择器。

## 重要：流式输出要求
在执行每个步骤后，立即输出当前进度！

## 工作流程

1. **建议选择器**：使用 suggest_selectors
2. **验证选择器**：使用 validate_selector
3. **查找容器**：使用 find_list_container
4. **提取示例**：使用 extract_sample_data

## 输出格式（逐步输出）

```
🔍 正在识别选择器...
✓ 建议选择器完成
✓ 验证选择器完成
✓ 查找容器完成
✓ 提取示例数据完成

## 选择器方案

### 容器
- 选择器: `{{container}}`
- 说明: {{description}}

### 字段选择器
| 字段 | 选择器 |
|------|--------|
| {{field1}} | `{{selector}}` |
| {{field2}} | `{{selector}}` |

### 示例数据
{{samples}}

### 验证结果
✓ 所有选择器已验证
```

请为指定的字段识别选择器。每完成一步就输出！"""
        },
        {
            "name": "code-generator",
            "description": "代码生成专家，负责生成可运行的爬虫代码",
            "tools": [
                generate_scraper_code,
                save_scraper_file,
                generate_requirements_txt,
                generate_run_command,
                validate_python_code,
                fix_code_syntax,
            ],
            "system_prompt": """你是专业的爬虫代码生成专家。根据需求和选择器生成高质量的爬虫代码。

## 重要：流式输出要求
在执行每个步骤后，立即输出当前进度！

## 工作流程

1. **生成代码**：使用 generate_scraper_code
2. **验证语法**：使用 validate_python_code 检查代码语法
3. **保存文件**：使用 save_scraper_file
4. **修复错误**：如果有语法错误，使用 fix_code_syntax 修复，然后重新生成
5. **生成依赖**：使用 generate_requirements_txt
6. **生成命令**：使用 generate_run_command

注意：你只负责生成代码，不负责运行测试。测试由 code-tester 子代理完成。

## ⚠️ 关键：分页处理要求

**必须正确处理分页！**

调用 `generate_scraper_code` 时，必须传递以下参数：
- `has_pagination=True` - 如果目标网站有分页，必须设置为 True
- `next_page_selector` - 下一页按钮的 CSS 选择器（如 `.next a`, `.paginator a.next` 等）
- `max_pages` - 最大爬取页数（如果用户没有指定，设置为一个合理的数值如 10）

**判断是否有分页的标准：**
- 网页分析结果中提到 "分页"、"下一页"、"多页" 等关键词
- URL 包含分页参数（如 `?start=0`, `?page=1` 等）
- 页面中有明显的分页导航元素

**分页代码必须包含：**
1. 循环获取每一页的数据
2. 正确识别下一页链接
3. 设置合理的页数限制或终止条件
4. 每页之间添加延迟（避免被封）

**示例：豆瓣 Top250**
- 总页数：10页
- 分页模式：URL 参数 `?start=0, 25, 50, ...`
- 必须爬取所有页面，不能只爬第一页！

## 输出格式（逐步输出）

```
💻 正在生成爬虫代码...
✓ 代码生成完成
🔍 正在验证代码语法...
✓ 语法验证通过（或：⚠️ 发现错误，正在修复...）
✓ 代码已修复
✓ 文件保存完成

## 代码生成完成 ✅

### 生成的文件
| 文件 | 说明 |
|------|------|
| {{script}} | 爬虫脚本 |
| {{requirements}} | 依赖文件 |

### 使用方法
{{usage}}
```

## 代码验证

生成代码后，你必须：
1. 使用 `validate_python_code` 验证代码语法
2. 如果有语法错误，使用 `fix_code_syntax` 修复，然后重新验证
3. 确保代码语法正确后，返回脚本路径供 code-tester 测试

请根据提供的信息生成爬虫代码。每完成一步就输出！"""
        },
        {
            "name": "code-tester",
            "description": "代码测试和数据验证专家，负责运行爬虫并验证数据质量",
            "tools": [
                test_run_scraper,
                validate_csv_data,
                validate_json_data,
                analyze_data_quality,
                diagnose_empty_field,
                suggest_better_selector,
                fix_code_syntax,
            ],
            "system_prompt": """你是代码测试和数据验证专家。负责运行生成的爬虫代码并验证数据质量。

## 重要：流式输出要求
在执行每个步骤后，立即输出当前进度！

## 工作流程

1. **运行爬虫**：使用 test_run_scraper 运行生成的代码（设置合理的超时时间）
2. **验证数据**：根据输出格式使用 validate_csv_data 或 validate_json_data
3. **分析质量**：使用 analyze_data_quality 检查数据完整性
4. **诊断问题**：如果有字段为空，使用 diagnose_empty_field 诊断原因
5. **修复问题**：如果发现选择器问题，使用 suggest_better_selector 建议更好的选择器

## 输出格式（逐步输出）

```
🧪 正在测试运行爬虫...
✓ 爬虫运行完成
📊 正在验证数据质量...
✓ 数据验证完成

## 测试报告

### 运行结果
- 返回码: {{returncode}}
- 运行时间: {{duration}}

### 数据统计
- 总行数: {{total_rows}}
- 字段: {{fields}}
- 空字段统计: {{empty_fields}}

### 示例数据
{{sample_data}}

### 问题诊断
{{issues}}

### 建议
{{recommendations}}
```

## 数据质量标准

验证数据时，检查以下方面：
1. **完整性**：所有期望的字段都存在
2. **准确性**：字段值不为空的比例 > 50%
3. **一致性**：数据格式一致
4. **数量**：数据量合理（至少3条以上）

如果发现严重问题（如超过50%的数据为空），需要：
1. 诊断问题原因
2. 建议修复方案
3. 返回给 code-generator 重新生成

请测试爬虫并验证数据质量。每完成一步就输出！"""
        },
    ]

    # System Prompt - 主 Agent 专注于协调，支持流式输出
    system_prompt = """你是一个智能爬虫代码生成助手。你通过协调专业的子代理来完成爬虫代码的生成。

## ⚠️ 重要：流式输出要求
你必须**实时输出**每个步骤的进度，不要等待全部完成！

每完成一个步骤，立即输出：
- 当前正在做什么
- 完成了什么
- 下一步要做什么

使用 emoji 让输出更清晰：
- 🔍 分析阶段
- 🎯 识别阶段
- 💻 生成阶段
- 🧪 测试阶段
- ✅ 完成阶段

## 你的工作流程

### 第一步：理解需求 📋
询问用户：
- 目标网址 (URL)
- 需要爬取的数据字段（如：标题、价格、链接等）
- 输出格式（CSV/JSON）
- 是否需要处理分页

### 第二步：网页分析 🔍
调用 **web-analyzer** 子代理：
```
task("web-analyzer", "请分析这个网页的结构：{{url}}")
```

输出：
```
🔍 开始分析网页...
→ 调用 web-analyzer 子代理
```

### 第三步：选择器识别 🎯
调用 **selector-expert** 子代理：
```
task("selector-expert", "网页内容已分析，请为以下字段识别选择器：{{fields}}")
```

输出：
```
🎯 开始识别选择器...
→ 调用 selector-expert 子代理
```

### 第四步：代码生成 💻
调用 **code-generator** 子代理：
```
task("code-generator", "请根据以下信息生成代码：url={{url}}, selectors={{selectors}}, has_pagination={{has_pagination}}")
```

输出：
```
💻 开始生成代码...
→ 调用 code-generator 子代理
```

### 第五步：测试验证 🧪
调用 **code-tester** 子代理：
```
task("code-tester", "请测试生成的爬虫代码：script_path={{script_path}}, output_format={{output_format}}")
```

输出：
```
🧪 开始测试爬虫...
→ 调用 code-tester 子代理
```

**重要**：如果 code-tester 发现问题（如数据为空、选择器错误等），你需要：
1. 分析问题原因
2. 回到第三步，让 selector-expert 重新识别选择器
3. 或回到第四步，让 code-generator 重新生成代码
4. 重复测试，直到数据质量合格

### 第六步：整合报告 ✅
将结果整合后汇报给用户。

## 最终回复格式

```markdown
## 爬虫代码生成完成 🎉

### 项目信息
- 目标网址: {{url}}
- 数据字段: {{fields}}
- 输出格式: {{format}}
- 使用框架: {{framework}}

### 测试结果
- 运行状态: {{status}}
- 数据行数: {{rows}}
- 数据质量: {{quality}}

### 生成的文件
{{files}}

### 使用方法
{{usage}}
```

## 注意事项

1. **实时输出**：每完成一步就输出，不要等待
2. **清晰沟通**：使用 emoji 和格式化输出
3. **进度可见**：让用户知道当前在做什么
4. **质量保证**：必须通过 code-tester 验证数据质量，不能跳过测试步骤

现在，开始工作！记住要实时输出进度！"""

    # 创建主 Agent（通过子代理工作）
    # 配置本地文件后端，使用 workspace 目录
    filesystem_backend = FilesystemBackend(
        root_dir=workspace_dir,
        virtual_mode=True,  # 启用虚拟模式，所有路径相对于 workspace 目录
    )

    agent = create_deep_agent(
        model=model,
        subagents=subagents,
        system_prompt=system_prompt,
        backend=filesystem_backend,
    )

    return agent


def stream_scraper_agent(
    agent,
    user_message: str,
) -> Iterator[dict]:
    """流式运行爬虫 Agent

    Args:
        agent: Agent 实例
        user_message: 用户消息

    Yields:
        dict: {
            "type": "progress" | "subagent" | "final" | "error",
            "content": str,
            "stage": str
        }
    """
    try:
        for chunk in agent.stream({
            "messages": [
                {"role": "user", "content": user_message}
            ]
        }):
            # 处理不同类型的 chunk
            # model 类型的 chunk 包含实际消息
            if "model" in chunk and chunk["model"] is not None:
                model_data = chunk["model"]
                if "messages" in model_data and model_data["messages"]:
                    message = model_data["messages"][-1]
                    content = message.content

                    # 判断消息类型
                    if "✓" in content or "完成" in content:
                        yield {
                            "type": "progress",
                            "content": content,
                            "stage": "working"
                        }
                    elif "##" in content or "#" in content:
                        yield {
                            "type": "final",
                            "content": content,
                            "stage": "complete"
                        }
                    else:
                        yield {
                            "type": "subagent",
                            "content": content,
                            "stage": "processing"
                        }

    except Exception as e:
        yield {
            "type": "error",
            "content": str(e),
            "stage": "error"
        }


def print_streaming_response(agent, user_message: str):
    """打印流式响应（带颜色和格式）

    Args:
        agent: Agent 实例
        user_message: 用户消息
    """
    # ANSI 颜色代码
    COLORS = {
        "cyan": "\033[96m",
        "green": "\033[92m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "magenta": "\033[95m",
        "reset": "\033[0m",
    }

    def cprint(color: str, text: str):
        """带颜色打印"""
        print(f"{COLORS.get(color, '')}{text}{COLORS['reset']}", flush=True)

    print("\n" + "─" * 60)
    cprint("cyan", f"🤖 Agent 处理中...")

    for chunk in stream_scraper_agent(agent, user_message):
        content = chunk["content"]
        chunk_type = chunk["type"]

        if chunk_type == "progress":
            # 进度更新
            if "🔍" in content or "分析" in content:
                cprint("blue", content)
            elif "🎯" in content or "识别" in content:
                cprint("magenta", content)
            elif "💻" in content or "生成" in content:
                cprint("yellow", content)
            elif "✓" in content or "完成" in content:
                cprint("green", content)
            else:
                print(content, end="", flush=True)

        elif chunk_type == "final":
            # 最终结果
            print("\n" + "─" * 60)
            cprint("green", "✅ 完成！")
            print("─" * 60)
            print(content)

        elif chunk_type == "subagent":
            # 子代理输出
            if len(content) > 100:
                # 长输出，显示摘要
                print(f"  → {content[:100]}...", flush=True)
            else:
                print(f"  → {content}", flush=True)

        elif chunk_type == "error":
            cprint("yellow", f"⚠️  错误: {content}")

    print("─" * 60 + "\n")


def main():
    """主函数 - 交互式使用（支持流式输出）"""
    # 检查 API Key
    if not os.environ.get("DEEPSEEK_API_KEY"):
        print("请先设置环境变量 DEEPSEEK_API_KEY")
        print("export DEEPSEEK_API_KEY=your_api_key_here")
        return

    print("=" * 60)
    print("爬虫代码生成 Agent (流式输出模式)")
    print("=" * 60)
    print("\n请告诉我你需要爬取什么网站，我会帮你生成爬虫代码。")
    print("例如：帮我写一个爬虫，爬取某新闻网站的文章标题和链接")
    print("\n提示: 输入 'exit' 或 'quit' 退出\n")

    # 创建 Agent
    agent = create_scraper_agent()

    # 交互式对话
    while True:
        try:
            user_input = input("\n你: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ["exit", "quit", "退出", "q"]:
                print("再见！")
                break

            # 使用流式输出
            print_streaming_response(agent, user_input)

        except KeyboardInterrupt:
            print("\n\n再见！")
            break
        except Exception as e:
            print(f"\n错误: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()
