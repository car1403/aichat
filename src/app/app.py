from src.api.llm_api import ask_llm

def app():

    while True:
        question = input("Input: ")
        prompt = f""" 
            너는 한국말을 잘하는 도우미야
            다음 질문에 대해 친절하게 답변해줘:
            {question}
        """
        answer = ask_llm(prompt, "gemini")
        print(f"답변: {answer}")

if __name__ == "__main__":
    app()