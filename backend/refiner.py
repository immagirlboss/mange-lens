"""
MangaLens Linguistic Refiner
Uses an LLM to correct raw OCR errors (typos, misread kanji, broken particles)
to ensure the text is natural Japanese before translation.
"""

from groq_client import groq_chat

SYSTEM_PROMPT = """You are a Japanese manga proofreader. 
Your task is to fix common OCR errors in Japanese text to make it natural and readable.
OCR errors often include:
- Confusing similar kanji (e.g., 仗 vs 仗)
- Missing or misread particles (e.g., は vs ほ)
- Broken vertical text flow.

RULES:
1. Fix typos and OCR noise ONLY.
2. DO NOT change the meaning or style of the dialogue.
3. DO NOT add punctuation that isn't implied.
4. If the text seems correct, return it as is.
5. Return ONLY the corrected Japanese text. No explanation.
"""

def refine_text(raw_text: str) -> str:
    """
    Clean up raw OCR text into natural Japanese.
    """
    if not raw_text or len(raw_text.strip()) < 2:
        return raw_text
        
    user_msg = f"Raw OCR: {raw_text}\nCorrected Japanese:"
    
    # Use a fast model for refinement to minimize latency
    refined = groq_chat(SYSTEM_PROMPT, user_msg)
    
    # Clean up any potential LLM chatter
    refined = refined.strip().replace('"', '').replace("Corrected Japanese:", "")
    
    return refined
