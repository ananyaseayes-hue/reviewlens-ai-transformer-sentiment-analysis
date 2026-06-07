import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import plotly.graph_objects as go
import json

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="ReviewLens AI",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─────────────────────────────────────────────
# CUSTOM CSS — Dark Cinematic Theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&family=DM+Sans:wght@300;400;500&display=swap');

/* ── ROOT RESET ── */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif !important;
}

/* ── BACKGROUND ── */
.stApp {
    background: #080c14 !important;
}

.stApp > header {
    background: transparent !important;
}

/* ── MAIN CONTAINER ── */
.main .block-container {
    padding: 2rem 3rem 4rem !important;
    max-width: 1280px !important;
}

/* ── HIDE STREAMLIT BRANDING ── */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }

/* ── HERO BANNER ── */
.hero-banner {
    background: linear-gradient(135deg, #0d1422 0%, #111826 100%);
    border: 1px solid rgba(99,179,237,0.12);
    border-radius: 24px;
    padding: 40px 48px;
    margin-bottom: 40px;
    position: relative;
    overflow: hidden;
}
.hero-banner::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(56,189,248,0.6), transparent);
}
.hero-banner::after {
    content: '';
    position: absolute; top: -60px; right: -60px;
    width: 300px; height: 300px;
    background: radial-gradient(circle, rgba(56,189,248,0.06) 0%, transparent 70%);
    pointer-events: none;
}
.hero-title {
    font-family: 'Syne', sans-serif !important;
    font-size: 38px !important;
    font-weight: 800 !important;
    background: linear-gradient(90deg, #38bdf8, #818cf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.1;
    margin-bottom: 8px;
}
.hero-sub {
    color: #64748b;
    font-size: 15px;
    letter-spacing: 0.3px;
    font-family: 'DM Mono', monospace !important;
}
.hero-status {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background: rgba(52,211,153,0.1);
    border: 1px solid rgba(52,211,153,0.2);
    padding: 6px 14px;
    border-radius: 100px;
    font-size: 12px;
    color: #34d399;
    font-family: 'DM Mono', monospace !important;
    margin-top: 16px;
}
.hero-dot {
    width: 7px; height: 7px;
    border-radius: 50%;
    background: #34d399;
    display: inline-block;
    animation: pulse 2s ease-in-out infinite;
}
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.3; }
}

/* ── SECTION LABELS ── */
.section-label {
    font-family: 'DM Mono', monospace !important;
    font-size: 10px !important;
    letter-spacing: 3px !important;
    text-transform: uppercase !important;
    color: #64748b !important;
    margin-bottom: 12px !important;
    margin-top: 8px !important;
}

/* ── UPLOAD CARDS ── */
.upload-card {
    background: #111826;
    border: 1px solid rgba(99,179,237,0.12);
    border-radius: 20px;
    padding: 28px;
    position: relative;
    overflow: hidden;
    transition: border-color 0.3s, box-shadow 0.3s;
    height: 100%;
}
.upload-card::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(56,189,248,0.3), transparent);
}
.upload-card:hover {
    border-color: rgba(99,179,237,0.28);
    box-shadow: 0 0 40px rgba(56,189,248,0.06);
}
.card-icon-badge {
    width: 44px; height: 44px;
    border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 22px;
    margin-bottom: 14px;
}
.card-icon-voice { background: rgba(129,140,248,0.15); border: 1px solid rgba(129,140,248,0.2); }
.card-icon-csv   { background: rgba(56,189,248,0.12); border: 1px solid rgba(56,189,248,0.2); }
.card-title {
    font-family: 'Syne', sans-serif !important;
    font-size: 17px !important;
    font-weight: 700 !important;
    color: #e2e8f0 !important;
    margin-bottom: 6px;
}
.card-desc {
    font-size: 13px;
    color: #64748b;
    line-height: 1.6;
    margin-bottom: 4px;
}

/* ── FILE UPLOADER ── */
[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.02) !important;
    border: 1.5px dashed rgba(99,179,237,0.2) !important;
    border-radius: 14px !important;
    transition: all 0.25s !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: rgba(56,189,248,0.5) !important;
    background: rgba(56,189,248,0.03) !important;
}
[data-testid="stFileUploader"] label {
    color: #64748b !important;
    font-size: 13px !important;
}

/* ── BUTTONS ── */
.stButton > button {
    background: linear-gradient(135deg, #38bdf8, #0ea5e9) !important;
    color: #080c14 !important;
    border: none !important;
    border-radius: 100px !important;
    padding: 10px 24px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    box-shadow: 0 4px 20px rgba(56,189,248,0.25) !important;
    transition: all 0.2s !important;
    width: 100% !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 30px rgba(56,189,248,0.35) !important;
}
.stButton > button:active {
    transform: translateY(0) !important;
}

/* ── METRICS / KPI ── */
[data-testid="metric-container"] {
    background: #111826 !important;
    border: 1px solid rgba(99,179,237,0.12) !important;
    border-radius: 16px !important;
    padding: 20px 22px !important;
}
[data-testid="stMetricLabel"] {
    font-family: 'DM Mono', monospace !important;
    font-size: 10px !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
    color: #64748b !important;
}
[data-testid="stMetricValue"] {
    font-family: 'Syne', sans-serif !important;
    font-size: 32px !important;
    font-weight: 800 !important;
}

/* ── SEARCH INPUT ── */
.stTextInput input {
    background: #111826 !important;
    border: 1px solid rgba(99,179,237,0.15) !important;
    border-radius: 100px !important;
    color: #e2e8f0 !important;
    font-family: 'DM Sans', sans-serif !important;
    padding: 10px 18px !important;
}
.stTextInput input:focus {
    border-color: #38bdf8 !important;
    box-shadow: 0 0 0 2px rgba(56,189,248,0.15) !important;
}

/* ── EXPANDER ── */
[data-testid="stExpander"] {
    background: #111826 !important;
    border: 1px solid rgba(99,179,237,0.1) !important;
    border-radius: 14px !important;
    margin-bottom: 8px !important;
}
[data-testid="stExpander"] summary {
    font-family: 'DM Mono', monospace !important;
    font-size: 13px !important;
    color: #94a3b8 !important;
}

/* ── DATAFRAME ── */
[data-testid="stDataFrame"] {
    background: #111826 !important;
    border-radius: 14px !important;
    overflow: hidden !important;
}

/* ── DOWNLOAD BUTTON ── */
[data-testid="stDownloadButton"] > button {
    background: linear-gradient(135deg, #818cf8, #6366f1) !important;
    color: white !important;
    border: none !important;
    border-radius: 100px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    box-shadow: 0 4px 20px rgba(129,140,248,0.25) !important;
}
[data-testid="stDownloadButton"] > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 30px rgba(129,140,248,0.35) !important;
}

/* ── SPINNER ── */
[data-testid="stSpinner"] {
    color: #38bdf8 !important;
}

/* ── ALERTS ── */
.stSuccess {
    background: rgba(52,211,153,0.1) !important;
    border: 1px solid rgba(52,211,153,0.2) !important;
    border-radius: 12px !important;
    color: #34d399 !important;
}
.stError {
    background: rgba(248,113,113,0.1) !important;
    border: 1px solid rgba(248,113,113,0.2) !important;
    border-radius: 12px !important;
}
.stInfo {
    background: rgba(56,189,248,0.08) !important;
    border: 1px solid rgba(56,189,248,0.18) !important;
    border-radius: 12px !important;
    color: #7dd3fc !important;
}

/* ── INSIGHT CARDS ── */
.insight-card {
    background: #111826;
    border: 1px solid rgba(99,179,237,0.12);
    border-radius: 20px;
    padding: 24px 28px;
}
.insight-title {
    font-family: 'Syne', sans-serif !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    color: #e2e8f0 !important;
    margin-bottom: 16px;
}
.insight-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 9px 0;
    border-bottom: 1px solid rgba(99,179,237,0.05);
    font-size: 13px;
    color: #cbd5e1;
}
.insight-row:last-child { border-bottom: none; }

/* ── DOWNLOAD SECTION ── */
.download-section {
    background: #111826;
    border: 1px solid rgba(99,179,237,0.12);
    border-radius: 20px;
    padding: 28px 32px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    flex-wrap: wrap;
}
.download-title {
    font-family: 'Syne', sans-serif !important;
    font-size: 17px !important;
    font-weight: 700 !important;
    color: #e2e8f0;
}
.download-desc { font-size: 13px; color: #64748b; margin-top: 4px; }

/* ── TRANSCRIPT BOX ── */
.transcript-box {
    background: rgba(129,140,248,0.06);
    border: 1px solid rgba(129,140,248,0.18);
    border-radius: 14px;
    padding: 16px 20px;
    font-family: 'DM Mono', monospace !important;
    font-size: 13px;
    color: #a5b4fc;
    line-height: 1.7;
    margin-top: 12px;
}

/* ── SENTIMENT TAGS ── */
.tag-pos { background: rgba(52,211,153,0.12); color: #34d399; border: 1px solid rgba(52,211,153,0.2); padding: 3px 10px; border-radius: 100px; font-size: 11px; font-family: 'DM Mono', monospace; }
.tag-neg { background: rgba(248,113,113,0.12); color: #f87171; border: 1px solid rgba(248,113,113,0.2); padding: 3px 10px; border-radius: 100px; font-size: 11px; font-family: 'DM Mono', monospace; }
.tag-neu { background: rgba(251,191,36,0.12);  color: #fbbf24; border: 1px solid rgba(251,191,36,0.2);  padding: 3px 10px; border-radius: 100px; font-size: 11px; font-family: 'DM Mono', monospace; }

/* ── OVERALL BADGE ── */
.overall-badge {
    display: inline-block;
    padding: 6px 18px;
    border-radius: 100px;
    font-family: 'DM Mono', monospace !important;
    font-size: 12px !important;
    font-weight: 500;
    letter-spacing: 1px;
    text-transform: uppercase;
}
.badge-pos { background: rgba(52,211,153,0.12); color: #34d399; border: 1px solid rgba(52,211,153,0.25); }
.badge-neg { background: rgba(248,113,113,0.12); color: #f87171; border: 1px solid rgba(248,113,113,0.25); }
.badge-neu { background: rgba(251,191,36,0.1);   color: #fbbf24; border: 1px solid rgba(251,191,36,0.25); }

/* ── DIVIDER ── */
hr {
    border: none !important;
    border-top: 1px solid rgba(99,179,237,0.08) !important;
    margin: 32px 0 !important;
}
</style>
""", unsafe_allow_html=True)

BACKEND = "http://localhost:8001"

# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def sentiment_color(s):
    return {"positive": "#34d399", "negative": "#f87171", "neutral": "#fbbf24"}.get(s, "#94a3b8")

def sentiment_tag(s):
    cls = {"positive": "tag-pos", "negative": "tag-neg", "neutral": "tag-neu"}.get(s, "tag-neu")
    return f'<span class="{cls}">{s}</span>'

def badge(s):
    cls = {"positive": "badge-pos", "negative": "badge-neg", "neutral": "badge-neu"}.get(s, "badge-neu")
    return f'<span class="overall-badge {cls}">{"✅ " if s=="positive" else "❌ " if s=="negative" else "⚖️ "}{s.upper()}</span>'

def stars(n):
    return "⭐" * int(n)

# ─────────────────────────────────────────────
# HERO HEADER
# ─────────────────────────────────────────────
st.markdown("""
<div class="hero-banner">
    <div class="hero-title">ReviewLens AI</div>
    <div class="hero-sub">SENTIMENT · ASPECT EXTRACTION · INSIGHTS · REPORTING</div>
    <div class="hero-status">
        <span class="hero-dot"></span>
        SYSTEM ONLINE
    </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# 01 — INPUT SECTION
# ─────────────────────────────────────────────
st.markdown('<div class="section-label">01 — INPUT</div>', unsafe_allow_html=True)

col_voice, col_csv = st.columns(2, gap="medium")

# ── VOICE CARD ──
with col_voice:
    st.markdown("""
    <div class="upload-card">
        <div class="card-icon-badge card-icon-voice">🎙️</div>
        <div class="card-title">Voice Review</div>
        <div class="card-desc">Upload an audio file and extract sentiment from spoken feedback in seconds.</div>
    </div>
    """, unsafe_allow_html=True)
    audio_file = st.file_uploader("Upload audio", type=["wav", "mp3"], label_visibility="collapsed", key="audio")
    if st.button("🎤  Analyze Voice Review", key="voice_btn"):
        if not audio_file:
            st.error("Please upload an audio file first.")
        else:
            with st.spinner("Transcribing & analyzing..."):
                resp = requests.post(
                    f"{BACKEND}/analyze-audio",
                    files={"file": audio_file.getvalue()}
                )
            if resp.status_code == 200:
                data = resp.json()
                if data.get("error"):
                    st.error(data["error"])
                elif data.get("transcript"):
                    st.success("Transcript extracted!")
                    st.markdown(f'<div class="transcript-box">🎙️ &nbsp;{data["transcript"]}</div>', unsafe_allow_html=True)

                    # ── FIX: save into same keys the dashboard reads ──
                    analysis = data.get("analysis", {})
                    rec      = data.get("recommendation", [])

                    st.session_state["data"] = [{
                        "review":         data["transcript"],
                        "analysis":       analysis,
                        "recommendation": rec
                    }]
                    st.session_state["df"] = pd.DataFrame({
                        "review_text": [data["transcript"]]
                    })
                    st.rerun()
            else:
                st.error("Backend error — is the server running?")

# ── CSV CARD ──
with col_csv:
    st.markdown("""
    <div class="upload-card">
        <div class="card-icon-badge card-icon-csv">📊</div>
        <div class="card-title">Batch CSV Upload</div>
        <div class="card-desc">Upload a CSV with a <code style="color:#38bdf8;font-family:'DM Mono',monospace">review_text</code> column to analyze hundreds of reviews at once.</div>
    </div>
    """, unsafe_allow_html=True)
    csv_file = st.file_uploader("Upload CSV", type=["csv"], label_visibility="collapsed", key="csv")
    if st.button("⚡  Analyze All Reviews", key="csv_btn"):
        if not csv_file:
            st.error("Please upload a CSV file first.")
        else:
            df_check = pd.read_csv(csv_file, encoding="latin1", on_bad_lines="skip")
            if "review_text" not in df_check.columns:
                st.error("❌ CSV must contain a 'review_text' column.")
                st.stop()
            st.session_state["df"] = df_check
            csv_file.seek(0)
            with st.spinner(f"Analyzing {len(df_check)} reviews..."):
                resp = requests.post(
                    f"{BACKEND}/upload-csv",
                    files={"file": csv_file.getvalue()}
                )
            if resp.status_code == 200:
                results = resp.json().get("results", [])
                st.session_state["data"] = results
                st.success(f"✅ {len(results)} reviews analyzed successfully!")
            else:
                st.error("Backend error — is the server running?")

# ─────────────────────────────────────────────
# DASHBOARD — only shown after analysis
# ─────────────────────────────────────────────
if "data" in st.session_state and st.session_state["data"]:

    data  = st.session_state["data"]
    df_raw = st.session_state.get("df", pd.DataFrame())

    # Flatten all aspects
    rows = []
    for r in data:
        for a in r["analysis"].get("aspects", []):
            rows.append({
                "review": r["review"],
                "aspect": a.get("aspect", "unknown"),
                "sentiment": a.get("sentiment", "neutral"),
                "confidence": a.get("confidence", 0.5),
                "stars": a.get("stars", 3),
                "recommendation": " / ".join(r.get("recommendation", []))
            })

    df_viz = pd.DataFrame(rows)

    pos_count = (df_viz["sentiment"] == "positive").sum()
    neg_count = (df_viz["sentiment"] == "negative").sum()
    neu_count = (df_viz["sentiment"] == "neutral").sum()
    avg_rating = round(df_viz["stars"].mean(), 1) if len(df_viz) else 3.0

    st.markdown("<hr>", unsafe_allow_html=True)

    # ─── 02 KPI BAR ───────────────────────────
    st.markdown('<div class="section-label">02 — OVERVIEW</div>', unsafe_allow_html=True)

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.metric("😊 Positive", pos_count, help="Total positive sentiments detected")
    with k2:
        st.metric("😡 Negative", neg_count, help="Total negative sentiments detected")
    with k3:
        st.metric("😐 Neutral",  neu_count, help="Total neutral sentiments detected")
    with k4:
        st.metric("⭐ Avg Rating", f"{avg_rating}/5", help="Average star rating across all aspects")

    st.markdown("<br>", unsafe_allow_html=True)

    # ─── 03 CHARTS ────────────────────────────
    st.markdown('<div class="section-label">03 — ANALYTICS</div>', unsafe_allow_html=True)

    c1, c2 = st.columns([1, 1.6], gap="medium")

    # Donut
    with c1:
        total = pos_count + neg_count + neu_count or 1
        fig_donut = go.Figure(go.Pie(
            labels=["Positive", "Negative", "Neutral"],
            values=[pos_count, neg_count, neu_count],
            hole=0.65,
            marker=dict(
                colors=["#34d399", "#f87171", "#fbbf24"],
                line=dict(color="#080c14", width=3)
            ),
            textfont=dict(family="DM Mono", size=12, color="#080c14"),
            hovertemplate="<b>%{label}</b><br>%{value} aspects<br>%{percent}<extra></extra>"
        ))
        fig_donut.add_annotation(
            text=f"<b>{round(pos_count/total*100)}%</b><br>positive",
            x=0.5, y=0.5, showarrow=False,
            font=dict(family="Syne", size=16, color="#34d399")
        )
        fig_donut.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=10, b=10, l=10, r=10),
            showlegend=True,
            legend=dict(
                font=dict(family="DM Mono", size=11, color="#94a3b8"),
                bgcolor="rgba(0,0,0,0)",
                orientation="h",
                x=0.5, xanchor="center", y=-0.05
            ),
            height=320
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    # Aspect histogram
    with c2:
        top_aspects = df_viz["aspect"].value_counts().head(10).reset_index()
        top_aspects.columns = ["aspect", "count"]

        # Color by dominant sentiment per aspect
        def dominant_sentiment(asp):
            sub = df_viz[df_viz["aspect"] == asp]["sentiment"].value_counts()
            return sub.index[0] if len(sub) else "neutral"

        top_aspects["color"] = top_aspects["aspect"].apply(
            lambda a: {"positive":"#34d399","negative":"#f87171","neutral":"#fbbf24"}.get(dominant_sentiment(a), "#94a3b8")
        )

        fig_bar = go.Figure(go.Bar(
            x=top_aspects["count"],
            y=top_aspects["aspect"],
            orientation="h",
            marker=dict(color=top_aspects["color"], line=dict(width=0)),
            hovertemplate="<b>%{y}</b><br>%{x} mentions<extra></extra>",
            text=top_aspects["count"],
            textposition="outside",
            textfont=dict(family="DM Mono", size=11, color="#64748b")
        ))
        fig_bar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=10, b=10, l=10, r=50),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(
                tickfont=dict(family="DM Mono", size=11, color="#94a3b8"),
                gridcolor="rgba(255,255,255,0.03)"
            ),
            height=320,
            bargap=0.35
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # ─── 04 SEARCH ────────────────────────────
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown('<div class="section-label">04 — SEARCH</div>', unsafe_allow_html=True)

    query = st.text_input("🔍  Search reviews by keyword, aspect, or sentiment...", placeholder="e.g. battery life, positive, camera", label_visibility="collapsed")
    if query and not df_raw.empty:
        res = df_raw[df_raw["review_text"].str.contains(query, case=False, na=False)]
        if res.empty:
            st.info(f"No reviews matched '{query}'")
        else:
            st.dataframe(res, use_container_width=True, hide_index=True)

    # ─── 05 INSIGHTS ──────────────────────────
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown('<div class="section-label">05 — INSIGHTS</div>', unsafe_allow_html=True)

    ic1, ic2 = st.columns(2, gap="medium")

    def top_n(sentiment, n=5):
        sub = df_viz[df_viz["sentiment"] == sentiment]["aspect"].value_counts().head(n)
        return sub

    with ic1:
        neg_top = top_n("negative")
        if neg_top.empty:
            st.markdown('<div class="insight-card"><div class="insight-title">🔴 Top Complaints</div><p style="color:#64748b;font-size:13px">No complaints found 🎉</p></div>', unsafe_allow_html=True)
        else:
            rows_html = "".join([
                f'<div class="insight-row"><span style="color:#64748b;font-family:DM Mono,monospace;font-size:11px">{i+1}</span>&nbsp;&nbsp;⚠️ {a}<span style="font-family:DM Mono,monospace;font-size:12px;color:#64748b">{c}x</span></div>'
                for i, (a, c) in enumerate(neg_top.items())
            ])
            st.markdown(f'<div class="insight-card"><div class="insight-title">🔴 Top Complaints</div>{rows_html}</div>', unsafe_allow_html=True)

    with ic2:
        pos_top = top_n("positive")
        if pos_top.empty:
            st.markdown('<div class="insight-card"><div class="insight-title">🟢 Top Strengths</div><p style="color:#64748b;font-size:13px">No praises found yet.</p></div>', unsafe_allow_html=True)
        else:
            rows_html = "".join([
                f'<div class="insight-row"><span style="color:#64748b;font-family:DM Mono,monospace;font-size:11px">{i+1}</span>&nbsp;&nbsp;✅ {a}<span style="font-family:DM Mono,monospace;font-size:12px;color:#64748b">{c}x</span></div>'
                for i, (a, c) in enumerate(pos_top.items())
            ])
            st.markdown(f'<div class="insight-card"><div class="insight-title">🟢 Top Strengths</div>{rows_html}</div>', unsafe_allow_html=True)

    # ─── 06 DETAILED ANALYSIS ─────────────────
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown('<div class="section-label">06 — DETAILED ANALYSIS</div>', unsafe_allow_html=True)

    for r in data:
        overall = r["analysis"].get("overall_sentiment", "neutral")
        rec = " / ".join(r.get("recommendation", []))
        with st.expander(f'"{r["review"][:90]}{"…" if len(r["review"]) > 90 else ""}"'):
            col_a, col_b = st.columns([1, 2])
            with col_a:
                st.markdown(f"**Overall Sentiment**")
                st.markdown(badge(overall), unsafe_allow_html=True)
                st.markdown(f"<br>**Recommendation**<br><span style='font-size:14px'>{rec}</span>", unsafe_allow_html=True)
            with col_b:
                aspects = r["analysis"].get("aspects", [])
                for a in aspects:
                    s = a.get("sentiment", "neutral")
                    conf = round(a.get("confidence", 0) * 100)
                    st_val = stars(a.get("stars", 3))
                    st.markdown(
                        f'<div style="display:flex;align-items:center;gap:10px;padding:7px 0;border-bottom:1px solid rgba(99,179,237,0.06)">'
                        f'<span style="font-family:DM Mono,monospace;font-size:12px;color:#e2e8f0;min-width:140px">{a.get("aspect","?")}</span>'
                        f'{sentiment_tag(s)}'
                        f'<span style="font-family:DM Mono,monospace;font-size:11px;color:#64748b">{conf}%</span>'
                        f'<span style="font-size:12px;letter-spacing:-2px">{st_val}</span>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

    # ─── 07 DOWNLOAD ──────────────────────────
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown('<div class="section-label">07 — EXPORT</div>', unsafe_allow_html=True)

    all_reports = ""
    for r in data:
        all_reports += f"Review:\n{r.get('review','')}\n\n"
        all_reports += r["analysis"].get("report", "") + "\n"
        all_reports += "-" * 50 + "\n\n"

    if not all_reports.strip():
        all_reports = "No report data available."

    st.markdown("""
    <div class="download-section">
        <div>
            <div class="download-title">📥 Download Full Report</div>
            <div class="download-desc">Export all review analyses, aspect breakdowns, and sentiment scores as a text file.</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    dl_col, _ = st.columns([1, 3])
    with dl_col:
        st.download_button(
            label="⬇️  Download Report (.txt)",
            data=all_reports,
            file_name="reviewlens_report.txt",
            mime="text/plain"
        )

else:
    # Empty state
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align:center;padding:80px 20px;">
        <div style="font-size:56px;opacity:0.25;margin-bottom:20px">🔍</div>
        <div style="font-family:Syne,sans-serif;font-size:22px;font-weight:700;color:#e2e8f0;margin-bottom:8px">No analysis yet</div>
        <div style="font-size:14px;color:#64748b;max-width:360px;margin:0 auto;line-height:1.7">
            Upload a CSV file or a voice recording above to start analyzing reviews with AI.
        </div>
    </div>
    """, unsafe_allow_html=True)
