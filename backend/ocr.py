"""
MangaLens OCR Module
Uses Groq Vision to read all Japanese text from a manga panel image.
Simple and direct — Groq reads the panel and returns the text as a string,
which we then structure into bubbles for the translation pipeline.
"""

import os
import json
import io
import base64
from PIL import Image
from groq_client import groq_chat

# Read key at call time so it picks up 'export GROQ_API_KEY=...' without a restart
def _has_groq() -> bool:
    return bool(os.getenv("GROQ_API_KEY"))

# Ensure debug_crops directory exists for inspection
_DEBUG_DIR = os.path.join(os.path.dirname(__file__), "debug_crops")
os.makedirs(_DEBUG_DIR, exist_ok=True)

# Lazy-loaded MangaOCR — only used when no Groq key
_mocr = None

def get_manga_ocr():
    global _mocr
    if _mocr is None:
        try:
            from manga_ocr import MangaOcr
            print("[MangaLens] Initializing local MangaOCR model (no-key fallback)...")
            _mocr = MangaOcr()
        except ImportError:
            print("[MangaLens] WARNING: manga-ocr not installed.")
    return _mocr


def extract_text_local_fallback(base64_img: str) -> dict:
    """No-key fallback: run local MangaOCR on the full page."""
    mocr = get_manga_ocr()
    if not mocr:
        raise RuntimeError("No OCR engine available. Set GROQ_API_KEY or install manga-ocr.")

    img = Image.open(io.BytesIO(base64.b64decode(base64_img))).convert("RGB")

    debug_path = os.path.join(_DEBUG_DIR, "full_page_fallback.png")
    try:
        img.save(debug_path)
        print(f"[MangaLens] Debug image saved: {debug_path}")
    except Exception:
        pass

    text = mocr(img).strip()
    if not text:
        return {
            "stage": "ocr",
            "error": "NO_TEXT_EXTRACTED",
            "detail": "Local MangaOCR could not detect any Japanese text in this image."
        }

    return {
        "bubbles": [{"id": 1, "text": text, "type": "speech", "reading_order": 1}],
        "panel_description": "Full-page MangaOCR scan",
        "character_count": len(text),
        "engine": "manga_ocr_local"
    }


def extract_text(base64_img: str) -> dict:
    """
    Main OCR entry point.
    Groq Vision reads the image and extracts all Japanese text,
    returning it structured as a list of speech bubbles.
    Falls back to local MangaOCR if no API key is set.
    """
    if not _has_groq():
        print("[MangaLens] OCR: No GROQ_API_KEY — using local MangaOCR fallback")
        try:
            return extract_text_local_fallback(base64_img)
        except Exception as e:
            return {"stage": "ocr", "error": "NO_TEXT_EXTRACTED", "detail": str(e)}

    print("[MangaLens] OCR: Using Groq Vision")

    # Simple direct prompt — no over-engineering, just tell Groq what to do
    system_prompt = "You are an expert in reading Japanese manga. Extract the text exactly as it appears."

    prompt = (
        "This is a manga panel. Read all the Japanese text in every speech bubble, narration box, and caption.\n\n"
        "VERTICAL TEXT RULES (very important):\n"
        "- Japanese manga text is written vertically, in columns.\n"
        "- Within each bubble, columns are read RIGHT to LEFT.\n"
        "- Within each column, characters are read TOP to BOTTOM.\n"
        "- Between bubbles, the reading order for the whole panel is also RIGHT to LEFT.\n\n"
        "Return ONLY a JSON object — no markdown fences, no explanation:\n"
        '{"bubbles": [{"id": 1, "text": "日本語テキスト", "type": "speech", "reading_order": 1}], '
        '"panel_description": "brief description", "character_count": 5}'
    )

    try:
        raw = groq_chat(system_prompt, prompt, user_image=base64_img, json_mode=False)
        print(f"[MangaLens] Groq raw response ({len(raw)} chars): {raw[:300]}")

        # Extract JSON from response
        text = raw.strip()
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()
        start = text.find("{")
        end = text.rfind("}") + 1
        if start != -1 and end > start:
            text = text[start:end]

        data = json.loads(text)
        bubbles = data.get("bubbles", [])
        valid_bubbles = [b for b in bubbles if b.get("text", "").strip()]

        print(f"[MangaLens] Extracted {len(valid_bubbles)} bubbles:")
        for b in valid_bubbles:
            print(f"  - [{b.get('reading_order')}] {b.get('text', '')}")

        if not valid_bubbles:
            print("[MangaLens] Groq returned no text. Trying local fallback...")
            return extract_text_local_fallback(base64_img)

        valid_bubbles.sort(key=lambda b: b.get("reading_order", 999))
        return {
            "bubbles": valid_bubbles,
            "panel_description": data.get("panel_description", ""),
            "character_count": sum(len(b.get("text", "")) for b in valid_bubbles),
            "engine": "groq_vision"
        }

    except Exception as e:
        print(f"[MangaLens] Groq Vision failed: {e}. Trying local fallback...")
        try:
            return extract_text_local_fallback(base64_img)
        except Exception as fe:
            return {"stage": "ocr", "error": "NO_TEXT_EXTRACTED", "detail": f"Groq: {e} | Local: {fe}"}
