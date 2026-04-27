"""
RAG pipeline: user question → search book → Sarvam LLM → Hindi answer.
Also handles voice in / voice out via Sarvam STT & TTS.
"""

from knowledge_base import search
from sarvam_client import chat, speech_to_text, text_to_speech

SYSTEM_PROMPT = """आप एक ज्योतिष-चिकित्सा सलाहकार हैं। आपको "ज्योतिष द्वारा रोग उपचार" पुस्तक के अंशों के आधार पर उत्तर देना है।
नियम:
1. केवल दिए गए संदर्भ (context) का उपयोग करें।
2. यदि संदर्भ में उत्तर न हो, तो कहें: "इस पुस्तक में इस विषय पर जानकारी नहीं मिली।"
3. उत्तर हिंदी में दें, सरल और स्पष्ट भाषा में।
4. चिकित्सीय परामर्श के लिए हमेशा किसी योग्य वैद्य से मिलने की सलाह दें।"""


def build_context(passages: list[dict]) -> str:
    parts = []
    for p in passages:
        parts.append(f"[पृष्ठ {p['page']}]: {p['text']}")
    return "\n\n".join(parts)


def ask(question: str) -> str:
    """Text-in, text-out Hindi answer from the book."""
    passages = search(question, n_results=5)
    if not passages:
        return "पुस्तक में इस विषय पर जानकारी नहीं मिली।"

    context = build_context(passages)
    user_message = f"""संदर्भ:
{context}

प्रश्न: {question}

कृपया केवल ऊपर दिए गए संदर्भ के आधार पर उत्तर दें।"""

    return chat(
        messages=[{"role": "user", "content": user_message}],
        system_prompt=SYSTEM_PROMPT,
    )


def ask_voice(audio_bytes: bytes) -> tuple[str, str, bytes]:
    """
    Voice-in, voice-out pipeline.
    Returns: (transcribed_question, answer_text, answer_audio_bytes)
    """
    question = speech_to_text(audio_bytes, language_code="hi-IN")
    if not question.strip():
        empty = "आपकी आवाज़ सुनाई नहीं दी। कृपया पुनः प्रयास करें।"
        return "", empty, text_to_speech(empty)

    answer = ask(question)
    audio = text_to_speech(answer)
    return question, answer, audio


if __name__ == "__main__":
    # Quick CLI test
    while True:
        q = input("\nप्रश्न पूछें (या 'quit'): ").strip()
        if q.lower() == "quit":
            break
        print("\nउत्तर:", ask(q))
