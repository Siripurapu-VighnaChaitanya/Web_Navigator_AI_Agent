from langchain_ollama import OllamaLLM

llm = OllamaLLM(model="llama2")
response = llm.invoke("Summarize the benefits of Python in one sentence.")
print("LLM Response:", response)
#9999999999999999999999999999999999999999999999999999999999