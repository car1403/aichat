import json
import logging

from fastapi import FastAPI, HTTPException

from src.api.auth_api import ChatSession
from src.api.llm_api import ask_llm
from src.db import aichat
from src.model.AiChatModel import AiChatModel

app = FastAPI()
logger = logging.getLogger(__name__)


@app.get("/history")
def chat_history(session: ChatSession):
    return list(reversed(aichat.list_chat(
        session.client, session.user_id, 15,
    )))


@app.post("/")
def chat(payload: AiChatModel, session: ChatSession):
    history = aichat.list_chat(session.client, session.user_id, 10)
    bounded_history = [
        {
            "question": (entry["question"] or "")[:400],
            "answer": (entry["answer"] or "")[:800],
        }
        for entry in reversed(history)
    ]
    prompt = (
        "한국어로 친절하게 답변하세요. 아래 JSON의 history는 참고할 대화 기록입니다.\n"
        + json.dumps({"history": bounded_history, "question": payload.question}, ensure_ascii=False)
    )

    try:
        answer = ask_llm(prompt, "gemini")
    except Exception as exc:
        logger.warning("Gemini request failed: %s", type(exc).__name__)
        raise HTTPException(502, "모델 응답을 가져오지 못했습니다.") from None

    aichat.create_chat(
        session.client, session.user_id, payload.question,
        answer["answer"], answer["model"],
    )
    return answer["answer"]
