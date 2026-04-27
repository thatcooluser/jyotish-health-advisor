"""
Thin wrapper around Sarvam AI REST APIs.
Docs: https://docs.sarvam.ai
"""

import base64
import os
import re
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.sarvam.ai"
HEADERS = {"api-subscription-key": os.getenv("SARVAM_API_KEY", "")}


# ---------------------------------------------------------------------------
# Speech-to-Text  (Saaras)
# ---------------------------------------------------------------------------

def speech_to_text(audio_bytes: bytes, language_code: str = "hi-IN") -> str:
    """Convert Hindi audio bytes (wav/mp3) to text."""
    files = {"file": ("audio.wav", audio_bytes, "audio/wav")}
    data = {
        "model": "saaras:v3",
        "language_code": language_code,
    }
    resp = requests.post(f"{BASE_URL}/speech-to-text", headers=HEADERS, files=files, data=data, timeout=30)
    resp.raise_for_status()
    return resp.json().get("transcript", "")


# ---------------------------------------------------------------------------
# Text-to-Speech  (Bulbul)
# ---------------------------------------------------------------------------

def text_to_speech(text: str, language_code: str = "hi-IN", speaker: str = "anushka") -> bytes:
    """Convert Hindi text to WAV audio bytes."""
    payload = {
        "inputs": [text[:500]],   # API limit per call
        "target_language_code": language_code,
        "speaker": speaker,
        "model": "bulbul:v2",
        "enable_preprocessing": True,
    }
    resp = requests.post(f"{BASE_URL}/text-to-speech", headers={**HEADERS, "Content-Type": "application/json"},
                         json=payload, timeout=30)
    resp.raise_for_status()
    audios = resp.json().get("audios", [])
    if not audios:
        return b""
    return base64.b64decode(audios[0])


# ---------------------------------------------------------------------------
# Translation
# ---------------------------------------------------------------------------

def translate(text: str, source: str = "hi-IN", target: str = "en-IN") -> str:
    """Translate between Indian languages."""
    payload = {
        "input": text,
        "source_language_code": source,
        "target_language_code": target,
        "model": "mayura:v1",
        "enable_preprocessing": False,
    }
    resp = requests.post(f"{BASE_URL}/translate", headers={**HEADERS, "Content-Type": "application/json"},
                         json=payload, timeout=30)
    resp.raise_for_status()
    return resp.json().get("translated_text", text)


# ---------------------------------------------------------------------------
# Chat / LLM  (Sarvam-2B via OpenAI-compatible endpoint)
# ---------------------------------------------------------------------------

def chat(messages: list[dict], system_prompt: str = "") -> str:
    """Call Sarvam's chat completions endpoint."""
    payload = {
        "model": "sarvam-m",
        "messages": [{"role": "system", "content": system_prompt}] + messages if system_prompt else messages,
        "max_tokens": 512,
        "temperature": 0.3,
    }
    resp = requests.post(
        f"{BASE_URL}/v1/chat/completions",
        headers={**HEADERS, "Content-Type": "application/json"},
        json=payload,
        timeout=60,
    )
    resp.raise_for_status()
    content = resp.json()["choices"][0]["message"]["content"]
    content = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL)
    return content.strip()
