# Review节点流程图
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage
from langchain_core.messages import ToolMessage
from langgraph.graph import StateGraph, END
from state import ReviewState
from tools import get_pr_info, get_pr_diff, post_review_comment
from dotenv import load_dotenv
import os

load_dotenv()
model = ChatAnthropic(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("BASE_URL"),
    model=os.getenv("MODEL_NAME"),
)

tools = [get_pr_info, get_pr_diff, post_review_comment]
model_with_tools = model.bind_tools(tools)
tool_map = {t.name: t for t in tools}

SYSTEM_PROMPT = """你是一个专业的代码审查助手。

当用户提供 PR 链接时，你需要：
1. 调用 get_pr_info 获取 PR 基本信息
2. 调用 get_pr_diff 获取代码变更
3. 分析代码变更，生成结构化的 review 意见，包括：
   - 潜在 Bug（🔴 严重）
   - 代码质量建议（🟡 建议）
   - 优化点（🟢 优化）
   - 正面反馈
   - 整体评价和是否建议合并
4. 如果用户要求发布，调用 post_review_comment 发布到 GitHub

用中文回复。"""

def agent_node(state: ReviewState) -> dict:
    system = SystemMessage(SYSTEM_PROMPT)
    messages = [system] + state["messages"]
    response = model_with_tools.invoke(messages)
    return {"messages": [response]}

def tools_node(state: ReviewState) -> dict:
    last_message = state["messages"][-1]
    tool_results = []

    for tool_call in last_message.tool_calls:
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        tool_use_id = tool_call["id"]

        try:
            result = tool_map[tool_name].invoke(tool_args)
        except Exception as e:
            result = f"Error: {str(e)}"

        tool_results.append(ToolMessage(
            content=str(result),
            tool_call_id=tool_use_id,
        ))

    return {"messages": tool_results}

def should_continue(state: ReviewState) -> str:
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        return "tools"
    return END

# 构建图
graph = StateGraph(ReviewState)
graph.add_node("agent", agent_node)
graph.add_node("tools", tools_node)
graph.set_entry_point("agent")
graph.add_conditional_edges("agent", should_continue)
graph.add_edge("tools", "agent")

app = graph.compile()