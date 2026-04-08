import requests
from config.settings import MODEL, SYSTEM_PROMPT
from core.memory import get_current_dir, get_last_file, get_location


def call_llm(user_input: str):
    url = "http://localhost:11434/api/generate"

    context = f"""
Memory:
- current_dir: {get_current_dir()}
- last_file: {get_last_file()}
- location: {get_location()}
"""

    prompt = SYSTEM_PROMPT + context + f"\nUser: {user_input}"

    res = requests.post(url, json={
        "model": MODEL,
        "prompt": prompt,
        "stream": False
    })

    return res.json()["response"]