"""
MangaLens Translation Engine
This module is responsible for the final 'creative' step: generating 
translations that respect the character's voice and series-specific terminology.
"""

import os
import json
from groq_client import groq_chat

SYSTEM_PROMPT_BASE = """You are an expert cultural translator for manga and manhwa.
You produce two translations: a literal one (closest to original meaning) and a culturally adapted one (natural for English manga readers).
You also write an honest translator's note about what is culturally gained or lost.

You MUST respond with ONLY valid JSON — no markdown, no backticks, no explanation.

JSON structure:
{
  "literal": "<word-for-word gloss>",
  "cultural": "<naturalized english preserving character voice>",
  "cultural_loss": "none | low | medium | high",
  "cultural_loss_reason": "<one sentence>",
  "translator_note": "<specific explanation identified by linguistic construction>",
  "confidence": <0-100>,
  "tags": ["<tag>"]
}

SCORING RULES (cultural_loss):
- none: Direct equivalent exists in English, nothing is lost.
- low: Minor nuance lost, overall meaning and tone preserved.
- medium: Tone OR meaning is partially lost but not both; or archaic register was used.
- high: Culturally specific concept/voice marker has NO English equivalent. Archiac speech with contractions is HIGH loss.

TRANSLATOR NOTE STRUCTURE:
1. Identify the specific Japanese word/particle/construction (e.g. 'particle ぞ').
2. Explain what was lost or changed in the cultural translation.
3. If glossary term used, note which one.
Limit to 2-3 specific sentences."""


def load_glossary(glossary_path=None):
    if glossary_path is None:
        glossary_path = os.path.join(os.path.dirname(__file__), 'glossary.json')
    try:
        with open(glossary_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def enforce_glossary(source_text: str, translation_output: dict, glossary_path: str = None) -> list:
    """
    Validation step to ensure that 'cultural' translations aren't hallucinating terms 
    when a canon-approved English translation exists in our glossary.
    """
    violations = []
    glossary = load_glossary(glossary_path)
    
    cultural_trans = translation_output.get("cultural", "").lower()
    
    for jp_term, entry in glossary.items():
        if jp_term in source_text:
            expected_en = entry.get("expected_en", getattr(entry, "english", ""))
            canon_source = entry.get("canon_source", "Unknown")
            
            if expected_en and expected_en.lower() not in cultural_trans:
                violations.append({
                    "jp_term": jp_term,
                    "expected_en": expected_en,
                    "canon_source": canon_source
                })
                
    return violations


def translate(raw_text: str, context_analysis: dict, glossary: dict, character_profile: dict = None) -> dict:
    """
    Generate literal + cultural translation with notes, guided by context and character profile.
    """
    # We dynamically inject rules into the system prompt based on the context 
    # analysis. This ensures the LLM 'knows' the tone before it sees the text.
    dynamic_rules = []
    speech_level = context_analysis.get("speech_level", "unknown")
    
    if speech_level == "archaic":
        dynamic_rules.append(
            "HARD CONSTRAINT: This character speaks in classical Japanese (文語). "
            "The English cultural translation MUST reflect this via elevated diction (e.g. 'shall', 'tis'). "
            "STRICT RULE: NO CONTRACTIONS under any circumstances. "
            "Sentence structure should feel commanding, never questioning."
        )
    elif speech_level == "rough_masculine":
        dynamic_rules.append("Rule: Use blunt direct English, short punchy sentences, no softening language.")
    elif speech_level == "keigo":
        dynamic_rules.append("Rule: Use respectful but not stiff English, preserve the formality gap between speakers.")
    elif speech_level == "tameguchi":
        dynamic_rules.append("Rule: Casual natural English, contractions fine.")
        
    idioms = context_analysis.get("idioms", [])
    for idiom in idioms:
        dynamic_rules.append(f"Cultural Note: The idiom '{idiom.get('phrase', '')}' means '{idiom.get('cultural', '')}'. Do not translate literally.")
        
    untranslatables = context_analysis.get("untranslatable_concepts", [])
    for concept in untranslatables:
        dynamic_rules.append(f"Concept Note: '{concept.get('term', '')}' means '{concept.get('explanation', '')}'. Use this to make an informed localization decision.")
        
    sys_prompt = SYSTEM_PROMPT_BASE
    
    if dynamic_rules:
        sys_prompt += "\n\nCONTEXT RULES:\n" + "\n".join(dynamic_rules)

    user_msg = f"Translate this Japanese manga dialogue: \"{raw_text}\""
    
    if character_profile:
        eng_reg = character_profile.get("english_register", "")
        avoid_list = ", ".join(character_profile.get("avoid", []))
        user_msg += f"\n\nCHARACTER VOICE PROTOCOL:\nThis character's established English voice: {eng_reg}.\nAvoid: {avoid_list}.\nThe cultural translation MUST sound like this character."

    raw = groq_chat(sys_prompt, user_msg, json_mode=True)

    try:
        if raw.strip().startswith("```json"):
            raw = raw.strip()[7:]
        if raw.strip().endswith("```"):
            raw = raw.strip()[:-3]
        parsed = json.loads(raw.strip())

        # Enforce glossary checking
        violations = enforce_glossary(raw_text, parsed)
        parsed["glossary_violations"] = violations
        
        return parsed
    except json.JSONDecodeError as e:
        return {
            "literal": raw,
            "cultural": raw,
            "cultural_loss": "none",
            "cultural_loss_reason": "Failed to parse json.",
            "translator_note": f"Parse error: {str(e)}",
            "confidence": 0,
            "tags": [],
            "glossary_violations": []
        }

