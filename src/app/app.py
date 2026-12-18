from fastapi import FastAPI
from src.model.ChatModel import ChatModel

app = FastAPI(title="AI Chat")

@app.get("/health")
def health():
    return {"status":"ok"}

@app.post("/chat")
def chat(chat_model: ChatModel):
    """  사용자는 사용자 ID와 질문을 입력 한다.  """
    
    
    return {"question": chat_model.question}


