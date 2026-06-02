from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from graph import app as review_graph
import json
import asyncio
from concurrent.futures import ThreadPoolExecutor

server = FastAPI()
executor = ThreadPoolExecutor()

class ReviewRequest(BaseModel):
    pr_url: str

@server.post("/api/review")
async def review(request: ReviewRequest):
    async def generate():
        try:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                executor,
                lambda: review_graph.invoke({
                    "messages": [("human", f"请帮我 review 这个 PR：{request.pr_url}")],
                    "pr_url": request.pr_url,
                    "pr_title": "",
                    "pr_description": "",
                    "owner": "",
                    "repo": "",
                    "pull_number": 0,
                    "diff": "",
                    "review_result": "",
                    "error": "",
                })
            )
            final_text = result["messages"][-1].content
            yield f"data: {json.dumps({'type': 'done', 'content': final_text}, ensure_ascii=False)}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)}, ensure_ascii=False)}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")

@server.get("/health")
async def health():
    return {"status": "ok"}