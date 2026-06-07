# ReviewLens AI 🔍

Aspect-based sentiment analysis with a premium dark UI, built with Streamlit + FastAPI.

---

## 📁 Project Structure

```
reviewlens/
├── app.py              ← Streamlit frontend (premium dark UI)
├── main.py             ← FastAPI backend (REST API)
├── model.py            ← NLP pipeline (aspects, sentiment, sarcasm)
├── recommendation.py   ← Recommendation engine
├── requirements.txt    ← Python dependencies
└── README.md
```

---

## ⚡ Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

> **Voice support** requires ffmpeg:
> - macOS: `brew install ffmpeg`
> - Ubuntu: `sudo apt install ffmpeg`
> - Windows: `choco install ffmpeg`

### 2. Start the FastAPI backend

```bash
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

API docs available at: http://localhost:8001/docs

### 3. Start the Streamlit UI

```bash
streamlit run app.py
```

UI available at: http://localhost:8501

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET    | `/`                | Health check |
| POST   | `/analyze`         | Single review (JSON) |
| POST   | `/upload-csv`      | Batch CSV analysis |
| POST   | `/analyze-audio`   | Voice review (WAV/MP3) |

### Single review example

```bash
curl -X POST http://localhost:8001/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "Battery life is great but camera quality is poor."}'
```

---

## 📊 CSV Format

Your CSV must contain a `review_text` column:

```csv
review_text
"Battery life is incredible but the camera quality is disappointing."
"Great performance and premium build quality."
"Cheap feel, poor display, would not recommend."
```

---

## 🧠 Models Used

| Purpose | Model |
|---------|-------|
| Aspect / keyphrase extraction | `ml6team/keyphrase-extraction-distilbert-inspec` |
| Sentiment analysis | `cardiffnlp/twitter-roberta-base-sentiment` |
| Sarcasm / irony detection | `cardiffnlp/twitter-roberta-base-irony` |
| Semantic embeddings | `all-MiniLM-L6-v2` |
| NLP (POS, NER, chunks) | `en_core_web_sm` (spaCy) |
