"""
Quick diagnostic — tests Sarvam STT with a synthetic WAV file.
Run: python test_stt.py
"""

import io, os, struct, wave
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("SARVAM_API_KEY", "")
print(f"API key loaded: {'YES ✓' if API_KEY else 'NO ✗ — check .env'}")

# Build a 1-second silent WAV (16kHz, mono, 16-bit) — minimal valid audio
def make_silent_wav(duration_sec=1, sample_rate=16000) -> bytes:
    n_samples = sample_rate * duration_sec
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * n_samples)
    return buf.getvalue()

wav_bytes = make_silent_wav()
print(f"WAV size: {len(wav_bytes)} bytes")

for model in ["saaras:v3", "saarika:v2.5"]:
    print(f"\n--- Testing model: {model} ---")
    resp = requests.post(
        "https://api.sarvam.ai/speech-to-text",
        headers={"api-subscription-key": API_KEY},
        files={"file": ("audio.wav", wav_bytes, "audio/wav")},
        data={"model": model, "language_code": "hi-IN"},
        timeout=30,
    )
    print(f"Status: {resp.status_code}")
    print(f"Response: {resp.text[:500]}")
