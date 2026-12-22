from src.api.llm_api import ask_llm
from src.api.db_api import get_client
import src.db.aichat as aichat


def app():

    user_id = "kim"
    client = get_client()

    while True:
        question = input("Input: ")
        # 히스토리 데이터 조회 
        # user_id 히스토리만 가지고 온다
        history = aichat.list_chat(client, user_id, 10)

        prompt = f""" 
            너는 한국말을 잘하는 도우미야
            다음 질문에 대해 친절하게 답변해줘:
            {question}
            대화 히스토리는 {history} 입니다. 참고 하세요
        """
        # Dictionary
        answer = ask_llm(prompt, "gemini")
        # 데이터베이스에 저장 
        aichat.create_chat(client, user_id, question, answer["answer"], answer["model"])

        print(f"모델: {answer['model']}")
        print(f"답변: {answer['answer']}")

if __name__ == "__main__":
    app()
