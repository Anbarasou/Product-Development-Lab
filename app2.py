import streamlit as st
import torch
import torch.nn as nn
from torchvision import models
import torchvision.transforms as transforms
from PIL import Image
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import time
import io
import base64
from datetime import datetime

# ---------------------------
# PAGE CONFIG
# ---------------------------
st.set_page_config(
    page_title="AI vs Real Detector",
    page_icon="🛡️",
    layout="wide"
)

# ---------------------------
# ADVANCED CYBER THEME
# ---------------------------
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700;900&family=Rajdhani:wght@400;600;700&display=swap');

    * { box-sizing: border-box; }

    .stApp {
        background-color: #050a0e;
        background-image:
            radial-gradient(ellipse at 20% 50%, rgba(0,255,204,0.04) 0%, transparent 60%),
            radial-gradient(ellipse at 80% 20%, rgba(0,140,255,0.04) 0%, transparent 60%),
            linear-gradient(180deg, #050a0e 0%, #070d12 100%);
        color: #c8d8e8;
    }

    /* Scanline overlay */
    .stApp::before {
        content: '';
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        background: repeating-linear-gradient(
            0deg,
            transparent,
            transparent 2px,
            rgba(0, 255, 204, 0.015) 2px,
            rgba(0, 255, 204, 0.015) 4px
        );
        pointer-events: none;
        z-index: 9999;
    }

    h1, h2, h3 { font-family: 'Orbitron', monospace !important; }

    .hero-title {
        font-family: 'Orbitron', monospace;
        font-size: clamp(1.8rem, 4vw, 3.2rem);
        font-weight: 900;
        text-align: center;
        letter-spacing: 0.15em;
        background: linear-gradient(135deg, #00ffcc 0%, #00aaff 50%, #00ffcc 100%);
        background-size: 200% auto;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        animation: shine 3s linear infinite;
        text-shadow: none;
        padding: 0.5rem 0;
    }

    @keyframes shine {
        to { background-position: 200% center; }
    }

    .subtitle {
        font-family: 'Share Tech Mono', monospace;
        color: #4a9eff;
        text-align: center;
        font-size: 0.95rem;
        letter-spacing: 0.2em;
        margin-bottom: 2rem;
        opacity: 0.8;
    }

    /* Cyber card */
    .cyber-card {
        background: linear-gradient(135deg, rgba(0,255,204,0.03) 0%, rgba(0,100,150,0.05) 100%);
        border: 1px solid rgba(0,255,204,0.15);
        border-radius: 4px;
        padding: 1.5rem;
        margin: 1rem 0;
        position: relative;
        overflow: hidden;
    }

    .cyber-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 2px;
        background: linear-gradient(90deg, transparent, #00ffcc, transparent);
    }

    /* Result cards */
    .result-real {
        background: linear-gradient(135deg, rgba(0,255,100,0.08) 0%, rgba(0,180,80,0.05) 100%);
        border: 1px solid rgba(0,255,100,0.3);
        border-radius: 4px;
        padding: 1.2rem 1.5rem;
        font-family: 'Orbitron', monospace;
        font-size: 1rem;
        color: #00ff88;
        letter-spacing: 0.1em;
    }

    .result-fake {
        background: linear-gradient(135deg, rgba(255,50,50,0.08) 0%, rgba(200,0,50,0.05) 100%);
        border: 1px solid rgba(255,50,100,0.3);
        border-radius: 4px;
        padding: 1.2rem 1.5rem;
        font-family: 'Orbitron', monospace;
        font-size: 1rem;
        color: #ff4466;
        letter-spacing: 0.1em;
    }

    .result-uncertain {
        background: linear-gradient(135deg, rgba(255,180,0,0.08) 0%, rgba(200,120,0,0.05) 100%);
        border: 1px solid rgba(255,180,0,0.3);
        border-radius: 4px;
        padding: 1.2rem 1.5rem;
        font-family: 'Orbitron', monospace;
        font-size: 1rem;
        color: #ffaa00;
        letter-spacing: 0.1em;
    }

    /* Terminal output */
    .terminal {
        background: #000d0a;
        border: 1px solid rgba(0,255,204,0.2);
        border-radius: 4px;
        padding: 1rem 1.2rem;
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.85rem;
        color: #00ffcc;
        line-height: 1.8;
    }

    .terminal .prompt { color: #004d3d; }
    .terminal .value  { color: #ffffff; }
    .terminal .safe   { color: #00ff88; }
    .terminal .threat { color: #ff4466; }
    .terminal .warn   { color: #ffaa00; }

    /* Section header */
    .section-header {
        font-family: 'Rajdhani', sans-serif;
        font-weight: 700;
        font-size: 0.75rem;
        letter-spacing: 0.3em;
        color: rgba(0,255,204,0.5);
        text-transform: uppercase;
        margin-bottom: 0.5rem;
        padding-bottom: 0.5rem;
        border-bottom: 1px solid rgba(0,255,204,0.1);
    }

    /* History table */
    .history-row {
        display: flex;
        align-items: center;
        gap: 1rem;
        padding: 0.6rem 0.8rem;
        border-radius: 3px;
        margin-bottom: 0.4rem;
        background: rgba(255,255,255,0.02);
        border-left: 3px solid transparent;
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.8rem;
    }

    .history-real  { border-left-color: #00ff88; }
    .history-fake  { border-left-color: #ff4466; }
    .history-maybe { border-left-color: #ffaa00; }

    /* Uploader styling */
    .stFileUploader > div {
        background: rgba(0,255,204,0.02) !important;
        border: 1px dashed rgba(0,255,204,0.25) !important;
        border-radius: 4px !important;
    }

    /* Hide default streamlit elements */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    .stDeployButton { display: none; }

    /* Metric boxes */
    .metric-box {
        background: rgba(0,255,204,0.03);
        border: 1px solid rgba(0,255,204,0.1);
        border-radius: 4px;
        padding: 1rem;
        text-align: center;
    }

    .metric-value {
        font-family: 'Orbitron', monospace;
        font-size: 1.6rem;
        font-weight: 700;
        color: #00ffcc;
    }

    .metric-label {
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.7rem;
        color: rgba(0,255,204,0.5);
        letter-spacing: 0.2em;
        text-transform: uppercase;
        margin-top: 0.2rem;
    }

    /* Divider */
    hr { border-color: rgba(0,255,204,0.1) !important; }

    /* Animated border for upload */
    @keyframes border-anim {
        0%   { border-color: rgba(0,255,204,0.2); }
        50%  { border-color: rgba(0,200,255,0.5); }
        100% { border-color: rgba(0,255,204,0.2); }
    }

    /* Progress bar */
    .stProgress > div > div > div { background-color: #00ffcc !important; }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: transparent;
        border-bottom: 1px solid rgba(0,255,204,0.15);
        gap: 0.5rem;
    }
    .stTabs [data-baseweb="tab"] {
        font-family: 'Rajdhani', sans-serif;
        font-weight: 600;
        letter-spacing: 0.1em;
        color: rgba(0,255,204,0.5) !important;
        border: none !important;
        background: transparent !important;
        padding: 0.5rem 1rem;
    }
    .stTabs [aria-selected="true"] {
        color: #00ffcc !important;
        border-bottom: 2px solid #00ffcc !important;
    }

    /* Column separator */
    .col-divider {
        border-left: 1px solid rgba(0,255,204,0.1);
        padding-left: 1.5rem;
    }
    </style>
""", unsafe_allow_html=True)

# ---------------------------
# SESSION STATE
# ---------------------------
if "history" not in st.session_state:
    st.session_state.history = []

# ---------------------------
# LOAD MODEL
# ---------------------------
@st.cache_resource
def load_model():
    model = models.efficientnet_b0(pretrained=False)
    model.classifier[1] = nn.Linear(model.classifier[1].in_features, 1)
    state_dict = torch.load("model.pth", map_location=torch.device('cpu'))
    model.load_state_dict(state_dict)
    model.eval()
    return model

# ---------------------------
# TRANSFORM
# ---------------------------
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
])

# ---------------------------
# PREDICT FUNCTION
# ---------------------------
def predict(image, model):
    img = transform(image).unsqueeze(0)
    with torch.no_grad():
        output = model(img)
        prob = torch.sigmoid(output)[0][0].item()
    fake_conf = prob * 100
    real_conf = (1 - prob) * 100
    if real_conf > 70:
        label, status, color = "REAL", "SAFE", "real"
        confidence = real_conf
    elif real_conf < 45:
        label, status, color = "FAKE", "THREAT DETECTED", "fake"
        confidence = fake_conf
    else:
        label, status, color = "MAYBE AI", "UNCERTAIN", "maybe"
        confidence = max(fake_conf, real_conf)
    return {
        "label": label, "status": status, "color": color,
        "confidence": confidence,
        "fake_conf": fake_conf, "real_conf": real_conf
    }

# ---------------------------
# GAUGE CHART
# ---------------------------
def make_gauge(fake_conf, real_conf, color):
    accent = {"real": "#00ff88", "fake": "#ff4466", "maybe": "#ffaa00"}[color]
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=real_conf,
        title={"text": "REAL PROBABILITY", "font": {"family": "Orbitron", "size": 12, "color": "#7899aa"}},
        number={"suffix": "%", "font": {"family": "Orbitron", "size": 28, "color": accent}},
        delta={"reference": 50, "font": {"family": "Share Tech Mono", "size": 12}},
        gauge={
            "axis": {"range": [0, 100], "tickfont": {"family": "Share Tech Mono", "size": 10, "color": "#4a6070"}, "tickcolor": "#1a3040"},
            "bar": {"color": accent, "thickness": 0.25},
            "bgcolor": "rgba(0,0,0,0)",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 45], "color": "rgba(255,50,80,0.12)"},
                {"range": [45, 70], "color": "rgba(255,180,0,0.08)"},
                {"range": [70, 100], "color": "rgba(0,255,150,0.1)"},
            ],
            "threshold": {
                "line": {"color": accent, "width": 3},
                "thickness": 0.8,
                "value": real_conf
            }
        }
    ))
    fig.update_layout(
        height=220, margin=dict(t=40, b=10, l=20, r=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#7899aa"}
    )
    return fig

# ---------------------------
# BAR CHART
# ---------------------------
def make_bar(fake_conf, real_conf):
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=["REAL", "FAKE"],
        y=[real_conf, fake_conf],
        marker=dict(
            color=[
                f"rgba(0,255,136,{0.3 + real_conf/200})",
                f"rgba(255,68,102,{0.3 + fake_conf/200})"
            ],
            line=dict(color=["#00ff88", "#ff4466"], width=2)
        ),
        text=[f"{real_conf:.1f}%", f"{fake_conf:.1f}%"],
        textposition="outside",
        textfont=dict(family="Share Tech Mono", size=13, color=["#00ff88", "#ff4466"]),
        width=0.5
    ))
    fig.update_layout(
        height=220,
        margin=dict(t=20, b=30, l=10, r=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            tickfont=dict(family="Orbitron", size=10, color="#4a9eff"),
            gridcolor="rgba(0,255,204,0.05)",
            zeroline=False
        ),
        yaxis=dict(
            range=[0, 115],
            tickfont=dict(family="Share Tech Mono", size=9, color="#4a6070"),
            gridcolor="rgba(0,255,204,0.06)",
            zeroline=False
        ),
        showlegend=False
    )
    return fig

# ---------------------------
# HISTORY CHART
# ---------------------------
def make_history_chart(history):
    if len(history) < 2:
        return None
    df = pd.DataFrame(history)
    df["index"] = range(1, len(df)+1)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["index"], y=df["real_conf"],
        mode="lines+markers",
        name="Real %",
        line=dict(color="#00ff88", width=2),
        marker=dict(size=6, color="#00ff88",
                    symbol=["circle" if l=="REAL" else "x" if l=="FAKE" else "diamond" for l in df["label"]])
    ))
    fig.add_trace(go.Scatter(
        x=df["index"], y=df["fake_conf"],
        mode="lines+markers",
        name="Fake %",
        line=dict(color="#ff4466", width=2),
        marker=dict(size=6, color="#ff4466")
    ))
    fig.add_hline(y=70, line_dash="dot", line_color="rgba(0,255,136,0.3)", annotation_text="REAL threshold")
    fig.add_hline(y=45, line_dash="dot", line_color="rgba(255,68,102,0.3)", annotation_text="FAKE threshold")
    fig.update_layout(
        height=260,
        margin=dict(t=20, b=30, l=10, r=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title="Image #", tickfont=dict(family="Share Tech Mono", size=9, color="#4a6070"),
                   gridcolor="rgba(0,255,204,0.05)", zeroline=False),
        yaxis=dict(title="Confidence %", tickfont=dict(family="Share Tech Mono", size=9, color="#4a6070"),
                   gridcolor="rgba(0,255,204,0.06)", range=[0, 105], zeroline=False),
        legend=dict(font=dict(family="Share Tech Mono", size=10, color="#7899aa"),
                    bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,255,204,0.1)"),
    )
    return fig

# ---------------------------
# HEADER
# ---------------------------
st.markdown('<p class="hero-title">🛡️ AI vs REAL IMAGE DETECTOR</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">// CYBER FORENSICS ENGINE v2.0 // DEEP LEARNING ANALYSIS SYSTEM //</p>', unsafe_allow_html=True)

# Stats bar
total    = len(st.session_state.history)
n_real   = sum(1 for h in st.session_state.history if h["label"] == "REAL")
n_fake   = sum(1 for h in st.session_state.history if h["label"] == "FAKE")
n_maybe  = total - n_real - n_fake

m1, m2, m3, m4 = st.columns(4)
with m1:
    st.markdown(f'<div class="metric-box"><div class="metric-value">{total}</div><div class="metric-label">Scanned</div></div>', unsafe_allow_html=True)
with m2:
    st.markdown(f'<div class="metric-box"><div class="metric-value" style="color:#00ff88">{n_real}</div><div class="metric-label">Real</div></div>', unsafe_allow_html=True)
with m3:
    st.markdown(f'<div class="metric-box"><div class="metric-value" style="color:#ff4466">{n_fake}</div><div class="metric-label">Fake / AI</div></div>', unsafe_allow_html=True)
with m4:
    st.markdown(f'<div class="metric-box"><div class="metric-value" style="color:#ffaa00">{n_maybe}</div><div class="metric-label">Uncertain</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ---------------------------
# TABS
# ---------------------------
tab1, tab2, tab3 = st.tabs(["⚡  SINGLE SCAN", "📂  BATCH SCAN", "📊  SESSION HISTORY"])

# ─────────────────────────────────────────────────────
# TAB 1: SINGLE SCAN
# ─────────────────────────────────────────────────────
with tab1:
    left, right = st.columns([1, 1], gap="large")

    with left:
        st.markdown('<p class="section-header">// Upload Target Image</p>', unsafe_allow_html=True)
        uploaded_file = st.file_uploader("", type=["jpg", "png", "jpeg"], key="single")

        if uploaded_file:
            image = Image.open(uploaded_file).convert("RGB")
            st.image(image, use_container_width=True, caption="")

    with right:
        if uploaded_file:
            st.markdown('<p class="section-header">// Running Analysis</p>', unsafe_allow_html=True)

            # Loading animation
            with st.spinner(""):
                bar = st.progress(0)
                for i in range(0, 101, 5):
                    bar.progress(i)
                    time.sleep(0.015)
                bar.empty()

                try:
                    model = load_model()
                    result = predict(image, model)
                except Exception as e:
                    st.error(f"Model load error: {e}")
                    st.stop()

            # Save to history
            st.session_state.history.append({
                "filename": uploaded_file.name,
                "label": result["label"],
                "status": result["status"],
                "color": result["color"],
                "confidence": result["confidence"],
                "fake_conf": result["fake_conf"],
                "real_conf": result["real_conf"],
                "time": datetime.now().strftime("%H:%M:%S")
            })

            # Result label
            if result["color"] == "real":
                st.markdown(f'<div class="result-real">✅ &nbsp; REAL IMAGE — {result["real_conf"]:.1f}% CONFIDENCE</div>', unsafe_allow_html=True)
            elif result["color"] == "fake":
                st.markdown(f'<div class="result-fake">🚨 &nbsp; AI GENERATED — {result["fake_conf"]:.1f}% CONFIDENCE</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="result-uncertain">⚠️ &nbsp; UNCERTAIN — {result["confidence"]:.1f}% MAX CONFIDENCE</div>', unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Charts
            g1, g2 = st.columns(2)
            with g1:
                st.plotly_chart(make_gauge(result["fake_conf"], result["real_conf"], result["color"]),
                                use_container_width=True, config={"displayModeBar": False})
            with g2:
                st.plotly_chart(make_bar(result["fake_conf"], result["real_conf"]),
                                use_container_width=True, config={"displayModeBar": False})

            # Terminal
            status_class = {"real": "safe", "fake": "threat", "maybe": "warn"}[result["color"]]
            st.markdown(f"""
            <div class="terminal">
                <span class="prompt">&gt; </span>SYSTEM SCAN COMPLETE<br>
                <span class="prompt">&gt; </span>FILE: <span class="value">{uploaded_file.name}</span><br>
                <span class="prompt">&gt; </span>STATUS: <span class="{status_class}">{result["status"]}</span><br>
                <span class="prompt">&gt; </span>VERDICT: <span class="{status_class}">{result["label"]}</span><br>
                <span class="prompt">&gt; </span>REAL CONF: <span class="safe">{result["real_conf"]:.2f}%</span><br>
                <span class="prompt">&gt; </span>FAKE CONF: <span class="threat">{result["fake_conf"]:.2f}%</span><br>
                <span class="prompt">&gt; </span>TIMESTAMP: <span class="value">{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</span>
            </div>
            """, unsafe_allow_html=True)

        else:
            st.markdown("""
            <div style="height:400px; display:flex; align-items:center; justify-content:center; 
                        border:1px dashed rgba(0,255,204,0.1); border-radius:4px; margin-top:1rem;">
                <div style="text-align:center; font-family:'Share Tech Mono',monospace; color:rgba(0,255,204,0.3);">
                    <div style="font-size:2.5rem; margin-bottom:1rem;">⬡</div>
                    <div style="letter-spacing:0.2em; font-size:0.8rem;">AWAITING INPUT</div>
                    <div style="font-size:0.7rem; margin-top:0.5rem; opacity:0.6;">Upload image to begin forensic analysis</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────
# TAB 2: BATCH SCAN
# ─────────────────────────────────────────────────────
with tab2:
    st.markdown('<p class="section-header">// Batch Upload — Scan Multiple Images</p>', unsafe_allow_html=True)
    batch_files = st.file_uploader("", type=["jpg","png","jpeg"],
                                   accept_multiple_files=True, key="batch")

    if batch_files:
        try:
            model = load_model()
        except Exception as e:
            st.error(f"Model load error: {e}")
            st.stop()

        st.markdown(f"**{len(batch_files)} images queued for analysis**")
        overall_bar = st.progress(0)

        results_list = []
        cols_per_row = 3
        rows = [batch_files[i:i+cols_per_row] for i in range(0, len(batch_files), cols_per_row)]

        for row_idx, row_files in enumerate(rows):
            cols = st.columns(cols_per_row)
            for col_idx, f in enumerate(row_files):
                img = Image.open(f).convert("RGB")
                result = predict(img, model)
                results_list.append({"filename": f.name, **result})
                st.session_state.history.append({
                    "filename": f.name, **result,
                    "time": datetime.now().strftime("%H:%M:%S")
                })

                with cols[col_idx]:
                    st.image(img, use_container_width=True)
                    badge_color = {"real":"#00ff88","fake":"#ff4466","maybe":"#ffaa00"}[result["color"]]
                    badge_icon  = {"real":"✅","fake":"🚨","maybe":"⚠️"}[result["color"]]
                    st.markdown(f"""
                    <div style="text-align:center; font-family:'Share Tech Mono',monospace; 
                                font-size:0.75rem; color:{badge_color}; padding:0.3rem;
                                border:1px solid {badge_color}30; border-radius:3px; margin-top:0.3rem;">
                        {badge_icon} {result["label"]} &nbsp;|&nbsp; {result["confidence"]:.1f}%
                    </div>
                    """, unsafe_allow_html=True)

            overall_bar.progress(min((row_idx+1)*cols_per_row / len(batch_files), 1.0))

        overall_bar.empty()
        st.markdown("---")

        # Batch summary chart
        st.markdown('<p class="section-header">// Batch Summary</p>', unsafe_allow_html=True)
        labels = [r["label"] for r in results_list]
        counts = {"REAL": labels.count("REAL"), "FAKE": labels.count("FAKE"), "MAYBE AI": labels.count("MAYBE AI")}
        fig_pie = go.Figure(go.Pie(
            labels=list(counts.keys()),
            values=list(counts.values()),
            hole=0.6,
            marker=dict(colors=["#00ff88","#ff4466","#ffaa00"],
                        line=dict(color="#050a0e", width=3)),
            textfont=dict(family="Share Tech Mono", size=12),
        ))
        fig_pie.update_layout(
            height=280, margin=dict(t=20,b=20,l=20,r=20),
            paper_bgcolor="rgba(0,0,0,0)",
            legend=dict(font=dict(family="Share Tech Mono", size=11, color="#7899aa"),
                        bgcolor="rgba(0,0,0,0)"),
            annotations=[dict(text=f"<b>{len(batch_files)}</b><br><span style='font-size:10px'>SCANNED</span>",
                              x=0.5, y=0.5, font=dict(family="Orbitron", size=18, color="#00ffcc"),
                              showarrow=False)]
        )
        c1, c2 = st.columns([1, 2])
        with c1:
            st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar": False})
        with c2:
            st.markdown('<p class="section-header">// Results Table</p>', unsafe_allow_html=True)
            for r in results_list:
                color = {"real":"#00ff88","fake":"#ff4466","maybe":"#ffaa00"}[r["color"]]
                icon  = {"real":"✅","fake":"🚨","maybe":"⚠️"}[r["color"]]
                st.markdown(f"""
                <div class="history-row history-{r['color']}">
                    <span style="color:{color}">{icon}</span>
                    <span style="flex:1; color:#c8d8e8">{r['filename']}</span>
                    <span style="color:{color}">{r['label']}</span>
                    <span style="color:#4a6070">{r['confidence']:.1f}%</span>
                </div>
                """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────
# TAB 3: SESSION HISTORY
# ─────────────────────────────────────────────────────
with tab3:
    st.markdown('<p class="section-header">// Session Scan History</p>', unsafe_allow_html=True)

    if not st.session_state.history:
        st.markdown("""
        <div style="text-align:center; padding:3rem; font-family:'Share Tech Mono',monospace;
                    color:rgba(0,255,204,0.3); letter-spacing:0.2em;">
            NO SCAN RECORDS FOUND<br>
            <span style="font-size:0.7rem; opacity:0.6">Run some analyses first</span>
        </div>
        """, unsafe_allow_html=True)
    else:
        # History trend chart
        hchart = make_history_chart(st.session_state.history)
        if hchart:
            st.plotly_chart(hchart, use_container_width=True, config={"displayModeBar": False})

        st.markdown('<p class="section-header">// Scan Log</p>', unsafe_allow_html=True)

        for i, h in enumerate(reversed(st.session_state.history), 1):
            color = {"real":"#00ff88","fake":"#ff4466","maybe":"#ffaa00"}[h["color"]]
            icon  = {"real":"✅","fake":"🚨","maybe":"⚠️"}[h["color"]]
            st.markdown(f"""
            <div class="history-row history-{h['color']}">
                <span style="color:rgba(0,255,204,0.3); font-size:0.7rem">#{len(st.session_state.history)-i+1:03d}</span>
                <span style="flex:1; color:#c8d8e8">{h['filename']}</span>
                <span style="color:{color}">{icon} {h['label']}</span>
                <span style="color:#00ff88">R:{h['real_conf']:.0f}%</span>
                <span style="color:#ff4466">F:{h['fake_conf']:.0f}%</span>
                <span style="color:rgba(0,255,204,0.3); font-size:0.7rem">{h['time']}</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🗑️  Clear History"):
            st.session_state.history = []
            st.rerun()

# ---------------------------
# FOOTER
# ---------------------------
st.markdown("---")
st.markdown("""
<div style="text-align:center; font-family:'Share Tech Mono',monospace; font-size:0.75rem; 
            color:rgba(0,255,204,0.3); letter-spacing:0.15em; padding:0.5rem 0;">
    ⚡ CYBER AI DETECTION SYSTEM &nbsp;|&nbsp; DEEP LEARNING PROJECT &nbsp;|&nbsp; EfficientNet-B0
</div>
""", unsafe_allow_html=True)
