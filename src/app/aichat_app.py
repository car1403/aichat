from fastapi import FastAPI
from src.api.llm_api import ask_llm
from src.model.AiChatModel import AiChatModel
import src.db.aichat as aichat

app = FastAPI(title="AI Chat", description="AI Chat 입니다.")


@app.post("/chat", tags=["AI 채팅"])
def chat(chat_model: AiChatModel):
    """  사용자는 사용자 ID와 질문을 입력 한다.  """

    history = aichat.list_chat(chat_model.user_id, 15)

    prompt = f""" 
        너는 한국말을 잘하는 도우미야
        다음 질문에 대해 친절하게 답변해줘:
        {chat_model.question}
        지금 까지 대화 내용은 다음과 같아: {history}
    """

    answer = ask_llm(prompt, "gemini")
    aichat.create_chat(
                        chat_model.user_id, 
                        chat_model.question,
                        answer["answer"],
                        answer["model"]
                       )
    return answer["answer"]


