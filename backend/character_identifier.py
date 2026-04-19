"""
MangaLens Character Identifier
This module uses computer vision (Groq/Llama Vision) to identify 
known manga characters and series. This allows the system to pull 
accurate 'voice profiles' and series-specific terminology.
"""

import os
import json
from groq_client import groq_chat

GROQ_KEY = os.getenv("GROQ_API_KEY")

def identify_characters(base64_img: str) -> dict:
    if not GROQ_KEY:
        # If no key, don't trigger a confirmation - just assume unknown and move on.
        return {
            "characters": [{"name_english": "unknown", "series": "unknown", "confidence": 100}],
            "panel_context": "Character Identification skipped (Local Mode)"
        }
        
    system_prompt = "You are a manga character identification expert."

    prompt = (
        "Identify the character(s) in this manga panel image. "
        "Return ONLY valid JSON in this exact shape. No markdown, no preamble:\n"
        "{\n"
        '  "characters": [\n'
        '    {\n'
        '      "name_japanese": "<japanese name or null>",\n'
        '      "name_english": "<romanized name>",\n'
        '      "series": "<manga/anime series>",\n'
        '      "confidence": <0-100>,\n'
        '      "visual_cues": ["<specific cue like six eyes, tattoos, etc>"],\n'
        '      "approximate_arc": "<story arc if determinable, else null>"\n'
        '    }\n'
        '  ],\n'
        '  "panel_context": "<brief description of scene emotion and setting>"\n'
        "}\n\n"
        "Rules:\n"
        "- Base identification strongly on distinct visual descriptors.\n"
        "- If a character cannot be identified with confidence >= 50, set confidence below 50 and name_english to 'unknown'.\n"
    )

    try:
        raw = groq_chat(system_prompt, prompt, user_image=base64_img, json_mode=True)
        if raw.strip().startswith("```json"):
            raw = raw.strip()[7:]
        if raw.strip().endswith("```"):
            raw = raw.strip()[:-3]
        return json.loads(raw.strip())
    except Exception as e:
        return {"characters": [], "panel_context": f"Failed to identify properly: {str(e)}"}

