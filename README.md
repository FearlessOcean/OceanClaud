# OceanClaud

OceanClaud 是一个使用 Python 实现的本地 AI Agent 运行时。项目将大模型推理、工具调用、权限审批、会话记忆、上下文压缩和事件追踪组织在同一条执行链路中，并提供 CLI 与 TUI 两种交互方式。

项目采用常驻 Core daemon 与多客户端分离的架构，适合用于学习和研究 AI 编程 Agent 的核心工作机制。

## 核心能力

- ReAct 风格的多步 Agent Loop
- 支持流式输出的大模型调用
- 工具注册、参数校验、执行重试与错误分类
- 工具调用权限审批与决策持久化
- CLI、TUI 与 Core daemon 分离
- 基于 JSON-RPC 2.0 与 NDJSON 的进程间通信
- 基于 EventBus 的实时事件订阅与持久化
- Session、Thread、Notes 与项目上下文管理
- 上下文水位检测、工具结果截断与会话压缩
- Skills、Subagents 与 MCP 外部工具扩展
- IPC、事件和 LLM 调用链路追踪

## 系统架构

```text
用户
 ├─ ocean CLI
 └─ ocean-tui
        │
        │ JSON-RPC 2.0 over NDJSON/TCP
        ▼
 ocean-core daemon
        │
        ├─ AgentRunner / AgentLoop
        ├─ LLM Provider
        ├─ ToolRegistry
        ├─ PermissionManager
        ├─ EventBus
        ├─ Session Store
        ├─ Context / Compactor
        └─ Skills / Subagents / MCP
```

Core daemon 负责执行任务和保存运行状态，CLI 与 TUI 作为客户端连接 Core。客户端退出不会改变 Core 与执行引擎之间的职责边界，也便于后续接入其他客户端。

## 环境要求

- Linux 或 macOS（推荐）
- Python `3.12`
- [uv](https://docs.astral.sh/uv/)
- 可用的 Anthropic API Key

## 安装

```bash
git clone https://github.com/FearlessOcean/OceanClaud.git
cd OceanClaud
uv sync
```

复制环境变量模板：

```bash
cp .env.example .env
```

在 `.env` 中配置模型访问密钥：

```dotenv
ANTHROPIC_API_KEY=你的_API_Key
OCEAN_LLM_DEFAULT_MODEL=claude-sonnet-4-6
```

请勿将包含真实密钥的 `.env` 提交到 Git。

## 快速开始

### 1. 启动 Core daemon

前台启动：

```bash
uv run ocean-core
```

也可以通过 CLI 在后台启动：

```bash
uv run ocean core start
```

Core 默认监听 `127.0.0.1:7437`。

### 2. 检查连接

```bash
uv run ocean ping
uv run ocean core status
```

### 3. 执行 Agent 任务

```bash
uv run ocean run --goal "分析当前项目结构并生成一份说明"
```

### 4. 启动多轮对话

```bash
uv run ocean chat
```

当工具需要权限时，可输入：

- `y`：本次允许
- `a`：始终允许
- `n`：本次拒绝
- `d`：始终拒绝

### 5. 启动 TUI

```bash
uv run ocean-tui
```

回放指定任务的事件：

```bash
uv run ocean-tui --replay RUN_ID
```

### 6. 停止 Core daemon

如果通过 `ocean core start` 启动：

```bash
uv run ocean core stop
```

如果通过 `ocean-core` 前台启动，按 `Ctrl+C` 即可停止。

## 常用命令

| 命令 | 说明 |
| --- | --- |
| `uv run ocean --version` | 查看版本 |
| `uv run ocean ping` | 检查 Core 连通性 |
| `uv run ocean core start` | 后台启动 Core |
| `uv run ocean core status` | 查看 Core 状态 |
| `uv run ocean core stop` | 停止后台 Core |
| `uv run ocean run --goal "..."` | 执行单次 Agent 任务 |
| `uv run ocean chat` | 启动多轮会话 |
| `uv run ocean trace` | 查看调用链路 |
| `uv run ocean-tui` | 启动终端界面 |

Trace 支持按运行 ID、层级和方向过滤：

```bash
uv run ocean trace RUN_ID --layer llm
uv run ocean trace --raw
uv run ocean trace --follow
```

## 配置

配置优先级从低到高为：

```text
内置默认值 → ~/.ocean/config.toml → .ocean/config.toml → .env → 系统环境变量
```

常用环境变量：

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `OCEAN_HOST` | `127.0.0.1` | Core 监听地址 |
| `OCEAN_PORT` | `7437` | Core 监听端口 |
| `OCEAN_LOG_LEVEL` | `INFO` | 日志级别 |
| `OCEAN_LOG_FILE` | `~/.ocean/logs/core.log` | Core 日志文件 |
| `OCEAN_LLM_DEFAULT_MODEL` | `claude-sonnet-4-6` | 默认模型 |
| `OCEAN_MAX_STEPS` | `20` | 单次任务最大执行步数 |
| `OCEAN_TRACE_ENABLED` | `true` | 是否记录 Trace |
| `OCEAN_PERMISSION_TIMEOUT_S` | `60` | 权限审批超时时间 |
| `OCEAN_COMPACT_THRESHOLD` | `0.0` | 自动压缩触发阈值，`0` 表示关闭 |

也可以使用 TOML 配置：

```toml
[core]
host = "127.0.0.1"
port = 7437

[agent]
max_steps = 20

[llm]
default_model = "claude-sonnet-4-6"

[logging]
level = "INFO"
file = "~/.ocean/logs/core.log"
format = "text"
```

## 项目结构

```text
OceanClaud/
├─ src/ocean_claud/
│  ├─ cli/              # CLI 入口与命令
│  ├─ core/             # Agent 运行时与 Core daemon
│  │  ├─ agents/        # Agent Profile
│  │  ├─ bus/           # 命令、事件与消息协议
│  │  ├─ compact/       # 上下文预算与压缩
│  │  ├─ llm/           # LLM Provider
│  │  ├─ mcp/           # MCP 客户端与工具适配
│  │  ├─ memory/        # 项目记忆加载
│  │  ├─ permissions/   # 权限策略与审批
│  │  ├─ session/       # 会话模型与持久化
│  │  ├─ skills/        # Skill 加载与内置 Skill
│  │  ├─ subagent/      # 子 Agent 注册与调用
│  │  ├─ task/          # 任务管理
│  │  ├─ tools/         # 工具注册与内置工具
│  │  ├─ trace/         # 调用链路记录
│  │  └─ transport/     # Socket IPC
│  └─ tui/              # Textual 终端界面
├─ tests/               # 单元测试与集成测试
├─ WIRE_PROTOCOL.md     # IPC 协议说明
└─ RUNBOOK.md           # 运行与维护手册
```

## 开发与测试

```bash
# 单元测试
uv run pytest tests/unit -v

# 全部测试
uv run pytest tests -v

# 静态类型检查
uv run mypy src

# 代码规范检查
uv run ruff check src tests scripts

# 检查协议文档是否与代码同步
uv run python scripts/gen_protocol_doc.py --check
```

## 进一步阅读

- [IPC 协议](WIRE_PROTOCOL.md)
- [运行与维护手册](RUNBOOK.md)

## License

本项目采用 [MIT License](LICENSE)。
