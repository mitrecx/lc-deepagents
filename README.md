# LangChain DeepAgents 简介 (DeepSeek 版本)

## 什么是 DeepAgents？

**DeepAgents** 是 LangChain 推出的一个独立库，用于构建能够处理复杂、多步骤任务的智能代理。它基于 LangGraph 构建，灵感来源于 Claude Code、Deep Research 和 Manus 等应用。

本项目使用 **DeepSeek** 模型（通过 OpenAI 兼容 API）和 **uv** 进行包管理。

## 核心特性

### 1. 规划与任务分解 (Planning)
- 内置 `write_todos` 工具
- 将复杂任务分解为可管理的步骤
- 跟踪任务进度并动态调整计划

### 2. 上下文管理 (Context Management)
- 文件系统工具：`ls`、`read_file`、`write_file`、`edit_file`
- 将大量上下文卸载到文件系统
- 防止上下文窗口溢出

### 3. 子代理生成 (Subagent Spawning)
- 内置 `task` 工具生成专门的子代理
- 实现上下文隔离
- 保持主代理上下文整洁

### 4. 长期记忆 (Long-term Memory)
- 使用 LangGraph Store 实现跨会话持久化
- 保存和检索历史对话信息

## 快速开始

### 安装 uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 安装依赖

```bash
uv sync
```

### 设置 DeepSeek API Key

```bash
export DEEPSEEK_API_KEY=your_api_key_here
```

获取 API Key: https://platform.deepseek.com/

### 最简单的示例

```python
from langchain_openai import ChatOpenAI
from deepagents import create_deep_agent

# 创建 DeepSeek 模型
model = ChatOpenAI(
    model="deepseek-chat",
    api_key="your_api_key",
    base_url="https://api.deepseek.com"
)

# 创建 Agent
agent = create_deep_agent(
    model=model,
    system_prompt="你是一个乐于助人的 AI 助手。"
)

# 调用 Agent
result = agent.invoke({
    "messages": [
        {"role": "user", "content": "你好！"}
    ]
})

print(result["messages"][-1].content)
```

## 示例文件

| 文件 | 说明 |
|------|------|
| `quickstart.py` | 最简化的入门示例 |
| `deepagents_demo.py` | 包含 7 个不同场景的完整示例 |

## 运行示例

```bash
# 快速入门
uv run python quickstart.py

# 完整示例
uv run python deepagents_demo.py
```

## DeepSeek 模型

本项目支持以下 DeepSeek 模型：

- **deepseek-chat**: 通用对话模型，适合大多数场景
- **deepseek-coder**: 代码专用模型，擅长编程任务

### 切换模型

```python
# 使用 deepseek-chat (默认)
model = get_deepseek_model(model="deepseek-chat")

# 使用 deepseek-coder (代码专用)
model = get_deepseek_model(model="deepseek-coder")
```

## 项目结构

```
lc-deepagents/
├── pyproject.toml        # uv 项目配置和依赖
├── README.md             # 项目说明
├── quickstart.py         # 快速入门示例
├── deepagents_demo.py    # 完整示例集合
└── .venv/                # 虚拟环境 (由 uv 管理)
```

## 适用场景

DeepAgents 适用于需要以下能力的场景：

- 需要处理复杂、多步骤的任务
- 需要管理大量上下文信息
- 需要委托工作给专门的子代理
- 需要跨会话持久化记忆

对于简单的用例，建议使用 LangChain 的 `create_agent` 或自定义 LangGraph 工作流。

## 参考资源

- [官方文档 - Deep Agents Overview](https://docs.langchain.com/oss/python/deepagents/overview)
- [GitHub 仓库](https://github.com/langchain-ai/deepagents)
- [PyPI 包](https://pypi.org/project/deepagents/)
- [LangChain 博客 - Deep Agents Announcement](https://blog.langchain.com/deep-agents/)
- [DeepSeek API 文档](https://platform.deepseek.com/api-docs/)
- [uv 文档](https://docs.astral.sh/uv/)
