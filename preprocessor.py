import pandas as pd
import numpy as np
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# Download required NLTK data
nltk.download('stopwords', quiet=True)
nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)

# ── TEXT CLEANING ──
def clean_text(text):
    """
    Cleans raw caption/comment text from Instagram posts
    """
    if not text or pd.isna(text):
        return ""

    # Lowercase
    text = text.lower()

    # Remove URLs
    text = re.sub(r'http\S+|www\S+', '', text)

    # Remove emojis
    text = re.sub(r'[^\w\s#@]', '', text)

    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text).strip()

    return text


# ── REMOVE STOPWORDS ──
def remove_stopwords(text):
    """
    Removes common words like 'the', 'is', 'at' that add no value
    """
    if not text:
        return ""

    stop_words = set(stopwords.words('english'))
    tokens = word_tokenize(text)
    filtered = [w for w in tokens if w not in stop_words and len(w) > 2]
    return ' '.join(filtered)


# ── EXTRACT HASHTAGS ──
def extract_hashtags(text):
    """
    Pulls out all hashtags from a caption
    e.g. 'loving this #booktok #aesthetic' → ['booktok', 'aesthetic']
    """
    if not text:
        return []

    hashtags = re.findall(r'#(\w+)', text.lower())
    return hashtags


# ── SENTIMENT ANALYSIS ──
def get_sentiment(text):
    """
    Analyses the sentiment of a text
    Returns: positive / negative / neutral + a score
    """
    if not text:
        return {'label': 'neutral', 'score': 0.0}

    analyzer = SentimentIntensityAnalyzer()
    scores = analyzer.polarity_scores(text)

    # Classify based on compound score
    if scores['compound'] >= 0.05:
        label = 'positive'
    elif scores['compound'] <= -0.05:
        label = 'negative'
    else:
        label = 'neutral'

    return {
        'label': label,
        'score': round(scores['compound'], 3)
    }


# ── PROCESS TREND DATA ──
def process_trend_data(trend_data):
    """
    Cleans and adds extra features to Google Trends dataframe
    """
    if trend_data is None or trend_data.empty:
        return None

    df = trend_data.copy()

    # Add hour column
    df['hour'] = df.index.hour

    # Add growth rate column for each keyword
    for col in df.columns:
        if col != 'hour':
            df[f'{col}_growth'] = df[col].pct_change() * 100
            df[f'{col}_rolling_avg'] = df[col].rolling(window=3).mean()

    # Fill NaN values
    df = df.fillna(0)

    print("✅ Trend data processed successfully")
    return df


# ── PROCESS INSTAGRAM DATA ──
def process_instagram_data(instagram_df):
    """
    Cleans and enriches Instagram post data
    """
    if instagram_df is None or instagram_df.empty:
        return None

    df = instagram_df.copy()

    # Clean captions
    df['clean_caption'] = df['caption'].apply(clean_text)
    df['clean_caption'] = df['clean_caption'].apply(remove_stopwords)

    # Extract hashtags
    df['hashtags'] = df['caption'].apply(extract_hashtags)

    # Sentiment of caption
    sentiment_results = df['clean_caption'].apply(get_sentiment)
    df['sentiment_label'] = sentiment_results.apply(lambda x: x['label'])
    df['sentiment_score'] = sentiment_results.apply(lambda x: x['score'])

    # Engagement score = likes + (comments * 2)
    df['engagement_score'] = df['likes'] + (df['comments'] * 2)

    print("✅ Instagram data processed successfully")
    return df


# ── MAIN TEST ──
if __name__ == "__main__":
    print("=" * 50)
    print("   TrendSense — Preprocessing Test")
    print("=" * 50)

    # Test 1 — Text Cleaning
    print("\n📌 Testing text cleaning...")
    sample = "OMG loving this #BookTok trend!! Check out https://example.com 😍 #aesthetic"
    cleaned = clean_text(sample)
    no_stops = remove_stopwords(cleaned)
    hashtags = extract_hashtags(sample)
    print(f"Original : {sample}")
    print(f"Cleaned  : {cleaned}")
    print(f"No stops : {no_stops}")
    print(f"Hashtags : {hashtags}")

    # Test 2 — Sentiment Analysis
    print("\n📌 Testing sentiment analysis...")
    test_sentences = [
        "This trend is absolutely amazing and I love it!",
        "This is the worst content I have ever seen",
        "Just another post about reels"
    ]
    for sentence in test_sentences:
        result = get_sentiment(sentence)
        print(f"'{sentence[:40]}...' → {result['label']} ({result['score']})")

    # Test 3 — Trend Data Processing
    print("\n📌 Testing trend data processing...")
    from data_collector import get_google_trends
    trend_data = get_google_trends(['Karan Aujla', 'Instagram Reels'])
    if trend_data is not None:
        processed = process_trend_data(trend_data)
        print(processed.tail(3))

    print("\n✅ Preprocessing Test Complete!")