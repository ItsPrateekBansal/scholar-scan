import os
import re
import time
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

NVIDIA_API_BASE = "https://integrate.api.nvidia.com/v1"
MODEL = "nvidia/nemotron-3-super-120b-a12b"

_client = None

def _get_client():
    global _client
    if _client is None:
        api_key = os.getenv("NVIDIA_API_KEY")
        if not api_key:
            raise ValueError("NVIDIA_API_KEY not set in environment variables")
        _client = OpenAI(base_url=NVIDIA_API_BASE, api_key=api_key)
    return _client


def _strip_code_fences(text: str) -> str:
    text = text.strip()
    text = re.sub(r'^```(?:json)?\s*\n?', '', text)
    text = re.sub(r'\n?```\s*$', '', text)
    return text.strip()


def call_nemotron(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.7,
    max_tokens: int = 2048,
) -> str:
    client = _get_client()
    max_retries = 3
    backoff = 1

    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            content = response.choices[0].message.content
            return _strip_code_fences(content)
        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "rate" in error_str.lower():
                if attempt < max_retries - 1:
                    time.sleep(backoff)
                    backoff *= 2
                    continue
            if attempt < max_retries - 1:
                time.sleep(backoff)
                backoff *= 2
                continue
            raise


def call_nemotron_json(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.5,
    max_tokens: int = 4096,
) -> dict | list:
    raw = call_nemotron(system_prompt, user_prompt, temperature, max_tokens)
    # Try to extract JSON from response
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Try to find JSON object or array in the text
        match = re.search(r'(\{[\s\S]*\}|\[[\s\S]*\])', raw)
        if match:
            return json.loads(match.group(1))
        raise ValueError(f"Could not parse JSON from response: {raw[:500]}")
