import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from data_collector import get_rising_topics_india, get_news_sentiment

@st.cache_data(ttl=3600)
def fetch_rising_topics():
    return get_rising_topics_india()

@st.cache_data(ttl=3600)
def fetch_news(topic, key):
    return get_news_sentiment(topic, key)

st.set_page_config(
    page_title="TrendSense",
    page_icon="📈",
    layout="wide"
)

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;800&display=swap');
    * { font-family: 'Poppins', sans-serif; }
    .stApp {
        background: linear-gradient(160deg, #fff0f9 0%, #f5f0ff 35%, #f0f5ff 65%, #f0fff9 100%);
    }
    #MainMenu {visibility: hidden;} footer {visibility: hidden;} header {visibility: hidden;}

    .hero { text-align: center; padding: 60px 20px 20px 20px; }
    .hero-badge {
        display: inline-block;
        background: linear-gradient(90deg, #fda4af, #c084fc, #818cf8);
        color: white; padding: 6px 20px; border-radius: 999px;
        font-size: 13px; font-weight: 600; margin-bottom: 24px;
        box-shadow: 0 4px 16px rgba(192,132,252,0.3);
    }
    .hero-title {
        font-size: 64px; font-weight: 800;
        background: linear-gradient(135deg, #f43f8e, #a855f7, #6366f1);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        line-height: 1.1; margin-bottom: 16px;
    }
    .hero-sub {
        font-size: 17px; color: #9ca3af; max-width: 520px;
        margin: 0 auto 36px auto; line-height: 1.7;
    }
    .stat-row {
        display: flex; justify-content: center;
        gap: 16px; flex-wrap: wrap; margin-bottom: 60px;
    }
    .stat-pill {
        background: white; border-radius: 999px; padding: 10px 24px;
        display: flex; align-items: center; gap: 10px;
        box-shadow: 0 4px 20px rgba(244,63,142,0.1);
        border: 1.5px solid #fce7f3;
    }
    .stat-num {
        font-size: 20px; font-weight: 800;
        background: linear-gradient(90deg, #f43f8e, #a855f7);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .stat-lbl { font-size: 13px; color: #9ca3af; font-weight: 500; }

    .section-label {
        text-align: center; font-size: 12px; font-weight: 700;
        background: linear-gradient(90deg, #f43f8e, #a855f7);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        letter-spacing: 3px; text-transform: uppercase; margin-bottom: 10px;
    }
    .section-title {
        text-align: center; font-size: 32px; font-weight: 800;
        color: #1e1b4b; margin-bottom: 8px;
    }
    .section-sub {
        text-align: center; font-size: 15px;
        color: #9ca3af; margin-bottom: 40px;
    }

    /* TRENDING CARDS */
    .trend-card {
        background: white; border-radius: 20px; padding: 20px;
        border: 1.5px solid #fce7f3;
        box-shadow: 0 4px 20px rgba(244,63,142,0.07);
        transition: 0.3s; height: 100%;
    }
    .trend-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 32px rgba(168,85,247,0.15);
        border-color: #d8b4fe;
    }
    .trend-rank {
        font-size: 12px; font-weight: 700; color: #a855f7;
        text-transform: uppercase; letter-spacing: 1px; margin-bottom: 8px;
    }
    .trend-name {
        font-size: 18px; font-weight: 800; color: #1e1b4b; margin-bottom: 12px;
    }
    .trend-score-bar-bg {
        background: #f3e8ff; border-radius: 999px;
        height: 8px; margin-bottom: 10px; overflow: hidden;
    }
    .trend-score-bar {
        height: 8px; border-radius: 999px;
        background: linear-gradient(90deg, #f43f8e, #a855f7);
    }
    .trend-meta {
        display: flex; justify-content: space-between; align-items: center;
    }
    .trend-score-text {
        font-size: 22px; font-weight: 800;
        background: linear-gradient(135deg, #f43f8e, #a855f7);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .trend-growth-up   { font-size: 13px; font-weight: 600; color: #059669; }
    .trend-growth-down { font-size: 13px; font-weight: 600; color: #dc2626; }

    /* FEATURE CARDS */
    .card {
        background: white; border-radius: 24px; padding: 28px 24px;
        border: 1.5px solid #fce7f3;
        box-shadow: 0 4px 24px rgba(244,63,142,0.07);
        height: 100%; transition: 0.3s;
    }
    .card:hover {
        transform: translateY(-6px);
        box-shadow: 0 16px 40px rgba(168,85,247,0.15);
        border-color: #e879f9;
    }
    .card-icon  { font-size: 34px; margin-bottom: 14px; display: block; }
    .card-title { font-size: 16px; font-weight: 700; color: #1e1b4b; margin-bottom: 8px; }
    .card-desc  { font-size: 13.5px; color: #9ca3af; line-height: 1.7; }
    .card-tag   {
        display: inline-block; margin-top: 14px; font-size: 11px;
        font-weight: 700; padding: 4px 12px; border-radius: 999px;
    }
    .accent-pink   { border-top: 4px solid #f9a8d4; }
    .accent-purple { border-top: 4px solid #d8b4fe; }
    .accent-blue   { border-top: 4px solid #a5b4fc; }
    .accent-peach  { border-top: 4px solid #fdba74; }
    .accent-mint   { border-top: 4px solid #6ee7b7; }
    .accent-yellow { border-top: 4px solid #fde68a; }
    .tag-pink   { background: #fce7f3; color: #db2777; }
    .tag-purple { background: #f3e8ff; color: #9333ea; }
    .tag-blue   { background: #ede9fe; color: #6366f1; }
    .tag-peach  { background: #fff7ed; color: #ea580c; }
    .tag-mint   { background: #ecfdf5; color: #059669; }
    .tag-yellow { background: #fffbeb; color: #d97706; }

    /* CTA */
    .cta-box {
        background: linear-gradient(135deg, #f43f8e, #a855f7, #6366f1);
        border-radius: 28px; padding: 54px 40px; text-align: center;
        margin: 20px 0 40px 0;
        box-shadow: 0 20px 60px rgba(168,85,247,0.25);
    }
    .cta-title { font-size: 32px; font-weight: 800; color: white; margin-bottom: 10px; }
    .cta-sub   { font-size: 15px; color: rgba(255,255,255,0.75); margin-bottom: 30px; }
    .stButton > button {
        background: white; color: #a855f7; border: none;
        padding: 14px 40px; border-radius: 999px; font-size: 15px;
        font-weight: 700; box-shadow: 0 4px 20px rgba(0,0,0,0.12); width: 100%;
    }
    .footer-text {
        text-align: center; font-size: 13px; color: #c4b5fd;
        padding: 20px 0 40px 0;
    }
    </style>
""", unsafe_allow_html=True)

# ── HERO ──
st.markdown("""
<div class="hero">
    <div class="hero-badge">✨ AI-Powered Trend Intelligence</div>
    <div class="hero-title">Predict What's Going<br>Viral Next on Instagram</div>
    <div class="hero-sub">TrendSense uses Machine Learning to detect viral hashtags,
    reels & audio clips 24–72 hours before they peak —
    so you're always first.</div>
</div>
""", unsafe_allow_html=True)

# ── STATS ──
st.markdown("""
<div class="stat-row">
    <div class="stat-pill"><span class="stat-num">85%</span><span class="stat-lbl">Model Accuracy</span></div>
    <div class="stat-pill"><span class="stat-num">72h</span><span class="stat-lbl">Early Warning</span></div>
    <div class="stat-pill"><span class="stat-num">3+</span><span class="stat-lbl">Data Sources</span></div>
    <div class="stat-pill"><span class="stat-num">Live</span><span class="stat-lbl">Real-Time Alerts</span></div>
</div>
""", unsafe_allow_html=True)

# ── TRENDING RIGHT NOW ──
st.markdown('<div class="section-label">Live Intelligence</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">🔥 Trending Right Now in India</div>', unsafe_allow_html=True)
st.markdown('<div class="section-sub">Topics gaining momentum on Google & Instagram right now</div>', unsafe_allow_html=True)

with st.spinner("Fetching live trending topics in India..."):
    rising = fetch_rising_topics()

if rising:
    items   = list(rising.items())
    top5    = items[:5]
    next5   = items[5:10]

    # Top 5
    cols = st.columns(5)
    for i, (topic, data) in enumerate(top5):
        growth     = data['growth']
        score      = data['score']
        growth_str = f"▲ +{growth:.1f}%" if growth >= 0 else f"▼ {growth:.1f}%"
        growth_cls = "trend-growth-up" if growth >= 0 else "trend-growth-down"
        bar_width  = min(100, score)

        with cols[i]:
            st.markdown(f"""
            <div class="trend-card">
                <div class="trend-rank">#{i+1} Rising</div>
                <div class="trend-name">{topic}</div>
                <div class="trend-score-bar-bg">
                    <div class="trend-score-bar" style="width:{bar_width}%"></div>
                </div>
                <div class="trend-meta">
                    <span class="trend-score-text">{score}</span>
                    <span class="{growth_cls}">{growth_str}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Next 5
    cols2 = st.columns(5)
    for i, (topic, data) in enumerate(next5):
        growth     = data['growth']
        score      = data['score']
        growth_str = f"▲ +{growth:.1f}%" if growth >= 0 else f"▼ {growth:.1f}%"
        growth_cls = "trend-growth-up" if growth >= 0 else "trend-growth-down"
        bar_width  = min(100, score)

        with cols2[i]:
            st.markdown(f"""
            <div class="trend-card">
                <div class="trend-rank">#{i+6} Rising</div>
                <div class="trend-name">{topic}</div>
                <div class="trend-score-bar-bg">
                    <div class="trend-score-bar" style="width:{bar_width}%"></div>
                </div>
                <div class="trend-meta">
                    <span class="trend-score-text">{score}</span>
                    <span class="{growth_cls}">{growth_str}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col_a, col_b, col_c = st.columns([2,1,2])
    with col_b:
        if st.button("🔄 Refresh Trends"):
            st.rerun()
else:
    st.info("⏳ Could not fetch live trends right now. Please refresh in a moment.")

# ── TOPICS TO WATCH ──
st.markdown("<br>", unsafe_allow_html=True)
st.markdown('<div class="section-label">Creator Intelligence</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">👀 Topics to Watch in Next 24 Hours</div>', unsafe_allow_html=True)
st.markdown('<div class="section-sub">AI-picked topics that creators should post about TODAY for maximum reach</div>', unsafe_allow_html=True)

NEWS_API_KEY = "3e7a1254c9994cbdb6dc5d4649b7691c"

# Pick top 6 rising topics and enrich with news
watch_topics = []
if rising:
    for topic, data in list(rising.items())[:6]:
        news = fetch_news(topic, NEWS_API_KEY)
        has_news    = news and news['event_count'] > 0
        final_score = min(100, data['score'] + (news['event_boost'] if news else 0))
        growth      = data['growth']

        # Recommendation reason
        if growth > 100:
            reason = "🚀 Explosive growth in last 24h"
        elif growth > 50:
            reason = "📈 Strong upward momentum"
        elif growth > 20:
            reason = "👀 Steadily gaining interest"
        elif has_news:
            reason = "📰 Event/news driving buzz"
        else:
            reason = "💡 Consistent engagement"

        # Content tip
        tips = {
            'Tech News'      : "Post a reel reacting to latest tech news",
            'Startup India'  : "Share a startup story or funding news",
            'Skincare'       : "Post a skincare routine or product review",
            'Travel India'   : "Share a hidden gem travel destination",
            'Cricket'        : "Post match predictions or highlights",
            'Fashion'        : "Style a trending outfit or lookbook",
            'Bollywood'      : "React to latest Bollywood news or songs",
            'Food Vlog'      : "Post a quick recipe or food review",
            'Instagram Reels': "Create a trending audio reel",
            'Trending Songs' : "Use the trending song in your next reel",
        }
        tip = tips.get(topic, "Create engaging content around this topic")

        watch_topics.append({
            'topic'      : topic,
            'score'      : final_score,
            'growth'     : growth,
            'reason'     : reason,
            'tip'        : tip,
            'has_news'   : has_news,
        })

    # Sort by score
    watch_topics = sorted(watch_topics, key=lambda x: x['score'], reverse=True)

    # Display 2 rows of 3
    for row_start in [0, 3]:
        row_topics = watch_topics[row_start:row_start+3]
        if not row_topics:
            break
        cols = st.columns(3)
        for i, t in enumerate(row_topics):
            growth     = t['growth']
            growth_str = ("▲ +" + f"{growth:.1f}%") if growth >= 0 else ("▼ " + f"{growth:.1f}%")
            growth_col = "#059669" if growth >= 0 else "#dc2626"
            badge      = '<span style="background:#fce7f3;color:#db2777;padding:2px 10px;border-radius:999px;font-size:11px;font-weight:700;">📰 News Boost</span>' if t['has_news'] else ''
            score_val  = int(t['score'])
            topic_name = t['topic']
            reason_txt = t['reason']
            tip_txt    = t['tip']

            html = (
                '<div style="background:white;border-radius:24px;padding:24px;border:1.5px solid #fce7f3;box-shadow:0 4px 24px rgba(244,63,142,0.07);margin-bottom:16px;">'
                '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">'
                '<div style="font-size:18px;font-weight:800;color:#1e1b4b;">' + topic_name + '</div>'
                + badge +
                '</div>'
                '<div style="font-size:13px;color:#9ca3af;margin-bottom:12px;">' + reason_txt + '</div>'
                '<div style="background:#f3e8ff;border-radius:12px;padding:12px;margin-bottom:12px;">'
                '<div style="font-size:11px;font-weight:700;color:#7c3aed;text-transform:uppercase;letter-spacing:0.5px;margin-bottom:4px;">💡 Creator Tip</div>'
                '<div style="font-size:13px;color:#1e1b4b;">' + tip_txt + '</div>'
                '</div>'
                '<div style="display:flex;justify-content:space-between;align-items:center;">'
                '<div style="font-size:24px;font-weight:800;color:#a855f7;">' + str(score_val) + '<span style="font-size:13px;color:#9ca3af;">/100</span></div>'
                '<div style="font-size:13px;font-weight:700;color:' + growth_col + ';">' + growth_str + '</div>'
                '</div>'
                '</div>'
            )

            with cols[i]:
                st.markdown(html, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
else:
    st.info("⏳ Topics to Watch will appear once live trends are loaded. Please refresh in a moment.")

# ── FEATURES ──
st.markdown("<br>", unsafe_allow_html=True)
st.markdown('<div class="section-label">Features</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">Everything You Need to Stay Ahead</div>', unsafe_allow_html=True)
st.markdown('<div class="section-sub">Six powerful AI modules working together to predict trends before they explode</div>', unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)
with c1:
    st.markdown("""<div class="card accent-pink">
        <span class="card-icon">🔍</span>
        <div class="card-title">Hashtag Velocity Tracker</div>
        <div class="card-desc">Monitors growth rate of hashtags in real-time and flags sudden spikes before they hit the explore page</div>
        <span class="card-tag tag-pink">NLP + Time Series</span>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown("""<div class="card accent-purple">
        <span class="card-icon">🎵</span>
        <div class="card-title">Audio Trend Detection</div>
        <div class="card-desc">Tracks which audio clips are being rapidly adopted by creators — the strongest signal for viral reels</div>
        <span class="card-tag tag-purple">Reel Intelligence</span>
    </div>""", unsafe_allow_html=True)
with c3:
    st.markdown("""<div class="card accent-blue">
        <span class="card-icon">📊</span>
        <div class="card-title">Virality Score Engine</div>
        <div class="card-desc">Assigns a 0–100% Trend Probability Score with estimated time-to-peak for every tracked topic</div>
        <span class="card-tag tag-blue">ML Classifier</span>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
c4, c5, c6 = st.columns(3)
with c4:
    st.markdown("""<div class="card accent-peach">
        <span class="card-icon">🌍</span>
        <div class="card-title">Geo Spread Analysis</div>
        <div class="card-desc">Detects when a trend is spreading city to city — a reliable signal that national virality is incoming</div>
        <span class="card-tag tag-peach">Geo Intelligence</span>
    </div>""", unsafe_allow_html=True)
with c5:
    st.markdown("""<div class="card accent-mint">
        <span class="card-icon">💬</span>
        <div class="card-title">Sentiment Analysis</div>
        <div class="card-desc">Reads comment emotion in real-time — excitement and humour in comments predict how far a post spreads</div>
        <span class="card-tag tag-mint">BERT + Vader</span>
    </div>""", unsafe_allow_html=True)
with c6:
    st.markdown("""<div class="card accent-yellow">
        <span class="card-icon">🔔</span>
        <div class="card-title">Smart Alert System</div>
        <div class="card-desc">Get notified the moment a topic shows early viral signals — before your competitors even notice it</div>
        <span class="card-tag tag-yellow">Real-Time</span>
    </div>""", unsafe_allow_html=True)

# ── CTA ──
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
<div class="cta-box">
    <div class="cta-title">Ready to Predict the Next Viral Trend? 🚀</div>
    <div class="cta-sub">Go to Trend Predictor to search any topic or check Trend Analytics to compare multiple topics</div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="footer-text">TrendSense · Built with Python & Streamlit · Final Year Project 2025–26</div>', unsafe_allow_html=True)