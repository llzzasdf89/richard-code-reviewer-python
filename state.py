# 节点之间State定义
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class ReviewState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages] ##自定义写Message的时候，必须要用Annotated标注，否则新的消息记录只会覆盖原消息记录，而不会append进入原消息记录
    pr_url: str                  # 当前 review 的 PR 链接
    pr_title: str                # PR 标题
    pr_description: str          # PR 描述
    owner: str                   # 仓库 owner
    repo: str                    # 仓库名
    pull_number: int             # PR 编号
    diff: str                    # 原始 diff 文本
    review_result: str           # 最终 review 结果
    error: str                   # 错误信息