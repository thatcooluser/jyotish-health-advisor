"""
Quick diagnostic — tests Sarvam Chat API model names.
Run: python test_chat.py
"""

import os, requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("SARVAM_API_KEY", "")
print(f"API key loaded: {'YES ✓' if API_KEY else 'NO ✗'}\n")

HEADERS = {
    "api-subscription-key": API_KEY,
    "Content-Type": "application/json",
}

# First check what models are listed
print("--- Available models ---")
resp = requests.get("https://api.sarvam.ai/v1/models", headers=HEADERS, timeout=15)
print(f"Status: {resp.status_code}")
print(resp.text[:1000])

# Try a minimal chat call with candidate model names
print("\n--- Testing chat models ---")
for model in ["sarvam-m", "sarvam-2b-v0.5", "sarvam-2b", "Sarvam-2B"]:
    resp = requests.post(
        "https://api.sarvam.ai/v1/chat/completions",
        headers=HEADERS,
        json={
            "model": model,
            "messages": [{"role": "user", "content": "नमस्ते"}],
            "max_tokens": 20,
        },
        timeout=20,
    )
    print(f"{model}: {resp.status_code} — {resp.text[:200]}")
