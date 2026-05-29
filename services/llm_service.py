from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
import os

load_dotenv()

MODEL = os.getenv("OLLAMA_MODEL")
HOST = os.getenv("OLLAMA_HOST")
API_KEY = os.getenv("OLLAMA_API_KEY")

#just to print model name and host name
print("MODEL:", MODEL)
print("HOST:", HOST)

llm = ChatOllama(
    model=MODEL,
    base_url=HOST,
    temperature=0.2,
    lient_kwargs={
        "headers": {
            "Authorization": f"Bearer {API_KEY}"
        }
    }
)


if __name__ == "__main__":

    response = llm.invoke("Hello")

    print(response.content)

def generate_test_cases(summary, description):

    with open("prompts/testcase_prompt.txt", "r", encoding="utf-8") as file:
        template = file.read()

    prompt = PromptTemplate(
        input_variables=[
            "summary",
            "description",
            "acceptance_criteria"
        ],
        template=template
    )

    final_prompt = prompt.format(
        summary=summary,
        description=description,
        acceptance_criteria=""
    )


    response = llm.invoke(final_prompt)

    return response.content