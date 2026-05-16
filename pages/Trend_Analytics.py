import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_collector import get_google_trends, get_news_sentiment
from preprocessor import get_sentiment
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(page_title="Trend Analytics", page_icon="📈", layout="wide")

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

    .info-card {
        background: white; border-radius: 20px; padding: 24px;
        border: 1.5px solid #fce7f3;
        box-shadow: 0 4px 20px rgba(244,63,142,0.07);
        margin-bottom: 16px;
    }
    .info-title {
        font-size: 14px; font-weight: 700; color: #9ca3af;
        text-transform: uppercase; letter-spacing: 1px; margin-bottom: 8px;
    }
    .info-value {
        font-size: 32px; font-weight: 800;
        background: linear-gradient(135deg, #f43f8e, #a855f7);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }

    .sentiment-positive { color: #059669; font-weight: 700; }
    .sentiment-negative { color: #dc2626; font-weight: 700; }
    .sentiment-neutral  { color: #d97706; font-weight: 700; }

    .news-card {
        background: white; border-left: 4px solid #a855f7;
        border-radius: 12px; padding: 14px 18px; margin-bottom: 10px;
        box-shadow: 0 2px 12px rgba(168,85,247,0.08);
    }

    .stButton > button {
        background: linear-gradient(135deg, #f43f8e, #a855f7, #6366f1);
        color: white; border: none; padding: 14px 40px;
        border-radius: 999px; font-size: 15px; font-weight: 700;
        width: 100%; box-shadow: 0 4px 20px rgba(168,85,247,0.3);
    }

    .tag {
        display: inline-block; padding: 4px 14px; border-radius: 999px;
        font-size: 12px; font-weight: 600; margin: 4px;
    }
    .tag-purple { background: #f3e8ff; color: #7c3aed; }
    .tag-pink   { background: #fce7f3; color: #db2777; }
    </style>
""", unsafe_allow_html=True)

# ── HEADER ──
st.markdown('<div class="page-title">📈 Trend Analytics</div>', unsafe_allow_html=True)
st.markdown('<div class="page-sub">Compare multiple topics and analyse their trend patterns side by side</div>', unsafe_allow_html=True)

# ── INPUT ──
col1, col2 = st.columns([3, 1])
with col1:
    keywords_input = st.text_input(
        "Keywords",
        placeholder="Enter up to 5 topics separated by commas e.g. BookTok, Aesthetic, Karan Aujla",
        label_visibility="collapsed"
    )
with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    analyse_btn = st.button("📊 Analyse Trends")

NEWS_API_KEY = "3e7a1254c9994cbdb6dc5d4649b7691c"

if analyse_btn and keywords_input:
    keywords = [k.strip() for k in keywords_input.split(',')][:5]

    with st.spinner(f'Analysing {len(keywords)} topics...'):
        trend_data = get_google_trends(keywords, timeframe='now 7-d')

    if trend_data is not None:

        # ── COMPARISON GRAPH ──
        st.markdown("### 📊 Interest Comparison Over Time")
        colors = ['#f43f8e', '#a855f7', '#6366f1', '#06b6d4', '#10b981']
        fig = go.Figure()

        for i, kw in enumerate(keywords):
            if kw in trend_data.columns:
                fig.add_trace(go.Scatter(
                    x=trend_data.index,
                    y=trend_data[kw],
                    mode='lines+markers',
                    name=kw,
                    line=dict(color=colors[i % len(colors)], width=3),
                    marker=dict(size=5)
                ))

        fig.update_layout(
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(family='Poppins'),
            xaxis=dict(showgrid=True, gridcolor='#f3f4f6'),
            yaxis=dict(showgrid=True, gridcolor='#f3f4f6', title='Interest Level'),
            legend=dict(orientation='h', yanchor='bottom', y=1.02),
            margin=dict(l=20, r=20, t=40, b=20),
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)

        # ── METRICS PER KEYWORD ──
        st.markdown("### 🔍 Individual Topic Analysis")

        for i, kw in enumerate(keywords):
            if kw not in trend_data.columns:
                continue

            series      = trend_data[kw]
            avg         = round(float(series.mean()), 1)
            peak        = int(series.max())
            current     = int(series.iloc[-1])
            start       = max(int(series.iloc[0]), 1)
            growth      = round(((current - start) / start) * 100, 1)
            sentiment   = get_sentiment(kw)

            with st.expander(f"📍 {kw}", expanded=True):
                c1, c2, c3, c4 = st.columns(4)

                with c1:
                    st.markdown(f"""<div class="info-card">
                        <div class="info-title">Avg Interest</div>
                        <div class="info-value">{avg}</div>
                    </div>""", unsafe_allow_html=True)
                with c2:
                    st.markdown(f"""<div class="info-card">
                        <div class="info-title">Peak Interest</div>
                        <div class="info-value">{peak}</div>
                    </div>""", unsafe_allow_html=True)
                with c3:
                    st.markdown(f"""<div class="info-card">
                        <div class="info-title">Growth Rate</div>
                        <div class="info-value">{growth}%</div>
                    </div>""", unsafe_allow_html=True)
                with c4:
                    st.markdown(f"""<div class="info-card">
                        <div class="info-title">Sentiment</div>
                        <div class="info-value">{sentiment['label'].title()}</div>
                    </div>""", unsafe_allow_html=True)

                # Mini sparkline chart
                fig2 = go.Figure()
                fig2.add_trace(go.Scatter(
                    x=trend_data.index,
                    y=series,
                    mode='lines',
                    line=dict(color=colors[i % len(colors)], width=2),
                    fill='tozeroy',
                    fillcolor=f'rgba(168,85,247,0.05)'
                ))
                fig2.update_layout(
                    plot_bgcolor='white',
                    paper_bgcolor='white',
                    height=150,
                    margin=dict(l=0, r=0, t=0, b=0),
                    xaxis=dict(showgrid=False, showticklabels=False),
                    yaxis=dict(showgrid=False, showticklabels=False),
                    showlegend=False
                )
                st.plotly_chart(fig2, use_container_width=True)

                # News for this keyword
                news = get_news_sentiment(kw, NEWS_API_KEY)
                if news and news['event_headlines']:
                    st.markdown("**📰 Related News:**")
                    for headline in news['event_headlines']:
                        st.markdown(f"""<div class="news-card">
                            <span style="font-size:13px; color:#1e1b4b;">📌 {headline}</span>
                        </div>""", unsafe_allow_html=True)

        # ── BAR CHART COMPARISON ──
        st.markdown("### 🏆 Average Interest Ranking")
        avg_scores = {}
        for kw in keywords:
            if kw in trend_data.columns:
                avg_scores[kw] = round(float(trend_data[kw].mean()), 1)

        avg_df = sorted(avg_scores.items(), key=lambda x: x[1], reverse=True)
        fig3 = go.Figure(go.Bar(
            x=[x[0] for x in avg_df],
            y=[x[1] for x in avg_df],
            marker=dict(
                color=['#f43f8e', '#a855f7', '#6366f1', '#06b6d4', '#10b981'][:len(avg_df)],
                line=dict(width=0)
            )
        ))
        fig3.update_layout(
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(family='Poppins'),
            height=300,
            margin=dict(l=20, r=20, t=20, b=20),
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='#f3f4f6', title='Avg Interest')
        )
        st.plotly_chart(fig3, use_container_width=True)

    else:
        st.error("Could not fetch trend data. Please wait a moment and try again.")

elif analyse_btn and not keywords_input:
    st.warning("Please enter at least one keyword!")