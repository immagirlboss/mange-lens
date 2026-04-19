"""
Groq client helper for context analysis, translation, and vision.
"""
import os
import time
from groq import Groq

def _get_client():
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return None
    return Groq(api_key=key)

def groq_chat(system_prompt: str, user_msg: str,
              user_image: str = None,
              json_mode: bool = False,
              max_retries: int = 3, base_delay: float = 5.0) -> str:
    """
    Call Groq chat with automatic retry on rate limit errors.
    Supports multimodal inputs if user_image (base64) is provided.
    """
    client = _get_client()
    if not client:
        return "GROQ_API_KEY not set. Translation and Context Analysis are disabled."

    TEXT_MODEL = "llama-3.3-70b-versatile"
    VISION_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
    model = VISION_MODEL if user_image else TEXT_MODEL
    
    # Construct Multimodal Content if image exists
    if user_image:
        user_content = [
            {"type": "text", "text": user_msg},
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{user_image}"
                }
            }
        ]
    else:
        user_content = user_msg

    kwargs = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        "temperature": 0.2,
    }
    
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    for attempt in range(max_retries):
        try:
            completion = client.chat.completions.create(**kwargs)
            return completion.choices[0].message.content
        except Exception as e:
            err = str(e)
            if "429" in err or "rate_limit" in err.lower():
                wait = base_delay * (2 ** attempt)
                print(f"[Groq] Rate limit hit, retrying in {wait:.0f}s (attempt {attempt+1}/{max_retries})")
                time.sleep(wait)
            else:
                raise

    raise RuntimeError(f"Groq quota exhausted after {max_retries} retries.")

