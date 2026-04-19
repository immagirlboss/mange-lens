# MangaLens

A manga translation pipeline that extracts Japanese text from panel images and produces context-aware English translations, preserving character voice, register, and series-specific terminology.

---

## How it works

Input is a manga panel image. The pipeline runs in four stages:

1. **OCR** — Groq Vision reads all speech bubbles in right-to-left reading order.
2. **Refine** — A fast LLM pass corrects OCR noise (misread kanji, broken particles) before analysis.
3. **Context** — MeCab identifies pronouns and register deterministically. Groq adds idiom and cultural context. MeCab overrides the LLM when confident.
4. **Translate** — A dynamic prompt is built from the context output and character voice profile. Groq produces a literal gloss and a culturalized translation with a translator note.

Results stream to the UI bubble-by-bubble via SSE.

Without a Groq API key, the app falls back to local MangaOCR for extraction only.

---

## Setup

**Requirements:** Python 3.9+, Node.js 18+, MeCab (`brew install mecab`)

```bash
# Backend
cd backend
pip install -r requirements.txt
export GROQ_API_KEY=your_key   # optional, but enables all AI features
python server.py               # runs on :5001

# Frontend
cd frontend
npm install
npm run dev                    # runs on :5173
```

---

## Project structure

```
backend/
  server.py              Flask SSE orchestrator
  ocr.py                 Groq Vision OCR + local fallback
  refiner.py             OCR proofreader
  context.py             MeCab + LLM context analysis
  tokenizer.py           MeCab wrapper
  translate.py           Translation engine
  character_identifier.py  Vision-based character ID
  character_voices.py    Per-character English voice profiles
  groq_client.py         Groq API client with retry logic
  glossary.json          Canonical term dictionary

frontend/src/
  App.jsx                React UI
  api.js                 SSE stream handler
```

---

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React (Vite), Vanilla CSS |
| Backend | Flask, Python 3.9 |
| Vision / LLM | Groq Cloud — Llama 4 Scout (vision), Llama 3.3 70B (text) |
| NLP | MeCab + UniDic |
| Local OCR | manga-ocr (fallback only) |

