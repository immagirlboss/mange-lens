import fugashi

# Register mappings based on common manga/linguistic patterns
PRONOUN_REGISTER_MAP = {
    "余": "archaic_imperial",
    "儂": "old_masculine",
    "俺": "casual_masculine",
    "僕": "casual_masculine",
    "私": "neutral_formal",
    "己": "rough",
    "我": "archaic_formal",
    "自分": "military_osaka",
}

PARTICLE_REGISTER_MAP = {
    "ぜ": "casual_masculine_assertive",
    "わ": "casual_feminine",
    "ぞ": "assertive_masculine",
    "だぞ": "assertive_masculine",
    "のだ": "explanatory_casual",
    "です": "polite",
    "ます": "polite",
    "でございます": "formal_keigo",
}

def tokenize_text(text: str) -> list:
    """
    Run MeCab on Japanese text. 
    Return list of dicts with detailed UniDic features.
    """
    tagger = fugashi.Tagger()
    tokens = []
    
    for word in tagger(text):
        feature = word.feature
        tokens.append({
            "word": word.surface,
            "pos": feature.pos1,
            "lemma": feature.lemma if hasattr(feature, 'lemma') else "",
            "goshu": feature.goshu if hasattr(feature, 'goshu') else "",
            "register": feature.bunrui if hasattr(feature, 'bunrui') else "",
            "cType": feature.cType if hasattr(feature, 'cType') else ""
        })
    return tokens

def analyze_register_deterministically(tokens: list) -> dict:
    """
    Analyze tokens to derive linguistic signals that the LLM should not contradict.
    """
    pronouns_found = []
    particles_found = []
    archaic_vocabulary = []
    
    # Heuristics for register/formality
    has_polite_copula = False
    has_casual_copula = False
    
    for t in tokens:
        # Pronoun check
        if t["pos"] == "代名詞" and t["word"] in PRONOUN_REGISTER_MAP:
            pronouns_found.append(t["word"])
            
        # Particle/Copula check
        if t["word"] in PARTICLE_REGISTER_MAP:
            particles_found.append(t["word"])
            if t["word"] in ["です", "ます", "でございます"]:
                has_polite_copula = True
            if t["word"] in ["だ", "のだ"]:
                has_casual_copula = True
                
        # Archaic check (via UniDic goshu or specific lemmas)
        if t["goshu"] in ["文語", "古語"] or t["word"] == "余":
            archaic_vocabulary.append(t["word"])

    # Derive register
    derived_register = "neutral"
    if archaic_vocabulary or "余" in pronouns_found:
        derived_register = "archaic_imperial"
    elif has_polite_copula:
        derived_register = "polite"
    elif has_casual_copula or "俺" in pronouns_found:
        derived_register = "casual"

    # Calculate formality score (0-100)
    score = 50
    if has_polite_copula: score = 80
    if "でございます" in particles_found: score = 95
    if has_casual_copula: score = 30
    if pronouns_found and pronouns_found[0] in ["余", "己"]: score = 20 # Archaic/Rough can be technically "low" in modern formality
    
    return {
        "pronouns_found": pronouns_found,
        "particles_found": particles_found,
        "archaic_vocabulary": archaic_vocabulary,
        "derived_register": derived_register,
        "derived_formality_score": score,
        "confidence": 95 if pronouns_found or particles_found else 50
    }
