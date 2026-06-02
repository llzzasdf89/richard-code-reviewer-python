# Code Reviewer AI - Python Version

> 基于 Python + LangChain + LangGraph + FastAPI 的 GitHub PR 自动代码审查工具
>
> 这是 [JavaScript 版本](https://github.com/llzzasdf89/richard-code-reviewer) 的 Python 重实现，用于对比两种技术栈下 AI Agent 的实现方式。

---

## 项目背景

JavaScript 版本手写了完整的 Agentic Loop（while 循环 + 工具调用 + 消息回填），Python 版本用 LangGraph 的 StateGraph 实现相同逻辑。

两个版本的对比体现了对 AI Agent 框架底层原理的理解——框架封装了什么、带来了什么好处、又带来了什么限制。

---

## 功能特性

- **PR 信息获取**：通过 GitHub API 自动拉取 PR 标题、描述、作者等基本信息
- **代码变更分析**：获取 PR diff，AI 自动识别潜在 Bug、代码质量问题、优化点
- **结构化 Review**：按严重程度分级输出（🔴 严重 / 🟡 建议 / 🟢 优化）
- **一键发布**：将 review 意见直接发布到 GitHub PR 评论
- **RESTful API**：FastAPI 提供标准 HTTP 接口，支持 SSE 流式响应

---

## 技术栈

| 模块        | 技术                                   |
| ----------- | -------------------------------------- |
| Web 框架    | FastAPI + Uvicorn                      |
| AI 框架     | LangChain + LangGraph                  |
| AI 模型     | Anthropic Claude（via DashScope 中转） |
| GitHub 集成 | PyGithub                               |
| 运行时      | Python 3.11+                           |

---

## 与 JavaScript 版本的对比

| 对比维度   | JavaScript 版本              | Python 版本           |
| ---------- | ---------------------------- | --------------------- |
| 语言       | TypeScript                   | Python                |
| Web 框架   | Next.js API Routes           | FastAPI               |
| AI 框架    | 原生 Anthropic SDK           | LangChain + LangGraph |
| Agent 实现 | 手写 while 循环              | StateGraph 有向图     |
| 部署       | Docker + AWS EC2             | 本地 / 可容器化       |
| 线上访问   | ✅ richard-code-reviewer.xyz | —                     |

**核心差异：**

```python
# JavaScript 版本：手写 Agentic Loop
while response.stop_reason == "tool_use":
    # 执行工具
    # 追加结果到消息历史
    # 再次调用模型

# Python 版本：LangGraph StateGraph
graph.add_node("agent", agent_node)
graph.add_node("tools", tools_node)
graph.add_conditional_edges("agent", should_continue)
graph.add_edge("tools", "agent")
```

---

## 项目结构

```
code-reviewer-python/
  main.py          # FastAPI 入口，SSE 流式响应
  graph.py         # LangGraph 核心逻辑，StateGraph 定义
  tools.py         # 工具定义（GitHub API 封装）
  state.py         # 自定义 ReviewState
  requirements.txt # 依赖列表
  .env.example     # 环境变量模板
```

---

## 快速开始

### 环境要求

- Python 3.11+
- GitHub Personal Access Token（需要 `repo` 权限）
- DashScope API Key（阿里云百炼）

### 安装依赖

```bash
# 克隆仓库
git clone https://github.com/llzzasdf89/richard-code-reviewer-python.git
cd richard-code-reviewer-python

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
API_KEY=你的API_KEY
GITHUB_TOKEN=你的 GitHub Personal Access Token
MODEL_NAME=模型名称
BASE_URL=中转地？没有则直接填无，默认使用Anthropic的官方API
```

### 启动服务

```bash
uvicorn main:server --reload --port 8000
```

### 验证服务

```bash
curl http://localhost:8000/health
# 返回：{"status": "ok"}
```

---

## API 文档

### POST /api/review

触发 AI 代码审查。

**请求体：**

```json
{
  "pr_url": "https://github.com/owner/repo/pull/123"
}
```

**响应（SSE 流式）：**

```
data: {"type": "done", "content": "## PR Review\n\n### 潜在 Bug\n..."}
```

**示例：**

```bash
curl -X POST http://localhost:8000/api/review \
  -H "Content-Type: application/json" \
  -d '{"pr_url": "https://github.com/llzzasdf89/richard-code-reviewer/pull/1"}'
```

### GET /health

服务健康检查。

```bash
curl http://localhost:8000/health
# {"status": "ok"}
```

---

## LangGraph 架构

```
START
  ↓
[agent 节点] ← 调用模型，决定下一步（调工具 or 直接回答）
  ↓
should_continue()
  ├── "tools" → [tools 节点] ← 执行工具，结果追加到 State
  │                 ↓
  │            回到 [agent 节点]
  └── END ← 输出最终 review 结果
```

**自定义 State：**

```python
class ReviewState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    pr_url: str
    pr_title: str
    diff: str
    review_result: str
    error: str
```

---

## 相关项目

- [JavaScript 版本（线上产品）](https://github.com/llzzasdf89/richard-code-reviewer) — Next.js + Node.js + Anthropic SDK
- 线上访问：[richard-code-reviewer.xyz](https://richard-code-reviewer.xyz)

---

## License

MIT
