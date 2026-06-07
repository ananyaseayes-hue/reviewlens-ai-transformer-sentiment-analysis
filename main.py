from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import io
import tempfile
import os

from model import analyze_review
from recommendation import generate_recommendation

# Optional voice dependencies — graceful fallback if not installed
try:
    import speech_recognition as sr
    from pydub import AudioSegment
    VOICE_ENABLED = True
except ImportError:
    VOICE_ENABLED = False

# ─────────────────────────────────────────────
app = FastAPI(title="ReviewLens AI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────
# HEALTH CHECK
# ─────────────────────────────────────────────
@app.get("/")
def home():
    return {
        "message": "ReviewLens AI Running 🚀",
        "voice_enabled": VOICE_ENABLED
    }

# ─────────────────────────────────────────────
# VOICE ANALYSIS
# ─────────────────────────────────────────────
@app.post("/analyze-audio")
async def analyze_audio(file: UploadFile = File(...)):
    if not VOICE_ENABLED:
        return {
            "transcript": "",
            "analysis": {},
            "error": "Voice dependencies not installed. Run: pip install SpeechRecognition pydub"
        }

    try:
        # Save uploaded file to a temp file
        suffix = ".wav" if file.filename.endswith(".wav") else ".mp3"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_in:
            content = await file.read()
            tmp_in.write(content)
            tmp_in_path = tmp_in.name

        # Convert to WAV (needed for SpeechRecognition)
        wav_path = tmp_in_path.replace(suffix, "_converted.wav")
        audio_seg = AudioSegment.from_file(tmp_in_path)
        audio_seg.export(wav_path, format="wav")

        # Transcribe
        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            audio_data = recognizer.record(source)

        try:
            text = recognizer.recognize_google(audio_data)
        except sr.UnknownValueError:
            return {"transcript": "", "analysis": {}, "error": "Could not understand audio"}
        except sr.RequestError:
            return {"transcript": "", "analysis": {}, "error": "Speech recognition service unavailable"}

        # Analyze
        analysis = analyze_review(text)
        rec = generate_recommendation(analysis.get("aspects", []))

        return {
            "transcript": text,
            "analysis": analysis,
            "recommendation": rec,
            "error": None
        }

    except Exception as e:
        return {"transcript": "", "analysis": {}, "error": str(e)}

    finally:
        # Clean up temp files
        for path in [tmp_in_path, wav_path]:
            try:
                if os.path.exists(path):
                    os.remove(path)
            except Exception:
                pass

# ─────────────────────────────────────────────
# CSV BATCH ANALYSIS
# ─────────────────────────────────────────────
@app.post("/upload-csv")
async def upload_csv(file: UploadFile = File(...)):
    try:
        content = await file.read()
        df = pd.read_csv(
            io.BytesIO(content),
            encoding="latin1",
            on_bad_lines="skip"
        )

        if "review_text" not in df.columns:
            return {
                "results": [],
                "error": "CSV must contain a 'review_text' column"
            }

        results = []
        reviews = df["review_text"].fillna("").tolist()

        for review in reviews:
            review = str(review).strip()
            if not review:
                continue
            try:
                analysis = analyze_review(review)
                rec      = generate_recommendation(analysis.get("aspects", []))
                results.append({
                    "review":         review,
                    "analysis":       analysis,
                    "recommendation": rec,
                    "error":          None
                })
            except Exception as inner_err:
                results.append({
                    "review":         review,
                    "analysis":       {},
                    "recommendation": [],
                    "error":          str(inner_err)
                })

        return {"results": results, "total": len(results)}

    except Exception as e:
        return {"results": [], "error": str(e)}

# ─────────────────────────────────────────────
# SINGLE REVIEW ANALYSIS (bonus endpoint)
# ─────────────────────────────────────────────
@app.post("/analyze")
async def analyze_single(payload: dict):
    """Analyze a single review text sent as JSON: {"text": "..."}"""
    text = payload.get("text", "").strip()
    if not text:
        return {"error": "No text provided"}
    try:
        analysis = analyze_review(text)
        rec      = generate_recommendation(analysis.get("aspects", []))
        return {"analysis": analysis, "recommendation": rec}
    except Exception as e:
        return {"error": str(e)}
