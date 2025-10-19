import json
from langchain_ollama import OllamaLLM

llm = OllamaLLM(model="llama2")  # local model

def parse_instruction(command: str):
    """
    Converts a natural language command to structured JSON for browser automation.
    """
    prompt = f"""
    Convert the following command to JSON ONLY (no extra text):
    "{command}"

    JSON format:
    {{
        "action": "search",
        "website": "example.com",
        "query": "...",
        "limit": 5
    }}
    """
    response = llm.invoke(prompt)

    try:
        start = response.find("{")
        end = response.rfind("}") + 1
        if start != -1 and end != -1:
            return json.loads(response[start:end])
        else:
            return None
    except Exception as e:
        print("JSON parse error:", e)
        return None
#999999999999999999999999999999999999999999999999999999999999999999999999999999