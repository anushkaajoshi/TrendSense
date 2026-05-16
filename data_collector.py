import pandas as pd
from pytrends.request import TrendReq
import instaloader
from datetime import datetime
import time
import requests

# ── GOOGLE TRENDS ──
def get_google_trends(keywords, timeframe='now 7-d'):
    """
    Fetch trend data for given keywords from Google Trends
    keywords = list of topics e.g. ['BookTok', 'SkincareTok']
    """
    try:
        time.sleep(2)
        pytrends = TrendReq(hl='en-US', tz=360)
        pytrends.build_payload(keywords, timeframe=timeframe, geo='IN')
        
        # Interest over time
        data = pytrends.interest_over_time()
        
        if data.empty:
            print("No data found for these keywords")
            return None
        
        # Drop isPartial column
        if 'isPartial' in data.columns:
            data = data.drop(columns=['isPartial'])
        
        print(f"✅ Google Trends data fetched for: {keywords}")
        return data

    except Exception as e:
        print(f"❌ Error fetching Google Trends: {e}")
        return None


# ── RELATED TOPICS ──
def get_related_topics(keyword):
    """
    Get topics related to a keyword — helps find rising trends
    """
    try:
        pytrends = TrendReq(hl='en-US', tz=360)
        pytrends.build_payload([keyword], timeframe='now 7-d', geo='IN')
        related = pytrends.related_topics()
        
        rising = related[keyword]['rising']
        print(f"✅ Related rising topics fetched for: {keyword}")
        return rising

    except Exception as e:
        print(f"❌ Error fetching related topics: {e}")
        return None


# ── INSTAGRAM HASHTAG DATA ──
def get_instagram_hashtag(hashtag):
    """
    Fetch recent posts for a hashtag from Instagram
    hashtag = string without # e.g. 'booktok'
    """
    try:
        loader = instaloader.Instaloader()
        posts_data = []
        count = 0

        # Fetch top 15 posts for the hashtag
        for post in instaloader.Hashtag.from_name(
                loader.context, hashtag).get_posts():
            posts_data.append({
                'hashtag'   : hashtag,
                'date'      : post.date,
                'likes'     : post.likes,
                'comments'  : post.comments,
                'is_video'  : post.is_video,
                'caption'   : post.caption[:100] if post.caption else '',
            })
            count += 1
            if count >= 15:
                break
            time.sleep(2)  # polite delay to avoid Instagram blocking

        df = pd.DataFrame(posts_data)
        print(f"✅ Instagram data fetched for #{hashtag} — {len(df)} posts")
        return df

    except Exception as e:
        print(f"❌ Error fetching Instagram data: {e}")
        return None


# ── TREND SCORE CALCULATOR ──
def calculate_trend_score(trend_data, keyword):
    try:
        series = trend_data[keyword]

        if len(series) < 2:
            return 0

        start_val  = series.iloc[0]
        end_val    = series.iloc[-1]
        max_val    = series.max()
        avg_val    = series.mean()

        # Growth rate
        if start_val == 0:
            growth_rate = end_val * 2
        else:
            growth_rate = ((end_val - start_val) / start_val) * 100

        # NEW — also consider average activity level
        activity_score = (avg_val / 100) * 50
        growth_score   = min(50, max(0, growth_rate / 2))
        score          = round(activity_score + growth_score, 1)

        print(f"📊 Trend Score for '{keyword}': {score}/100")
        return score

    except Exception as e:
        print(f"❌ Error calculating trend score: {e}")
        return 0
    # ── NEWS API ──
def get_news_sentiment(keyword, api_key):
    """
    Fetches latest news articles for a keyword
    and checks if there are upcoming events
    """
    try:
        url = f"https://newsapi.org/v2/everything?q={keyword}&sortBy=publishedAt&pageSize=10&apiKey={api_key}"
        response = requests.get(url)
        data = response.json()

        if data['status'] != 'ok':
            print(f"❌ News API error: {data.get('message')}")
            return None

        articles = data['articles']
        if not articles:
            print(f"No news found for {keyword}")
            return None

        # Extract headlines
        headlines = [a['title'] for a in articles if a['title']]

        # Check for event keywords in headlines
        event_keywords = ['concert', 'tour', 'release', 'launch', 'drop',
                         'album', 'song', 'show', 'live', 'event', 'perform']

        event_count = 0
        event_headlines = []
        for headline in headlines:
            if any(ek in headline.lower() for ek in event_keywords):
                event_count += 1
                event_headlines.append(headline)

        # Event boost score
        event_boost = min(40, event_count * 10)

        print(f"✅ News fetched for '{keyword}' — {len(articles)} articles found")
        if event_headlines:
            print(f"🎯 Upcoming events detected ({event_count}):")
            for h in event_headlines[:3]:
                print(f"   → {h}")

        return {
            'total_articles' : len(articles),
            'event_count'    : event_count,
            'event_boost'    : event_boost,
            'event_headlines': event_headlines[:3],
            'has_event'      : event_count > 0
        }

    except Exception as e:
        print(f"❌ Error fetching news: {e}")
        return None
# ── RISING TOPICS IN INDIA ──
def get_rising_topics_india():
    """
    Fetches topics that are CURRENTLY rising in India
    right now — proactive suggestions without user searching
    """
    try:
        pytrends = TrendReq(hl='en-US', tz=330)

        # Categories relevant to Instagram creators
        topics_to_check = [
            'Instagram Reels', 'Trending Songs', 'Bollywood',
            'Cricket', 'Fashion', 'Skincare', 'Food Vlog',
            'Travel India', 'Startup India', 'Tech News'
        ]

        # Fetch in batches of 5 (Google limit)
        batch1 = topics_to_check[:5]
        batch2 = topics_to_check[5:]

        results = {}

        for batch in [batch1, batch2]:
            try:
                pytrends.build_payload(batch, timeframe='now 1-d', geo='IN')
                data = pytrends.interest_over_time()

                if data is not None and not data.empty:
                    if 'isPartial' in data.columns:
                        data = data.drop(columns=['isPartial'])
                    for topic in batch:
                        if topic in data.columns:
                            series = data[topic]
                            avg    = float(series.mean())
                            latest = float(series.iloc[-1])
                            start  = max(float(series.iloc[0]), 1)
                            growth = ((latest - start) / max(start, 1)) * 100
                            growth = max(-100, min(500, growth))
                            results[topic] = {
                                'avg'    : round(avg, 1),
                                'latest' : round(latest, 1),
                                'growth' : round(growth, 1),
                                'score'  : round(max(0, min(100, (avg/100)*50 + min(50, growth/2))), 1)
                            }
                import time
                time.sleep(5)
            except Exception as e:
                print(f"Batch error: {e}")
                continue

        # Sort by score
        sorted_results = dict(
            sorted(results.items(),
            key=lambda x: x[1]['score'],
            reverse=True)
        )

        print(f"✅ Rising topics fetched — {len(sorted_results)} topics found")
        return sorted_results

    except Exception as e:
        print(f"❌ Error fetching rising topics: {e}")
        return {}
    
# ── MAIN TEST ──
if __name__ == "__main__":
    print("=" * 50)
    print("   TrendSense — Data Collection Test")
    print("=" * 50)


    # Test 1 — Google Trends for a keyword
    print("\n📌 Fetching Google Trends data...")
    keywords = ['Karan Aujla', 'Instagram Reels']
    trend_data = get_google_trends(keywords)
    if trend_data is not None:
        print(trend_data.tail())

    # Test 2 — Trend Score
    if trend_data is not None:
        print("\n📌 Calculating Trend Scores...")
        for kw in keywords:
            calculate_trend_score(trend_data, kw)
    # Rising Topics
    print("\n📌 Fetching rising topics in India...")
    rising = get_rising_topics_india()
    for topic, data in list(rising.items())[:5]:
        print(f"📈 {topic}: Score {data['score']}/100 | Growth: {data['growth']}%")

    # Test News API
    print("\n📌 Testing News API...")
    NEWS_API_KEY = "3e7a1254c9994cbdb6dc5d4649b7691c" 
    news = get_news_sentiment("Karan Aujla", NEWS_API_KEY)
    print("\n✅ Data Collection Test Complete!")