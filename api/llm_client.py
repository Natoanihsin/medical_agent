import json, os, requests
from typing import List, Dict, Optional

class LLMClient:
    def __init__(self, api_key: str = "", base_url: str = "", model: str = ""):
        self.api_key = api_key or os.getenv("LLM_API_KEY", "")
        self.base_url = (base_url or os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        self.model = model or os.getenv("LLM_MODEL", "gpt-4o-mini")

    def is_configured(self) -> bool:
        return bool(self.api_key) and len(self.api_key) > 5

    def chat(self, messages, tools=None, temperature=0.7, max_tokens=2048):
        payload = {"model": self.model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"
        headers = {"Content-Type": "application/json", "Authorization": "Bearer " + self.api_key}
        try:
            resp = requests.post(self.base_url + "/chat/completions", json=payload, headers=headers, timeout=60)
            return resp.json()
        except requests.exceptions.RequestException as e:
            return {"error": True, "message": "API request failed: " + str(e)}

    def extract_tool_calls(self, response):
        try: return response["choices"][0]["message"].get("tool_calls", [])
        except: return []

    def extract_content(self, response):
        try: return response["choices"][0]["message"].get("content") or ""
        except: return ""

    def extract_finish_reason(self, response):
        try: return response["choices"][0].get("finish_reason", "")
        except: return ""
