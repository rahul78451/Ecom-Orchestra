"""Web server: serves the live page and streams the agents' conversation.
Run:  uvicorn server:app --reload --port 8000     then open http://localhost:8000
"""
import json
import os

from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from agent_chat import run, SAMPLE_PRODUCT, SAMPLE_REVIEWS

app = FastAPI(title="EcomOrchestra live")
HERE = os.path.dirname(os.path.abspath(__file__))
app.mount("/static", StaticFiles(directory=os.path.join(HERE, "static")), name="static")


class Body(BaseModel):
    product: dict | None = None
    reviews: list[str] | None = None


def pick_llm():
    if os.getenv("ECOM_MOCK"):          # test mode, no Gemini calls
        from tests.test_mock import mock_llm
        return mock_llm
    return None


@app.get("/")
def home():
    return FileResponse(os.path.join(HERE, "static", "index.html"))


@app.get("/sample")
def sample():
    return {"product": SAMPLE_PRODUCT, "reviews": SAMPLE_REVIEWS}


@app.post("/run")
def run_agents(body: Body):
    product = {**SAMPLE_PRODUCT, **(body.product or {})}
    reviews = [r.strip() for r in (body.reviews or SAMPLE_REVIEWS) if r.strip()]

    def stream():
        try:
            for ev in run(product, reviews, pick_llm()):
                yield f"data: {json.dumps(ev, ensure_ascii=False)}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'text': str(e)})}\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})