"""
MangaLens — High-Fidelity Manga Translation Pipeline
Core backend handling OCR, Context, and LLM-based translation
"""

import os
from flask import Flask, request, jsonify, Response, stream_with_context
from flask_cors import CORS

from ocr import extract_text
from refiner import refine_text
from context import analyze_context
from translate import translate

app = Flask(__name__)
CORS(app)  # Allow React frontend on localhost:5173


# Basic health check to ensure the server is reachable by the frontend
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "message": "MangaLens backend running"})


# Stage 1: Optical Character Recognition (OCR)
# This endpoint handles the raw extraction of Japanese text from an image.
@app.route("/api/ocr", methods=["POST"])
def ocr_route():
    data = request.json
    if not data or "image" not in data:
        return jsonify({"error": "Missing 'image' field (base64 string)"}), 400

    try:
        result = extract_text(data["image"])
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Stage 2: Context Analysis
# We analyze the character, scene, and text to determine linguistic nuances 
# like honorifics, speech level (keigo, archaic), and potential idioms.
@app.route("/api/context", methods=["POST"])
def context_route():
    data = request.json
    if not data or "text" not in data:
        return jsonify({"error": "Missing 'text' field"}), 400

    try:
        result = analyze_context(
            text=data["text"],
            character=data.get("character", ""),
            scene=data.get("scene", ""),
        )
        return jsonify({"context": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Stage 3: Professional Translation
# Combines the OCR text with context analysis to produce a final translation
# that balances literal meaning with cultural naturalness.
@app.route("/api/translate", methods=["POST"])
def translate_route():
    data = request.json
    if not data or "text" not in data or "context" not in data:
        return jsonify({"error": "Missing 'text' or 'context' fields"}), 400

    try:
        result = translate(
            raw_text=data["text"],
            context_analysis=data["context"],
            glossary={},
            character_profile=data.get("character_profile")
        )
        return jsonify({"translation": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Full Pipeline (Convenience Endpoint)
# Allows running OCR, Context, and Translation in a single blocking request.
@app.route("/api/pipeline", methods=["POST"])
def pipeline_route():
    """Run all 3 stages in one request. Accepts image (base64) or text directly."""
    data = request.json
    character = data.get("character", "")
    scene = data.get("scene", "")

    try:
        # Stage 1
        if "image" in data:
            ocr_result = extract_text(data["image"])
            text = ocr_result["text"]
        elif "text" in data:
            text = data["text"]
            ocr_result = {"text": text, "engine": "direct_input", "char_count": len(text)}
        else:
            return jsonify({"error": "Provide 'image' or 'text'"}), 400

        # Stage 2
        context_result = analyze_context(text, character, scene)

        # Stage 3
        translation_result = translate(text, context_result, {}, None)

        return jsonify({
            "ocr": ocr_result,
            "context": context_result,
            "translation": translation_result,
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# SSE Streaming Pipeline
# This is the advanced pipeline that streams results back to the frontend
# as they happen (OCR -> Character ID -> Context -> Translation).
# It supports an 'asynchronous' flow where the frontend can confirm a 
# character's identity before the translation proceeds.
import uuid
from threading import Event
import concurrent.futures
from character_identifier import identify_characters
from character_voices import get_character_profile, synthesize_voice_profile
from groq_client import groq_chat

PENDING_PIPELINES = {}

@app.route("/api/confirm-character", methods=["POST"])
def confirm_character_route():
    data = request.json
    pid = data.get("pipeline_id")
    if pid in PENDING_PIPELINES:
        PENDING_PIPELINES[pid]["character_name"] = data.get("character_name")
        PENDING_PIPELINES[pid]["series"] = data.get("series", "")
        PENDING_PIPELINES[pid]["event"].set()
        return jsonify({"status": "resumed"})
    return jsonify({"error": "not found"}), 404

@app.route("/api/warm-cache", methods=["POST"])
def warm_cache_route():
    data = request.json
    characters = data.get("characters", [])
    
    def generate():
        import json
        for char in characters:
            try:
                prof = synthesize_voice_profile(char, "Jujutsu Kaisen", None, groq_chat)
                status = "cached" if prof else "failed"
                yield f"data: {json.dumps({'character': char, 'status': status})}\n\n"
            except Exception:
                yield f"data: {json.dumps({'character': char, 'status': 'failed'})}\n\n"
    return Response(stream_with_context(generate()), mimetype="text/event-stream")

@app.route("/api/pipeline/stream", methods=["POST"])
def pipeline_stream_route():
    data = request.json
    
    def generate():
        import json
        try:
            image = data.get("image")
            text = data.get("text")
            
            ocr_result = None
            char_id_result = None
            
            if image:
                with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
                    ocr_future = executor.submit(extract_text, image)
                    char_future = executor.submit(identify_characters, image)
                    
                    ocr_result = ocr_future.result()
                    char_id_result = char_future.result()
                    
                if ocr_result.get("error"):
                    yield f"data: {json.dumps({'event': 'pipeline_error', 'data': {'stage': 'ocr', 'error': ocr_result.get('error'), 'detail': ocr_result.get('detail', '')}})}\n\n"
                    return
                
                bubbles = ocr_result.get("bubbles", [])
                yield f"data: {json.dumps({'event': 'ocr_complete', 'data': {'bubbles': bubbles, 'character_count': ocr_result.get('character_count', 0)}})}\n\n"
                
                chars = char_id_result.get("characters", [])
                best_char = chars[0] if chars else {"confidence": 0, "name_english": "unknown"}
                
                # Only ask for confirmation if we are actually in a "Vision Mode" (have API key)
                # and the confidence is low. 
                has_groq = os.getenv("GROQ_API_KEY") is not None
                if best_char.get("confidence", 0) >= 80 or not has_groq:
                    if has_groq:
                        yield f"data: {json.dumps({'event': 'character_identified', 'data': best_char})}\n\n"
                    character_name = best_char.get("name_english")
                    series = best_char.get("series")
                else:
                    pid = str(uuid.uuid4())
                    evt = Event()
                    PENDING_PIPELINES[pid] = {"event": evt}
                    yield f"data: {json.dumps({'event': 'character_confirm_needed', 'data': {'candidates': chars, 'pipeline_id': pid, 'message': 'Confirm character identity to continue.'}})}\n\n"
                    
                    evt.wait(timeout=300)
                    resumed_data = PENDING_PIPELINES.pop(pid, {})
                    character_name = resumed_data.get("character_name")
                    series = resumed_data.get("series")
            else:
                if not text:
                    yield f"data: {json.dumps({'event': 'pipeline_error', 'data': {'stage': 'request', 'error': 'NO_INPUT', 'detail': 'Provide image or text'}})}\n\n"
                    return
                bubbles = [{"text": text, "reading_order": 1}]
                character_name = None
                series = None
                yield f"data: {json.dumps({'event': 'ocr_complete', 'data': {'bubbles': bubbles, 'character_count': len(text)}})}\n\n"
                
            glossary = {"領域展開": {"expected_en": "Domain Expansion", "canon_source": "Jujutsu Kaisen"}}
            
            for bubble in bubbles:
                b_text = bubble.get("text", "")
                b_id = bubble.get("id", bubble.get("reading_order", 0))
                
                # Linguistic Refinement (Lvl 1 - Japanese Proofreading)
                # This fixes OCR noise before context and translation
                b_text = refine_text(b_text)
                
                # Context Analysis
                context_result = analyze_context(b_text, character_name, "")
                yield f"data: {json.dumps({'event': 'context_complete', 'data': {'bubble_id': b_id, **context_result}})}\n\n"
                
                # Voice Profile Resolution
                profile = get_character_profile(character_name, series, None, groq_chat)
                yield f"data: {json.dumps({'event': 'voice_profile_loaded', 'data': {'bubble_id': b_id, 'character': character_name, 'source': profile.get('source', 'none')}})}\n\n"
                
                # Translation Engine
                translation_result = translate(b_text, context_result, glossary, profile)
                yield f"data: {json.dumps({'event': 'translation_complete', 'data': {'bubble_id': b_id, **translation_result}})}\n\n"
                
                warnings = translation_result.get("glossary_violations", [])
                if warnings:
                    yield f"data: {json.dumps({'event': 'glossary_warnings', 'data': warnings})}\n\n"
                    
            yield f"data: {json.dumps({'event': 'pipeline_complete', 'data': {'success': True}})}\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'event': 'pipeline_error', 'data': {'stage': 'unknown', 'error': 'UNEXPECTED_ERROR', 'detail': str(e)}})}\n\n"

    return Response(stream_with_context(generate()), mimetype="text/event-stream")


if __name__ == "__main__":
    print("\n🈴 MangaLens  Backend")
    print("-" * 35)
    print("Mode: Hybrid (Local MangaOCR + optional Groq Vision)")
    print("If GROQ_API_KEY is not set, we will use local scan-only OCR.")
    print("Check README.md for optimization tips.\n")
    # Using port 5001 to avoid common conflicts with macOS AirPlay (port 5000)
    app.run(port=5001, debug=True, threaded=True)

