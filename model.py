"""
model.py — Core NLP pipeline for ReviewLens AI
Handles: aspect extraction, sentiment analysis, sarcasm detection
"""

import re
import nltk
import spacy
from transformers import pipeline
from sentence_transformers import SentenceTransformer, util


nltk.download("wordnet", quiet=True)
from nltk.corpus import wordnet as wn


print("Loading NLP models...")

aspect_model = pipeline(
    "token-classification",
    model="ml6team/keyphrase-extraction-distilbert-inspec",
    aggregation_strategy="simple"
)

sentiment_model = pipeline(
    "sentiment-analysis",
    model="cardiffnlp/twitter-roberta-base-sentiment"
)

sarcasm_model = pipeline(
    "text-classification",
    model="cardiffnlp/twitter-roberta-base-irony"
)

embed_model = SentenceTransformer("all-MiniLM-L6-v2")
nlp = spacy.load("en_core_web_sm")

print("Models loaded ✓")


_GENERIC_WORDS = [
    "product", "item", "thing", "object",
    "something", "anything", "everything",
    "stuff", "device", "nothing", "hand", "phone"
]
_GENERIC_VECS = embed_model.encode(_GENERIC_WORDS)


_LABEL_MAP = {
    "LABEL_0": "negative",
    "LABEL_1": "neutral",
    "LABEL_2": "positive"
}

def _map_label(label: str) -> str:
    return _LABEL_MAP.get(label, "neutral")


_POSITIVE_NEGATIONS = [
    "no issues", "no problem", "no problems",
    "no complaints", "nothing wrong"
]

def fix_negation_cases(text: str, sentiment: str) -> str:
    t = text.lower()
    if any(p in t for p in _POSITIVE_NEGATIONS):
        return "positive"
    return sentiment


_NEUTRAL_PATTERNS = [
    "okay", "ok", "fine", "average",
    "nothing special", "not bad", "decent"
]

def adjust_neutral_cases(text: str, sentiment: str) -> str:
    t = text.lower()
    if any(p in t for p in _NEUTRAL_PATTERNS):
        return "neutral"
    return sentiment


_POS_KEYWORDS = {"premium", "excellent", "amazing", "great", "fantastic", "love", "perfect"}
_NEG_KEYWORDS = {"cheap", "poor", "bad", "worst", "terrible", "horrible", "hate", "awful"}

def adjust_sentiment_keywords(text: str, sentiment: str) -> str:
    words = set(text.lower().split())
    if words & _POS_KEYWORDS:
        return "positive"
    if words & _NEG_KEYWORDS:
        return "negative"
    return sentiment


def get_final_sentiment(text: str):
    pred       = sentiment_model(text[:512])[0]
    sentiment  = _map_label(pred["label"])
    confidence = float(pred["score"])
    sentiment  = adjust_neutral_cases(text, sentiment)
    sentiment  = adjust_sentiment_keywords(text, sentiment)
    return sentiment, confidence


def detect_sarcasm(text: str) -> bool:
    try:
        pred = sarcasm_model(text[:512])[0]
        return pred["label"] == "LABEL_1"
    except Exception:
        return False


def _is_generic_word(word: str) -> bool:
   
    synsets = wn.synsets(word)
    if synsets:
        avg_depth = sum(s.max_depth() for s in synsets) / len(synsets)
        if avg_depth < 5:
            return True

    
    tokens = word.split()
    if len(tokens) > 1:
        vecs       = embed_model.encode(tokens)
        sim_matrix = util.cos_sim(vecs, vecs)
        if sim_matrix.mean().item() > 0.8:
            return True

    return False


def _clean_aspects(aspects: list) -> list:
    if not aspects:
        return aspects

    vecs    = embed_model.encode(aspects)
    cleaned = []

    for asp, vec in zip(aspects, vecs):
       
        tokens = asp.split()
        if len(asp) <= 2 or len(tokens) > 4:
            continue

     
        scores = util.cos_sim(vec, _GENERIC_VECS)[0]
        if max(scores).item() >= 0.65:
            continue

    
        doc = nlp(asp)
        if all(t.pos_ in {"PRON", "DET", "ADV"} for t in doc):
            continue

       
        head = next((t.text.lower() for t in doc if t.head == t), None)
        if head and _is_generic_word(head):
            continue

        cleaned.append(asp)

    return cleaned


def _remove_redundant_aspects(aspects: list) -> list:
    aspects = sorted(aspects, key=len, reverse=True)
    final   = []
    for a in aspects:
        if not any(a in b for b in final):
            final.append(a)
    return final


_ARTICLE_RE = re.compile(r"^(the|a|an|this|that)\s+", re.I)
_NOISE_RE   = re.compile(r"[^a-zA-Z ]")

def extract_aspects(text: str) -> list:
    transformer_aspects = []


    try:
        preds = aspect_model(text[:512])
        for p in preds:
            word = _NOISE_RE.sub("", p["word"]).strip().lower()
            if len(word) <= 2 or len(word.split()) > 3:
                continue
            vec   = embed_model.encode(word)
            score = util.cos_sim(vec, _GENERIC_VECS).max().item()
            if score < 0.60:
                transformer_aspects.append(word)
    except Exception:
        pass

 
    doc          = nlp(text)
    noun_phrases = set()
    for chunk in doc.noun_chunks:
        phrase = _ARTICLE_RE.sub("", chunk.text.lower().strip())
        if len(phrase) > 2:
            noun_phrases.add(phrase)

    combined = list(set(transformer_aspects) | noun_phrases)
    combined = _clean_aspects(combined)
    combined = _remove_redundant_aspects(combined)

   
    if not combined:
        combined = [text.strip()[:60]]

    return combined


def sentiment_to_stars(sentiment: str, confidence: float) -> int:
    if sentiment == "positive":
        return round(3 + 2 * confidence)   # 3–5
    elif sentiment == "negative":
        return round(3 - 2 * confidence)   # 1–3
    return 3

def stars_to_emoji(n: int) -> str:
    return "⭐" * max(1, min(5, n))


def overall_rating(results: list) -> int:
    if not results:
        return 3
    return round(sum(r["stars"] for r in results) / len(results))


_SPLIT_RE = re.compile(
    r",|\.|\band\b|\bbut\b|\bhowever\b|\balthough\b|\bthough\b|\byet\b|\bexcept\b"
)

def split_into_parts(text: str) -> list:
    return _SPLIT_RE.split(text.lower())


def analyze_review(text: str) -> dict:
    parts          = split_into_parts(text)
    results        = []
    global_sarcasm = detect_sarcasm(text)

    for part in parts:
        part = part.strip()
        if not part:
            continue

        sentiment, confidence = get_final_sentiment(part)
        sentiment = fix_negation_cases(part, sentiment)

        local_sarcasm = detect_sarcasm(part)
        aspects       = extract_aspects(part)

      
        if global_sarcasm or local_sarcasm:
            if sentiment == "positive":
                sentiment = "negative"
            elif sentiment == "neutral" and confidence > 0.6:
                sentiment = "negative"

        for aspect in aspects:
            results.append({
                "sentence":   part,
                "aspect":     aspect,
                "sentiment":  sentiment,
                "confidence": confidence
            })

  
    pos = sum(1 for r in results if r["sentiment"] == "positive")
    neg = sum(1 for r in results if r["sentiment"] == "negative")

    for r in results:
        r["stars"] = sentiment_to_stars(r["sentiment"], r["confidence"])

    overall = "negative" if neg > pos else "positive" if pos > neg else "neutral"
    rating  = overall_rating(results)

    
    neg_aspects = [r["aspect"] for r in results if r["sentiment"] == "negative"]
    pos_aspects = [r["aspect"] for r in results if r["sentiment"] == "positive"]
    top_issue   = max(set(neg_aspects), key=neg_aspects.count) if neg_aspects else "None"
    top_praise  = max(set(pos_aspects), key=pos_aspects.count) if pos_aspects else "None"

   
    report  = "AI PRODUCT REVIEW REPORT\n"
    report += "=" * 40 + "\n\n"
    report += f"Overall Sentiment : {overall.upper()}\n"
    report += f"Product Rating    : {rating}/5 {stars_to_emoji(rating)}\n\n"
    report += f"🔴 Top Issue      : {top_issue}\n"
    report += f"🟢 Top Strength   : {top_praise}\n\n"
    report += "-" * 40 + "\n"
    report += "DETAILED ANALYSIS\n"
    report += "-" * 40 + "\n\n"
    for r in results:
        report += f"• {r['aspect']} → {r['sentiment']} ({round(r['confidence'], 2)})\n"
        report += f"  \"{r['sentence']}\"\n\n"

    return {
        "overall_sentiment": overall,
        "rating":            rating,
        "top_issue":         top_issue,
        "top_praise":        top_praise,
        "aspects":           results,
        "report":            report
    }
