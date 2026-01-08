"""
LangChain DeepAgents - 快速入门示例 (DeepSeek 版本)

这是一个最简化的 DeepAgents 使用示例，帮助你快速上手。

## 安装依赖

使用 uv 安装依赖:
uv sync

## 设置环境变量

export DEEPSEEK_API_KEY=your_api_key_here

## 运行

使用 uv 运行:
uv run python quickstart.py
"""

import os
from langchain_openai import ChatOpenAI
from deepagents import create_deep_agent


def get_deepseek_model():
    """创建 DeepSeek 模型实例"""
    return ChatOpenAI(
        model="deepseek-chat",  # 或使用 "deepseek-coder"
        api_key=os.environ.get("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com",
        temperature=0.7,
    )


def main():
    # 检查 API Key
    if not os.environ.get("DEEPSEEK_API_KEY"):
        print("请先设置环境变量 DEEPSEEK_API_KEY")
        print("export DEEPSEEK_API_KEY=your_api_key_here")
        return

    # 创建一个 DeepAgent
    agent = create_deep_agent(
        model=get_deepseek_model(),
        system_prompt="你是一个乐于助人的 AI 助手。"
    )

    # 与 Agent 对话
    print("=" * 50)
    print("DeepAgents 快速入门")
    print("=" * 50)

    result = agent.invoke({
        "messages": [
            {"role": "user", "content": "请用简单的语言解释什么是 DeepAgents"}
        ]
    })

    print("\n回复:", result["messages"][-1].content)


if __name__ == "__main__":
    main()
