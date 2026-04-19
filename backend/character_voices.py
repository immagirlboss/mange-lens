"""
Character Voice Profile Module
Resolves voice profile by Cache -> Synthesis -> Fallback -> None
"""

import os
import json

HARDCODED_FALLBACKS = {
    "gojo satoru": {
        "english_register": "casual, cocky, rhetorical questions, talks down to opponents",
        "avoid": ["formal phrasing", "overly polite constructions", "hedging language"],
        "signature_patterns": ["rhetorical questions", "sentence fragments", "overconfident assertions"],
        "cultural_notes": "Gojo's confidence is absolute — never hedge his lines"
    },
    "ryomen sukuna": {
        "english_register": "archaic, imperious, contemptuous, classical diction",
        "avoid": ["modern slang", "contractions", "any deference or softening"],
        "signature_patterns": ["archaic diction", "commands not requests", "contemptuous address"],
        "cultural_notes": "Sukuna uses classical Japanese (文語) — English must feel ancient and superior"
    },
    "yuji itadori": {
        "english_register": "earnest, direct, modern teenage speech",
        "avoid": ["overly formal language", "complex vocabulary", "cynicism"],
        "signature_patterns": ["short direct sentences", "emotional directness", "physical action focus"],
        "cultural_notes": "Yuji is guileless — his lines should never sound calculated"
    },
    "kento nanami": {
        "english_register": "formal, measured, businesslike, dry understated humor",
        "avoid": ["slang", "contractions", "exclamations", "casual filler words"],
        "signature_patterns": ["complete sentences", "precise word choice", "understated emotion"],
        "cultural_notes": "Nanami's formality is a personality trait, not just politeness"
    }
}

CACHE_FILE = os.path.join(os.path.dirname(__file__), 'voice_cache.json')

def load_cache():
    try:
        with open(CACHE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}

def save_cache(cache):
    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

def synthesize_voice_profile(character_name, series, arc, groq_chat_func):
    prompt = f"""You are a manga translation expert. Generate an English voice profile
for this character to guide translation decisions.

Character: {character_name}
Series: {series}
Story Arc / Context: {arc or 'general'}

Return ONLY valid JSON, no preamble, no markdown:
{{
  "english_register": "<tone and style in English>",
  "avoid": ["<things that would break their voice>"],
  "signature_patterns": ["<speech patterns unique to this character>"],
  "cultural_notes": "<translation-specific notes>",
  "example_lines": ["<1-2 example English lines that capture their voice>"],
  "confidence": <0-100>
}}

Base this entirely on the character's established speech patterns in the
original Japanese. Consider: formality level, vocabulary range, emotional
expression style, use of archaic or dialect speech, how they address others.
If you do not know this character well enough, set confidence below 40."""

    raw = groq_chat_func("Generate character voice profile.", prompt, json_mode=True)
    try:
        if raw.strip().startswith("```json"):
            raw = raw.strip()[7:]
        if raw.strip().endswith("```"):
            raw = raw.strip()[:-3]
        parsed = json.loads(raw.strip())
        if parsed.get("confidence", 0) >= 60:
            return parsed
        return None
    except Exception:
        return None

def get_character_profile(character_name, series, arc, groq_chat_func, force_refresh=False):
    if not character_name or str(character_name).lower() == "unknown":
        return {"source": "none"}
        
    cache = load_cache()
    key = f"{str(character_name).lower()}::{str(series).lower()}"
    
    if not force_refresh and key in cache:
        res = cache[key].copy()
        res["source"] = "cache"
        return res
        
    synthesized = synthesize_voice_profile(character_name, series, arc, groq_chat_func)
    if synthesized:
        cache[key] = synthesized
        save_cache(cache)
        res = synthesized.copy()
        res["source"] = "synthesized"
        return res
        
    fallback_key = str(character_name).lower()
    if fallback_key in HARDCODED_FALLBACKS:
        res = HARDCODED_FALLBACKS[fallback_key].copy()
        res["source"] = "fallback"
        return res
        
    return {"source": "none"}
