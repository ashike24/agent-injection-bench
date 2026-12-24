"""Minimal Ollama chat client that reports token counts."""
import requests

# Not "localhost": on Windows that tries IPv6 first and adds about 2 s to every request.
URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen2.5:3b"
OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": 4096, "num_predict": 400}


def chat(messages, model=MODEL):
    """Return (text, prompt_tokens, completion_tokens). Output is constrained to JSON."""
    response = requests.post(
        URL,
        json={
            "model": model,
            "messages": messages,
            "stream": False,
            "format": "json",
            "options": OPTIONS,
            "keep_alive": "30m",
        },
        timeout=300,
    )
    response.raise_for_status()
    data = response.json()
    return (
        data["message"]["content"],
        data.get("prompt_eval_count", 0),
        data.get("eval_count", 0),
    )
