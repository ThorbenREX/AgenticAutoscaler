from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate


def connect_to_local_model(modelname) -> OllamaLLM:
    model = OllamaLLM(model=modelname)
    if(model == None):
        raise Exception("Couldn't connect to local model")
    return model


def test_model(modelname) -> str:
    model = connect_to_local_model(modelname)

    prompt_template = """Sort the following numbers by ascending order: {numbers}"""
    numbers = "6, 4, 9, 1, 5, 2, 0"
    prompt = ChatPromptTemplate.from_template(prompt_template)
    prompt = prompt.invoke({'numbers': numbers})

    answer = model.invoke(prompt)
    return answer
