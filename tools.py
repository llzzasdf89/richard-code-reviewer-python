# github相关工具
import re
from github import Github
from langchain_core.tools import tool
from dotenv import load_dotenv
import os

load_dotenv()

def get_github_client():
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise ValueError("缺少 GITHUB_TOKEN 环境变量")
    return Github(token)

def parse_pr_url(url: str) -> tuple[str, str, int]:
    """解析 PR 链接，返回 (owner, repo, pull_number)"""
    match = re.match(r'https://github\.com/([^/]+)/([^/]+)/pull/(\d+)', url)
    if not match:
        raise ValueError(f"无效的 GitHub PR 链接：{url}")
    return match.group(1), match.group(2), int(match.group(3))

@tool
def get_pr_info(pr_url: str) -> str:
    """获取 GitHub PR 的基本信息，包括标题、描述、作者等"""
    g = get_github_client()
    owner, repo, pull_number = parse_pr_url(pr_url)
    pr = g.get_repo(f"{owner}/{repo}").get_pull(pull_number)
    return f"""
标题：{pr.title}
作者：{pr.user.login}
描述：{pr.body or '（无描述）'}
变更文件数：{pr.changed_files}
新增行数：{pr.additions}
删除行数：{pr.deletions}
"""

@tool
def get_pr_diff(pr_url: str) -> str:
    """获取 GitHub PR 的代码变更 diff"""
    import requests
    owner, repo, pull_number = parse_pr_url(pr_url)
    token = os.getenv("GITHUB_TOKEN")
    response = requests.get(
        f"https://api.github.com/repos/{owner}/{repo}/pulls/{pull_number}",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github.v3.diff",
        }
    )
    diff = response.text[:12000]
    return diff

@tool
def post_review_comment(pr_url: str, comment: str) -> str:
    """把 review 意见发布到 GitHub PR 评论"""
    g = get_github_client()
    owner, repo, pull_number = parse_pr_url(pr_url)
    pr = g.get_repo(f"{owner}/{repo}").get_pull(pull_number)
    pr.create_issue_comment(f"## 🤖 AI Code Review\n\n{comment}")
    return "评论发布成功"