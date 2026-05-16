import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_collector import get_google_trends, calculate_trend_score, get_news_sentiment
from preprocessor import get_sentiment
from model import predict_trend, train_model, save_model, generate_training_data, load_model
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import pickle
import os

st.set_page_config(page_title="Trend Predictor", page_icon="🔮", layout="wide")

# ── CSS ──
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

    .result-card {
        background: white; border-radius: 24px; padding: 32px;
        border: 2px solid #f3e8ff;
        box-shadow: 0 8px 32px rgba(168,85,247,0.1);
        text-align: center; margin: 20px 0;
    }
    .result-keyword {
        font-size: 28px; font-weight: 800; color: #1e1b4b; margin-bottom: 8px;
    }
    .result-score {
        font-size: 72px; font-weight: 800;
        background: linear-gradient(135deg, #f43f8e, #a855f7);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        line-height: 1;
    }
    .result-label { font-size: 14px; color: #9ca3af; margin-bottom: 16px; }
    .result-verdict { font-size: 22px; font-weight: 700; margin: 12px 0; }
    .result-time {
        display: inline-block; background: #f3e8ff; color: #7c3aed;
        padding: 6px 18px; border-radius: 999px; font-size: 13px; font-weight: 600;
    }

    .metric-card {
        background: white; border-radius: 16px; padding: 20px;
        border: 1.5px solid #fce7f3; text-align: center;
        box-shadow: 0 4px 16px rgba(244,63,142,0.07);
    }
    .metric-value {
        font-size: 28px; font-weight: 800;
        background: linear-gradient(135deg, #f43f8e, #a855f7);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .metric-label { font-size: 12px; color: #9ca3af; font-weight: 500; margin-top: 4px; }

    .stButton > button {
        background: linear-gradient(135deg, #f43f8e, #a855f7, #6366f1);
        color: white; border: none; padding: 14px 40px;
        border-radius: 999px; font-size: 15px; font-weight: 700;
        width: 100%; box-shadow: 0 4px 20px rgba(168,85,247,0.3);
    }
    </style>
""", unsafe_allow_html=True)

# ── ENSURE MODEL EXISTS ──
if not os.path.exists('models/trend_model.pkl'):
    with st.spinner('Training AI model for first time...'):
        df = generate_training_data(500)
        model, scaler = train_model(df)
        save_model(model, scaler)

# ── HEADER ──
st.markdown('<div class="page-title">🔮 Trend Predictor</div>', unsafe_allow_html=True)
st.markdown('<div class="page-sub">Enter any keyword, hashtag or topic to predict its viral potential on Instagram</div>', unsafe_allow_html=True)

# ── INPUT SECTION ──
col1, col2 = st.columns([3, 1])
with col1:
    keyword = st.text_input("Keyword", placeholder="e.g. BookTok, SabrinaCarpenter, Aesthetic..",label_visibility="collapsed")
with col2:
    predict_btn = st.button("🔮 Predict Trend")

# ── PREDICTION ──
if predict_btn and keyword:
    with st.spinner(f'Analysing "{keyword}"...'):

        trend_data = get_google_trends([keyword], timeframe='now 7-d')

        if trend_data is not None and keyword in trend_data.columns:
            series = trend_data[keyword]
            avg_interest = float(series.mean())

            # ✅ FIXED GROWTH RATE
            start = max(series.iloc[0], 1)
            growth_rate = float(((series.iloc[-1] - start) / start) * 100)

            rolling_avg = float(series.rolling(3).mean().iloc[-1])
            hour = datetime.now().hour
        else:
            # ✅ FALLBACK MESSAGE
            st.warning("⚠️ Could not fetch live data, using fallback values.")
            avg_interest = 10
            growth_rate = 5
            rolling_avg = 10
            hour = datetime.now().hour

        sentiment = get_sentiment(keyword)
        sentiment_score = sentiment['score']

        # API KEY
        NEWS_API_KEY = "3e7a1254c9994cbdb6dc5d4649b7691c"

        news_data = get_news_sentiment(keyword, NEWS_API_KEY)
        event_boost = news_data['event_boost'] if news_data else 0
        has_event = news_data['event_headlines'] if news_data else []

        result = predict_trend(
            keyword, avg_interest, growth_rate,
            rolling_avg, hour, sentiment_score
        )

        if result and event_boost > 0:
            result['trend_score'] = min(100, result['trend_score'] + event_boost)
            result['time_to_peak'] = "Within 24 hours" if result['trend_score'] >= 60 else result['time_to_peak']
            result['verdict'] = "🔥 Likely to Trend!" if result['trend_score'] >= 50 else result['verdict']

        if result:
            st.markdown(f"""
            <div class="result-card">
                <div class="result-keyword">#{keyword}</div>
                <div class="result-score">{result['trend_score']}</div>
                <div class="result-label">Trend Probability Score / 100</div>
                <div class="result-verdict">{result['verdict']}</div>
                <span class="result-time">⏱ {result['time_to_peak']}</span>
            </div>
            """, unsafe_allow_html=True)

            m1, m2, m3, m4 = st.columns(4)
            with m1:
                st.markdown(f"""<div class="metric-card">
                    <div class="metric-value">{avg_interest:.1f}</div>
                    <div class="metric-label">Avg Interest</div>
                </div>""", unsafe_allow_html=True)
            with m2:
                st.markdown(f"""<div class="metric-card">
                    <div class="metric-value">{growth_rate:.1f}%</div>
                    <div class="metric-label">Growth Rate</div>
                </div>""", unsafe_allow_html=True)
            with m3:
                st.markdown(f"""<div class="metric-card">
                    <div class="metric-value">{sentiment['label'].title()}</div>
                    <div class="metric-label">Sentiment</div>
                </div>""", unsafe_allow_html=True)
            with m4:
                st.markdown(f"""<div class="metric-card">
                    <div class="metric-value">{sentiment_score:.2f}</div>
                    <div class="metric-label">Sentiment Score</div>
                </div>""", unsafe_allow_html=True)
            # ── SIGNAL BREAKDOWN ──
            if result.get('signals'):
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("### 🧠 AI Signal Breakdown")
                st.markdown("<p style='font-size:13px; color:#9ca3af;'>How TrendSense calculated this score</p>", unsafe_allow_html=True)

                signals = result['signals']
                max_signal = {'Interest Level': 30, 'Growth Rate': 30,
                              'Sentiment': 20, 'Peak Hours': 10, 'Stability': 10}

                s1, s2, s3, s4, s5 = st.columns(5)
                signal_cols = [s1, s2, s3, s4, s5]
                signal_icons = ['📊', '📈', '💬', '⏰', '📉']

                for i, (signal_name, signal_val) in enumerate(signals.items()):
                    max_val = max_signal[signal_name]
                    pct     = int((signal_val / max_val) * 100)
                    with signal_cols[i]:
                        st.markdown(f"""
                        <div style="background:white; border-radius:16px; padding:16px;
                        border:1.5px solid #fce7f3; text-align:center;
                        box-shadow: 0 4px 16px rgba(244,63,142,0.07);">
                            <div style="font-size:24px">{signal_icons[i]}</div>
                            <div style="font-size:11px; color:#9ca3af; font-weight:600;
                            text-transform:uppercase; letter-spacing:0.5px; margin:6px 0 4px">
                            {signal_name}</div>
                            <div style="font-size:20px; font-weight:800;
                            background: linear-gradient(135deg, #f43f8e, #a855f7);
                            -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                            {signal_val}/{max_val}</div>
                            <div style="background:#f3e8ff; border-radius:999px;
                            height:6px; margin-top:8px; overflow:hidden;">
                                <div style="width:{pct}%; height:6px; border-radius:999px;
                                background: linear-gradient(90deg, #f43f8e, #a855f7);"></div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

            # ── NEWS EVENTS ── (only once ✅)
            if has_event:
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("### 📰 Upcoming Events Detected")
                for headline in has_event:
                    st.markdown(f"""
                    <div style="background:white; border-left: 4px solid #a855f7;
                    border-radius: 12px; padding: 14px 18px; margin-bottom: 10px;
                    box-shadow: 0 2px 12px rgba(168,85,247,0.08);">
                        <span style="font-size:13px; color:#1e1b4b; font-weight:500;">
                        📌 {headline}</span>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown(f"""
                <div style="background:#f3e8ff; border-radius:12px;
                padding:12px 18px; margin-top:8px;">
                    <span style="color:#7c3aed; font-weight:700; font-size:13px;">
                    ⚡ Event Boost Applied: +{event_boost} points added to Trend Score</span>
                </div>
                """, unsafe_allow_html=True)

            if trend_data is not None and keyword in trend_data.columns:
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("### 📈 Interest Over Time")

                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=trend_data.index,
                    y=trend_data[keyword],
                    mode='lines+markers',
                    name=keyword,
                    line=dict(color='#a855f7', width=3),
                    marker=dict(size=6, color='#f43f8e'),
                    fill='tozeroy',
                    fillcolor='rgba(168,85,247,0.1)'
                ))

                fig.update_layout(
                    plot_bgcolor='white',
                    paper_bgcolor='white',
                    font=dict(family='Poppins'),
                    xaxis=dict(showgrid=True, gridcolor='#f3f4f6'),
                    yaxis=dict(showgrid=True, gridcolor='#f3f4f6', title='Interest Level'),
                    margin=dict(l=20, r=20, t=20, b=20),
                    height=300
                )

                st.plotly_chart(fig, width='stretch')

elif predict_btn and not keyword:
    st.warning("Please enter a keyword to predict!")