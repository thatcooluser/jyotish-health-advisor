# ज्योतिष स्वास्थ्य सलाहकार
### Jyotish Health Advisor

A Hindi-first AI chatbot that answers questions about Vedic astrology-based health remedies, grounded in the book **"ज्योतिष द्वारा रोग उपचार"** (Jyotish Dwara Rog Upchar) by Prem Kumar Sharma.

Ask questions by typing or speaking in Hindi — get answers sourced directly from the book.

---

## Features

- **Voice input** — speak your question in Hindi (Sarvam STT: `saaras:v3`)
- **Voice output** — hear the answer read aloud in Hindi (Sarvam TTS: `bulbul:v2`)
- **RAG pipeline** — answers are grounded in the book, not hallucinated
- **Hindi OCR** — scanned PDF extracted using Tesseract with Hindi language support
- **Semantic search** — ChromaDB + multilingual sentence embeddings
- **Gradio UI** — runs locally in your browser

---

## Tech Stack

| Component | Technology |
|---|---|
| Speech-to-Text | Sarvam AI `saaras:v3` |
| Text-to-Speech | Sarvam AI `bulbul:v2` |
| LLM | Sarvam AI `sarvam-m` |
| Vector store | ChromaDB (local) |
| Embeddings | `paraphrase-multilingual-MiniLM-L12-v2` |
| OCR | Tesseract (`hin+eng`) via `pytesseract` |
| UI | Gradio 6 |

---

## Prerequisites

- Python 3.11 or 3.13
- Tesseract with Hindi language pack
- A free [Sarvam AI](https://sarvam.ai) API key

Install system dependencies (macOS):

```bash
brew install tesseract tesseract-lang poppler
```

---

## Setup

**1. Clone the repo**

```bash
git clone <your-repo-url>
cd jyotish_health_advisor
```

**2. Create a virtual environment**

```bash
/opt/homebrew/bin/python3.13 -m venv venv
source venv/bin/activate
```

**3. Install Python dependencies**

```bash
pip install -r requirements.txt
pip install pytesseract pdf2image
```

**4. Add your API key**

```bash
cp .env.example .env
# Edit .env and paste your Sarvam AI API key
```

**5. Add the book PDF**

Place the PDF at:
```
../PycharmProjects/Books Hindi Chikitsa/Hindi ज्योतिष द्वारा रोग उपचार.pdf
```

Or update the `PDF_PATH` in `pdf_extractor.py` to match your local path.

---

## First-time indexing

Run these once to extract text and build the search index:

```bash
# OCR all 205 pages — takes ~5-10 minutes
python pdf_extractor.py

# Build ChromaDB vector index
python knowledge_base.py
```

---

## Run the app

```bash
python app.py
```

Open [http://127.0.0.1:7860](http://127.0.0.1:7860) in your browser.

---

## Project Structure

```
jyotish_health_advisor/
├── app.py               # Gradio UI (text + voice tabs)
├── chatbot.py           # RAG pipeline
├── knowledge_base.py    # ChromaDB index builder and searcher
├── pdf_extractor.py     # OCR-based PDF text extractor
├── sarvam_client.py     # Sarvam AI API wrappers (STT, TTS, Chat)
├── requirements.txt
├── setup.sh             # One-click setup script
├── test_stt.py          # Diagnostic: test STT API
├── test_tts.py          # Diagnostic: test TTS API
├── test_chat.py         # Diagnostic: test Chat API
├── .env.example         # API key template
└── .gitignore
```

> `book_chunks.json` and `chroma_db/` are generated locally and excluded from git.

---

## Example questions

- मंगल दोष से कौन सा रोग होता है?
- शनि की महादशा में कौन से उपाय करें?
- मेष राशि वालों को कौन सी बीमारी होती है?
- गुरु ग्रह के उपाय क्या हैं?

---

## Disclaimer

This app is for **educational purposes only**. It is based on traditional Vedic astrology texts and does not constitute medical advice. Always consult a qualified medical professional for health concerns.
