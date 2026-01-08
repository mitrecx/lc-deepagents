"""
LangChain DeepAgents Demo (DeepSeek 版本)

DeepAgents 是 LangChain 推出的一个智能代理框架，灵感来源于 Claude Code、Deep Research 和 Manus。
它通过规划工具、文件系统和子代理能力，让 AI 能够处理复杂的多步骤任务。

## 核心特性

1. **规划与任务分解 (Planning)**
   - 内置 write_todos 工具，可将复杂任务分解为可管理的步骤
   - 跟踪任务进度，并根据新信息动态调整计划

2. **上下文管理 (Context Management)**
   - 文件系统工具 (ls, read_file, write_file, edit_file)
   - 将大量上下文卸载到文件系统，防止上下文窗口溢出

3. **子代理生成 (Subagent Spawning)**
   - 内置 task 工具，可生成专门的子代理处理特定任务
   - 实现上下文隔离，保持主代理上下文整洁

4. **长期记忆 (Long-term Memory)**
   - 使用 LangGraph Store 实现跨会话的持久化记忆
"""

import os
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from deepagents import create_deep_agent


def get_deepseek_model(model: str = "deepseek-chat", temperature: float = 0.7):
    """创建 DeepSeek 模型实例

    Args:
        model: 模型名称，可选 "deepseek-chat" 或 "deepseek-coder"
        temperature: 温度参数
    """
    return ChatOpenAI(
        model=model,
        api_key=os.environ.get("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com",
        temperature=temperature,
    )


def demo_basic_agent():
    """基础 DeepAgents 使用示例"""
    print("=" * 50)
    print("Demo 1: 基础 DeepAgents")
    print("=" * 50)

    # 创建一个简单的 DeepAgent
    agent = create_deep_agent(
        model=get_deepseek_model(),
        system_prompt="你是一个乐于助人的助手，擅长分析问题并提供清晰的建议。"
    )

    # 调用 agent 处理任务
    result = agent.invoke({
        "messages": [
            {"role": "user", "content": "请帮我分析一下如何提高工作效率，给出5条具体建议"}
        ]
    })

    print("\n回复:", result["messages"][-1].content)


def demo_with_custom_tools():
    """带自定义工具的 DeepAgents 示例"""
    print("\n" + "=" * 50)
    print("Demo 2: 带自定义工具的 DeepAgents")
    print("=" * 50)

    # 定义一个自定义工具
    @tool
    def get_current_time(timezone: str = "UTC") -> str:
        """获取指定时区的当前时间"""
        from datetime import datetime
        # 这里简化处理，实际应该考虑时区
        return f"当前时区 {timezone} 的时间是: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

    @tool
    def calculate(expression: str) -> str:
        """计算数学表达式"""
        try:
            result = eval(expression)
            return f"{expression} = {result}"
        except Exception as e:
            return f"计算错误: {e}"

    # 创建带自定义工具的 agent
    agent = create_deep_agent(
        model=get_deepseek_model(),
        tools=[get_current_time, calculate],
        system_prompt="你是一个数学和时间助手，可以使用工具来获取时间和计算数学表达式。"
    )

    result = agent.invoke({
        "messages": [
            {"role": "user", "content": "现在几点了？帮我计算 123 * 456 + 789"}
        ]
    })

    print("\n回复:", result["messages"][-1].content)


def demo_with_filesystem_backend():
    """带文件系统后端的 DeepAgents 示例"""
    print("\n" + "=" * 50)
    print("Demo 3: 带文件系统后端的 DeepAgents")
    print("=" * 50)

    from deepagents.backends import FilesystemBackend

    # 创建一个工作目录
    work_dir = "/Users/chenxing/workspace/deepagents"
    os.makedirs(work_dir, exist_ok=True)

    # 创建带文件系统后端的 agent
    agent = create_deep_agent(
        model=get_deepseek_model(),
        backend=FilesystemBackend(root_dir=work_dir),
        system_prompt="你是一个代码分析助手，可以读写文件来分析代码。"
    )

    # 先创建一个示例文件
    sample_file = os.path.join(work_dir, "sample.py")
    with open(sample_file, "w") as f:
        f.write("""
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

print(fibonacci(10))
""")

    result = agent.invoke({
        "messages": [
            {"role": "user", "content": f"请分析 /sample.py 文件中的代码，并解释它的工作原理"}
        ]
    })

    print("\n回复:", result["messages"][-1].content)


def demo_with_subagents():
    """带子代理的 DeepAgents 示例"""
    print("\n" + "=" * 50)
    print("Demo 4: 带子代理的 DeepAgents")
    print("=" * 50)

    @tool
    def web_search(query: str) -> str:
        """模拟网络搜索（实际使用时可以接入 Tavily 等）"""
        return f"关于 '{query}' 的搜索结果: 模拟返回的相关信息..."

    # 定义一个研究专用的子代理
    research_subagent = {
        "name": "research-agent",
        "description": "用于深入研究特定主题的专家代理",
        "system_prompt": "你是一个专业的研究员，擅长收集和分析信息。",
        "tools": [web_search],
    }

    # 创建带子代理的 agent
    agent = create_deep_agent(
        model=get_deepseek_model(),
        subagents=[research_subagent],
        system_prompt="你是一个项目负责人，可以将研究任务委托给专业的研究代理。"
    )

    result = agent.invoke({
        "messages": [
            {"role": "user", "content": "帮我研究一下人工智能的最新发展"}
        ]
    })

    print("\n回复:", result["messages"][-1].content)


def demo_streaming():
    """流式输出的 DeepAgents 示例"""
    print("\n" + "=" * 50)
    print("Demo 5: 流式输出的 DeepAgents")
    print("=" * 50)

    agent = create_deep_agent(
        model=get_deepseek_model(),
        system_prompt="你是一个讲故事的高手。"
    )

    print("\n流式输出:")
    for chunk in agent.stream({
        "messages": [
            {"role": "user", "content": "讲一个简短的科技故事"}
        ]
    }):
        if "messages" in chunk and chunk["messages"]:
            print(chunk["messages"][-1].content, end="", flush=True)

    print()


def demo_human_in_the_loop():
    """人机协作的 DeepAgents 示例"""
    print("\n" + "=" * 50)
    print("Demo 6: 人机协作的 DeepAgents")
    print("=" * 50)

    @tool
    def send_email(to: str, subject: str, body: str) -> str:
        """发送邮件（模拟）"""
        return f"邮件已发送给 {to}，主题: {subject}"

    # 创建带人机协作的 agent
    agent = create_deep_agent(
        model=get_deepseek_model(),
        tools=[send_email],
        interrupt_on={
            "send_email": {
                "allowed_decisions": ["approve", "edit", "reject"]
            }
        },
        system_prompt="你是一个邮件助手，在发送邮件前需要获得用户批准。"
    )

    print("\n注意: 此示例需要配合 checkeeper 使用才能完整演示人机协作功能")
    print("在实际应用中，当 agent 调用 send_email 时会暂停，等待用户审批")


def demo_deepseek_coder():
    """使用 DeepSeek Coder 模型的示例"""
    print("\n" + "=" * 50)
    print("Demo 7: DeepSeek Coder (代码专用模型)")
    print("=" * 50)

    agent = create_deep_agent(
        model=get_deepseek_model(model="deepseek-coder"),
        system_prompt="你是一个专业的编程助手，擅长代码分析和生成。"
    )

    result = agent.invoke({
        "messages": [
            {"role": "user", "content": "请用 Python 写一个快速排序算法，并解释其工作原理"}
        ]
    })

    print("\n回复:", result["messages"][-1].content)


if __name__ == "__main__":
    # 检查 API Key
    if not os.environ.get("DEEPSEEK_API_KEY"):
        print("⚠️  请先设置环境变量 DEEPSEEK_API_KEY")
        print("   export DEEPSEEK_API_KEY=your_api_key_here")
        exit(1)

    # 运行各个 demo
    # demo_basic_agent()
    # demo_with_custom_tools()
    demo_with_filesystem_backend()
    # demo_with_subagents()
    # demo_streaming()
    # demo_human_in_the_loop()
    # demo_deepseek_coder()

    print("\n" + "=" * 50)
    print("所有 Demo 运行完成！")
    print("=" * 50)
