"""
MangaLens Context Analyzer
This module extracts linguistic features (register, honorifics, pronouns)
to guide the translation engine. It uses a hybrid approach:
1. MeCab for deterministic morphological analysis (Ground Truth).
2. Groq LLM for high-level cultural and situational nuance.
"""

import os
import json
import tokenizer
from groq_client import groq_chat

SYSTEM_PROMPT = """You are a professional manga linguistic analyst specializing in modern Japanese
manga, particularly shonen. Analyze the Japanese text provided and return ONLY
valid JSON. No preamble. No markdown. Raw JSON only.

Pay special attention to first-person pronouns as they are critical
character signals in manga:
- 余 (yo) = archaic/imperial, used by kings/villains
- 俺 (ore) = masculine casual
- 僕 (boku) = softer masculine
- 私 (watashi) = formal/neutral
- 儂 (washi) = old masculine
- 自分 (jibun) = military/Osaka dialect
If no explicit pronoun is used (pronoun-drop), set first_person_pronoun
to 'dropped' not null. null means you could not determine it.
dropped means the speaker omitted it intentionally.

Return this exact structure:
{
  "register": "formal | polite | casual | rough | archaic | mixed",
  "speaker_tone": "<one sentence description>",
  "confidence": <0-100>,
  "first_person_pronoun": "<pronoun used | dropped | unknown>",
  "copula_form": "<da | desu | de_aru | dropped | mixed>",
  "sentence_final_particles": ["<particle>"],
  "speech_level": "keigo | tameguchi | rough_masculine | archaic | unknown",
  "honorifics": [{ "term": "<term>", "meaning": "<meaning>", "nuance": "<nuance>" }],
  "idioms": [{ "phrase": "<phrase>", "literal": "<literal>", "cultural": "<cultural meaning>" }],
  "cultural_flags": ["<flag>"],
  "untranslatable_concepts": [{ "term": "<jp>", "explanation": "<en>" }],
  "detected_character_archetype": "<archetype or null>",
  "translation_instructions": "<specific instruction for Stage 3 based on above>",
  "ocr_quality_flags": ["<repeated_characters | too_short | partially_obscured>"]
}"""


def check_text_quality(text: str) -> list:
    """Flag common OCR issues in Japanese manga text."""
    issues = []
    if not text or not text.strip():
        return ["empty"]
    
    # Flag repeated characters (e.g. あああああ)
    import re
    if re.search(r'(.)\1{3,}', text):
        issues.append("repeated_characters")
        
    # Flag suspiciously short text
    if len(text.strip()) < 2:
        issues.append("too_short")
        
    # Flag [OBSCURED] marker
    if "[OBSCURED]" in text:
        issues.append("partially_obscured")
        
    return issues


def reconcile_with_deterministic(llm_data: dict, mecab_data: dict) -> dict:
    """
    Ensure MeCab's deterministic findings override LLM hallucinations.
    """
    if not mecab_data:
        return llm_data

    reconciled = llm_data.copy()
    
    # Overwrite if MeCab has high confidence
    if mecab_data.get("confidence", 0) >= 75:
        # Register overwrite
        if reconciled.get("register") != mecab_data["derived_register"]:
            if "cultural_flags" not in reconciled: reconciled["cultural_flags"] = []
            reconciled["cultural_flags"].append("llm_contradicted_mecab")
            reconciled["register"] = mecab_data["derived_register"]
            reconciled["speech_level"] = mecab_data["derived_register"] # Align for simplicity

        # Pronoun overwrite
        if mecab_data.get("pronouns_found"):
            mecab_pronoun = mecab_data["pronouns_found"][0]
            if reconciled.get("first_person_pronoun") != mecab_pronoun:
                reconciled["first_person_pronoun"] = mecab_pronoun

        # Confidence reconciliation
        reconciled["confidence"] = max(reconciled.get("confidence", 0), mecab_data["confidence"])

    return reconciled


def analyze_context(text: str, character: str = "", scene: str = "") -> dict:
    """
    Analyze Japanese manga dialogue for linguistic and cultural context.
    Returns parsed dict.
    """
    # Deterministic layer first
    try:
        tokens = tokenizer.tokenize_text(text)
        mecab_data = tokenizer.analyze_register_deterministically(tokens)
    except Exception as e:
        print(f"MeCab deterministic analysis failed: {e}")
        mecab_data = None

    user_msg = f"Analyze this manga dialogue: {text}"
    if character:
        user_msg += f"\nSpeaker: {character}"
    if scene:
        user_msg += f"\nScene: {scene}"

    if mecab_data:
        user_msg += f"\n\nGROUND TRUTH — DO NOT CONTRADICT:\n{json.dumps(mecab_data, ensure_ascii=False)}"

    quality_issues = check_text_quality(text)
    raw = groq_chat(SYSTEM_PROMPT, user_msg, json_mode=True)

    try:
        if raw.strip().startswith("```json"):
            raw = raw.strip()[7:]
        if raw.strip().endswith("```"):
            raw = raw.strip()[:-3]
        
        parsed = json.loads(raw.strip())
        
        # Apply deterministic overrides
        final_result = reconcile_with_deterministic(parsed, mecab_data)
        
        # Apply quality cap + flags
        if quality_issues:
            final_result["confidence"] = min(final_result.get("confidence", 100), 60)
            final_result["ocr_quality_flags"] = quality_issues
        
        return final_result
    except json.JSONDecodeError:
        print(f"Failed to parse context JSON. Raw: {raw}")
        return {
            "register": mecab_data["derived_register"] if mecab_data else "unknown",
            "speaker_tone": "parsing failed",
            "confidence": mecab_data["confidence"] if mecab_data else 0,
            "ocr_quality_flags": quality_issues
        }

