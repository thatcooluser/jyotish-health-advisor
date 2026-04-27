"""
Quick diagnostic — tests Sarvam TTS API model names.
Run: python test_tts.py
"""

import os, requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("SARVAM_API_KEY", "")
HEADERS = {"api-subscription-key": API_KEY, "Content-Type": "application/json"}

for model in ["bulbul:v1", "bulbul:v2"]:
    resp = requests.post(
        "https://api.sarvam.ai/text-to-speech",
        headers=HEADERS,
        json={
            "inputs": ["नमस्ते"],
            "target_language_code": "hi-IN",
            "speaker": "meera",
            "model": model,
        },
        timeout=20,
    )
    print(f"{model}: {resp.status_code} — {resp.text[:300]}")
