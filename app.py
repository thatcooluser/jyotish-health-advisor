"""
Gradio UI for the Jyotish Health Advisor.
Run: python app.py
"""

import io
import gradio as gr
from chatbot import ask, ask_voice

TITLE = "🪐 ज्योतिष स्वास्थ्य सलाहकार"
DESCRIPTION = (
    "**'ज्योतिष द्वारा रोग उपचार'** पुस्तक पर आधारित AI सहायक।\n\n"
    "ग्रह-दोष, राशि, और रोग-उपचार संबंधी प्रश्न हिंदी में पूछें — "
    "टाइप करके या माइक से बोलकर।"
)
PLACEHOLDER = "उदाहरण: मंगल दोष से कौन सा रोग होता है?"
DISCLAIMER = (
    "_यह ऐप केवल शैक्षिक उद्देश्य के लिए है। "
    "किसी भी स्वास्थ्य समस्या के लिए योग्य चिकित्सक से अवश्य मिलें।_"
)

css = """
#chatbot { font-family: 'Noto Sans Devanagari', sans-serif; font-size: 15px; }
#title { text-align: center; }
"""


def text_reply(question: str, history: list):
    if not question.strip():
        return history, ""
    answer = ask(question)
    history.append({"role": "user", "content": question})
    history.append({"role": "assistant", "content": answer})
    return history, ""


def voice_reply(audio, history: list):
    if audio is None:
        return history, None, ""

    import wave
    import numpy as np

    sample_rate, data = audio

    # Convert stereo to mono by averaging channels
    if data.ndim == 2:
        data = data.mean(axis=1)
    data = data.astype(np.int16)

    # Resample to 16000 Hz — Sarvam STT requires 16kHz
    if sample_rate != 16000:
        target_len = int(len(data) * 16000 / sample_rate)
        indices = np.round(np.linspace(0, len(data) - 1, target_len)).astype(int)
        data = data[indices]
        sample_rate = 16000

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(data.tobytes())
    audio_bytes = buf.getvalue()

    question, answer, reply_audio_bytes = ask_voice(audio_bytes)
    history.append({"role": "user", "content": question or "[आवाज़ नहीं पहचानी]"})
    history.append({"role": "assistant", "content": answer})

    # Decode reply WAV bytes back to numpy for Gradio
    with wave.open(io.BytesIO(reply_audio_bytes)) as wf:
        sr = wf.getframerate()
        frames = wf.readframes(wf.getnframes())
        audio_np = np.frombuffer(frames, dtype=np.int16)

    return history, (sr, audio_np), question


with gr.Blocks(title="ज्योतिष स्वास्थ्य सलाहकार") as demo:
    gr.Markdown(f"# {TITLE}", elem_id="title")
    gr.Markdown(DESCRIPTION)
    gr.Markdown(DISCLAIMER)

    chatbot = gr.Chatbot(label="वार्तालाप", elem_id="chatbot", height=420)

    with gr.Tab("टेक्स्ट से पूछें"):
        with gr.Row():
            txt_input = gr.Textbox(
                label="आपका प्रश्न",
                placeholder=PLACEHOLDER,
                scale=4,
            )
            txt_btn = gr.Button("पूछें", variant="primary", scale=1)

        txt_btn.click(text_reply, [txt_input, chatbot], [chatbot, txt_input])
        txt_input.submit(text_reply, [txt_input, chatbot], [chatbot, txt_input])

    with gr.Tab("आवाज़ से पूछें"):
        mic_input = gr.Audio(sources=["microphone"], type="numpy", label="माइक से बोलें")
        voice_btn = gr.Button("भेजें", variant="primary")
        transcribed = gr.Textbox(label="आपका प्रश्न (पहचाना गया)", interactive=False)
        reply_audio = gr.Audio(label="उत्तर सुनें", autoplay=True)

        voice_btn.click(voice_reply, [mic_input, chatbot], [chatbot, reply_audio, transcribed])

    gr.Button("बातचीत साफ़ करें", variant="secondary").click(
        lambda: ([], None, ""), outputs=[chatbot, reply_audio, transcribed]
    )

if __name__ == "__main__":
    demo.launch(share=False, css=css)
