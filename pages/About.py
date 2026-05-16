import streamlit as st

st.set_page_config(page_title="About", page_icon="ℹ️", layout="wide")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;800&display=swap');
    * { font-family: 'Poppins', sans-serif; }
    .stApp { background: linear-gradient(160deg, #fff0f9 0%, #f5f0ff 35%, #f0f5ff 65%, #f0fff9 100%); }
    #MainMenu {visibility: hidden;} footer {visibility: hidden;} header {visibility: hidden;}

    .page-title {
        font-size: 36px; font-weight: 800;
        background: linear-gradient(135deg, #f43f8e, #a855f7, #6366f1);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        margin-bottom: 4px;
    }
    .page-sub { font-size: 15px; color: #9ca3af; margin-bottom: 32px; }

    .about-card {
        background: white; border-radius: 24px; padding: 32px;
        border: 1.5px solid #fce7f3;
        box-shadow: 0 4px 24px rgba(244,63,142,0.07);
        margin-bottom: 20px;
    }
    .section-title {
        font-size: 20px; font-weight: 800; color: #1e1b4b;
        margin-bottom: 16px;
    }
    .body-text {
        font-size: 14px; color: #64748b; line-height: 1.8;
    }

    .team-card {
        background: white; border-radius: 20px; padding: 28px 20px;
        border: 1.5px solid #fce7f3; text-align: center;
        box-shadow: 0 4px 20px rgba(244,63,142,0.07);
        transition: 0.3s;
    }
    .team-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 32px rgba(168,85,247,0.15);
        border-color: #d8b4fe;
    }
    .team-avatar {
        width: 72px; height: 72px; border-radius: 50%;
        background: linear-gradient(135deg, #f43f8e, #a855f7);
        display: flex; align-items: center; justify-content: center;
        font-size: 28px; margin: 0 auto 16px auto;
        box-shadow: 0 4px 16px rgba(168,85,247,0.3);
    }
    .team-name {
        font-size: 18px; font-weight: 800; color: #1e1b4b; margin-bottom: 4px;
    }
    .team-role {
        font-size: 13px; font-weight: 600; color: #a855f7; margin-bottom: 12px;
    }
    .team-work {
        font-size: 12.5px; color: #9ca3af; line-height: 1.7; text-align: left;
    }

    .tech-badge {
        display: inline-block; padding: 6px 16px; border-radius: 999px;
        font-size: 12px; font-weight: 600; margin: 4px;
        background: #f3e8ff; color: #7c3aed;
        border: 1px solid #e9d5ff;
    }

    .step-item {
        display: flex; gap: 16px; align-items: flex-start;
        margin-bottom: 20px;
    }
    .step-circle {
        min-width: 36px; height: 36px; border-radius: 50%;
        background: linear-gradient(135deg, #f43f8e, #a855f7);
        color: white; font-weight: 800; font-size: 14px;
        display: flex; align-items: center; justify-content: center;
        box-shadow: 0 4px 12px rgba(168,85,247,0.3);
    }
    .step-content-title {
        font-size: 14px; font-weight: 700; color: #1e1b4b; margin-bottom: 4px;
    }
    .step-content-desc {
        font-size: 13px; color: #9ca3af; line-height: 1.6;
    }
    </style>
""", unsafe_allow_html=True)

# ── HEADER ──
st.markdown('<div class="page-title">ℹ️ About TrendSense</div>', unsafe_allow_html=True)
st.markdown('<div class="page-sub">Learn about the project, the team, and the technology behind TrendSense</div>', unsafe_allow_html=True)

# ── ABOUT PROJECT ──
st.markdown("""
<div class="about-card">
    <div class="section-title">🚀 What is TrendSense?</div>
    <div class="body-text">
        TrendSense is an AI-powered Instagram Trend Prediction Engine that predicts which hashtags, 
        reels, and audio clips will go viral on Instagram — before they actually trend. 
        It gives marketers, brands, and content creators a 24–72 hour head start to prepare 
        campaigns and ride the wave at the perfect time.<br><br>
        Built as a Final Year Project for the AI-DS domain, TrendSense combines real-time data 
        collection, natural language processing, machine learning, and news intelligence to deliver 
        accurate and actionable trend predictions.
    </div>
</div>
""", unsafe_allow_html=True)

# ── HOW IT WORKS ──
st.markdown("""
<div class="about-card">
    <div class="section-title">⚙️ How It Works</div>
""", unsafe_allow_html=True)

steps = [
    ("1", "Data Collection", "Fetches real-time data from Google Trends API and News API to track topic interest and upcoming events"),
    ("2", "Preprocessing", "Cleans raw text, removes noise, extracts hashtags and runs tokenization using NLTK and SpaCy"),
    ("3", "Sentiment Analysis", "Analyses the emotional tone of topics using VaderSentiment to measure excitement levels"),
    ("4", "ML Prediction", "Runs data through a Random Forest classifier (85% accuracy) to generate a Trend Probability Score"),
    ("5", "News Event Boost", "Detects upcoming concerts, releases and events from news and boosts the trend score accordingly"),
    ("6", "Dashboard", "Displays all predictions, graphs and alerts on a real-time Streamlit dashboard"),
]

for num, title, desc in steps:
    st.markdown(f"""
    <div class="step-item">
        <div class="step-circle">{num}</div>
        <div>
            <div class="step-content-title">{title}</div>
            <div class="step-content-desc">{desc}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# ── TEAM ──
st.markdown("### 👩‍💻 Meet the Team")
st.markdown("<br>", unsafe_allow_html=True)

t1, t2, t3 = st.columns(3)

with t1:
    st.markdown("""
    <div class="team-card">
        <div class="team-avatar">👩‍💻</div>
        <div class="team-name">Anushka</div>
        <div class="team-role">ML & Backend Lead</div>
        <div class="team-work">
            • Data collection module<br>
            • ML model development<br>
            • Trend score engine<br>
            • Backend integration<br>
            • Project coordination
        </div>
    </div>
    """, unsafe_allow_html=True)

with t2:
    st.markdown("""
    <div class="team-card">
        <div class="team-avatar">👩‍🔬</div>
        <div class="team-name">Tulika</div>
        <div class="team-role">Data & NLP Lead</div>
        <div class="team-work">
            • Data preprocessing pipeline<br>
            • Sentiment analysis module<br>
            • Hashtag extraction<br>
            • Exploratory data analysis<br>
            • Dataset management
        </div>
    </div>
    """, unsafe_allow_html=True)

with t3:
    st.markdown("""
    <div class="team-card">
        <div class="team-avatar">🎨</div>
        <div class="team-name">Chitranshi</div>
        <div class="team-role">Frontend & Dashboard Lead</div>
        <div class="team-work">
            • Streamlit dashboard UI<br>
            • Charts & visualizations<br>
            • Alert notification system<br>
            • App pages design<br>
            • Presentation & demo
        </div>
    </div>
    """, unsafe_allow_html=True)

# ── TECH STACK ──
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("""
<div class="about-card">
    <div class="section-title">🛠️ Technology Stack</div>
    <div style="margin-bottom:12px">
        <span style="font-size:13px; font-weight:600; color:#64748b;">
        Data Collection</span><br>
        <span class="tech-badge">Google Trends API</span>
        <span class="tech-badge">News API</span>
        <span class="tech-badge">Instaloader</span>
        <span class="tech-badge">Pytrends</span>
    </div>
    <div style="margin-bottom:12px">
        <span style="font-size:13px; font-weight:600; color:#64748b;">
        Data Processing</span><br>
        <span class="tech-badge">Python</span>
        <span class="tech-badge">Pandas</span>
        <span class="tech-badge">NumPy</span>
        <span class="tech-badge">NLTK</span>
    </div>
    <div style="margin-bottom:12px">
        <span style="font-size:13px; font-weight:600; color:#64748b;">
        Machine Learning</span><br>
        <span class="tech-badge">Scikit-learn</span>
        <span class="tech-badge">Random Forest</span>
        <span class="tech-badge">XGBoost</span>
    </div>
    <div style="margin-bottom:12px">
        <span style="font-size:13px; font-weight:600; color:#64748b;">
        NLP & Sentiment</span><br>
        <span class="tech-badge">VaderSentiment</span>
        <span class="tech-badge">SpaCy</span>
    </div>
    <div>
        <span style="font-size:13px; font-weight:600; color:#64748b;">
        Dashboard & Visualization</span><br>
        <span class="tech-badge">Streamlit</span>
        <span class="tech-badge">Plotly</span>
        <span class="tech-badge">Chart.js</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── FOOTER ──
st.markdown("""
<div style="text-align:center; padding: 40px 0 20px 0;">
    <div style="font-size:24px; font-weight:800;
    background: linear-gradient(135deg, #f43f8e, #a855f7, #6366f1);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
    TrendSense</div>
    <div style="font-size:13px; color:#9ca3af; margin-top:6px;">
    Final Year Project · AI-DS Domain · 2025–2026</div>
    <div style="font-size:12px; color:#c4b5fd; margin-top:4px;">
    Built with 💜 using Python & Streamlit</div>
</div>
""", unsafe_allow_html=True)