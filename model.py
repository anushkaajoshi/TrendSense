import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import accuracy_score, classification_report
import pickle
import os

# ── GENERATE TRAINING DATA ──
def generate_training_data(n_samples=500):
    """
    Generates synthetic training data to train our model
    since we don't have enough real historical data yet
    """
    np.random.seed(42)

    data = {
        'avg_interest'      : np.random.randint(0, 100, n_samples),
        'growth_rate'       : np.random.uniform(-50, 200, n_samples),
        'rolling_avg'       : np.random.randint(0, 100, n_samples),
        'hour'              : np.random.randint(0, 24, n_samples),
        'sentiment_score'   : np.random.uniform(-1, 1, n_samples),
        'engagement_score'  : np.random.randint(0, 10000, n_samples),
        'is_video'          : np.random.randint(0, 2, n_samples),
    }

    df = pd.DataFrame(data)

    # Label — will this trend? (1 = yes, 0 = no)
    # Based on realistic rules
    df['will_trend'] = (
        (df['growth_rate'] > 30) &
        (df['avg_interest'] > 20) &
        (df['sentiment_score'] > 0.1)
    ).astype(int)

    # Add some noise to make it realistic
    noise_idx = np.random.choice(df.index, size=50, replace=False)
    df.loc[noise_idx, 'will_trend'] = 1 - df.loc[noise_idx, 'will_trend']

    print(f"✅ Training data generated — {n_samples} samples")
    print(f"   Trending: {df['will_trend'].sum()} | Not trending: {(df['will_trend']==0).sum()}")
    return df


# ── TRAIN MODEL ──
def train_model(df):
    """
    Trains a Random Forest + Gradient Boosting model
    on the training data
    """
    features = [
        'avg_interest', 'growth_rate', 'rolling_avg',
        'hour', 'sentiment_score', 'engagement_score', 'is_video'
    ]

    X = df[features]
    y = df['will_trend']

    # Scale features
    scaler = MinMaxScaler()
    X_scaled = scaler.fit_transform(X)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.2, random_state=42
    )

    # Train Random Forest
    rf_model = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        max_depth=10
    )
    rf_model.fit(X_train, y_train)

    # Train Gradient Boosting
    gb_model = GradientBoostingClassifier(
        n_estimators=100,
        random_state=42,
        learning_rate=0.1
    )
    gb_model.fit(X_train, y_train)

    # Evaluate both models
    rf_pred = rf_model.predict(X_test)
    gb_pred = gb_model.predict(X_test)

    rf_acc = accuracy_score(y_test, rf_pred)
    gb_acc = accuracy_score(y_test, gb_pred)

    print(f"\n📊 Model Accuracy Results:")
    print(f"   Random Forest      : {rf_acc*100:.1f}%")
    print(f"   Gradient Boosting  : {gb_acc*100:.1f}%")

    # Pick best model
    best_model = rf_model if rf_acc >= gb_acc else gb_model
    best_name  = "Random Forest" if rf_acc >= gb_acc else "Gradient Boosting"
    print(f"\n🏆 Best Model: {best_name} ({max(rf_acc, gb_acc)*100:.1f}% accuracy)")

    return best_model, scaler


# ── SAVE MODEL ──
def save_model(model, scaler):
    """
    Saves the trained model and scaler to disk
    """
    os.makedirs('models', exist_ok=True)

    with open('models/trend_model.pkl', 'wb') as f:
        pickle.dump(model, f)

    with open('models/scaler.pkl', 'wb') as f:
        pickle.dump(scaler, f)

    print("✅ Model saved to models/trend_model.pkl")
    print("✅ Scaler saved to models/scaler.pkl")


# ── LOAD MODEL ──
def load_model():
    """
    Loads the saved model and scaler from disk
    """
    try:
        with open('models/trend_model.pkl', 'rb') as f:
            model = pickle.load(f)

        with open('models/scaler.pkl', 'rb') as f:
            scaler = pickle.load(f)

        print("✅ Model loaded successfully")
        return model, scaler

    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return None, None


# ── PREDICT TREND ──
def predict_trend(keyword, avg_interest, growth_rate, rolling_avg,
                  hour, sentiment_score, engagement_score=100, is_video=1):
    """
    Predicts if a topic will trend and returns probability score
    Now with better scoring logic combining multiple signals
    """
    model, scaler = load_model()

    if model is None:
        return None

    # Prepare input
    feature_names = ['avg_interest', 'growth_rate', 'rolling_avg',
                     'hour', 'sentiment_score', 'engagement_score', 'is_video']
    features      = pd.DataFrame([[
        avg_interest, growth_rate, rolling_avg,
        hour, sentiment_score, engagement_score, is_video
    ]], columns=feature_names)

    features_scaled = scaler.transform(features)

    # ML model base prediction
    probability  = model.predict_proba(features_scaled)[0][1]
    base_score   = round(probability * 100, 1)

    # ── SIGNAL BREAKDOWN ──

    # Signal 1 — Google Trends interest level (0-30 points)
    interest_signal = min(30, (avg_interest / 100) * 30)

    # Signal 2 — Growth rate (0-30 points)
    if growth_rate > 100:
        growth_signal = 30
    elif growth_rate > 50:
        growth_signal = 20
    elif growth_rate > 20:
        growth_signal = 12
    elif growth_rate > 0:
        growth_signal = 6
    else:
        growth_signal = 0

    # Signal 3 — Sentiment (0-20 points)
    if sentiment_score >= 0.5:
        sentiment_signal = 20
    elif sentiment_score >= 0.2:
        sentiment_signal = 12
    elif sentiment_score >= 0:
        sentiment_signal = 6
    elif sentiment_score < -0.2:
        sentiment_signal = 0
    else:
        sentiment_signal = 3

    # Signal 4 — Time of day boost (0-10 points)
    # Peak Instagram hours 7-9am, 12-2pm, 7-10pm IST
    if hour in [7, 8, 9, 12, 13, 19, 20, 21]:
        time_signal = 10
    elif hour in [10, 11, 14, 15, 18, 22]:
        time_signal = 5
    else:
        time_signal = 2

    # Signal 5 — Rolling average stability (0-10 points)
    if rolling_avg > 50:
        rolling_signal = 10
    elif rolling_avg > 25:
        rolling_signal = 6
    elif rolling_avg > 10:
        rolling_signal = 3
    else:
        rolling_signal = 0

    # ── FINAL SCORE ──
    # Combine ML base score + all signals
    final_score = round(
        (base_score * 0.4) +
        (interest_signal) +
        (growth_signal) +
        (sentiment_signal) +
        (time_signal) +
        (rolling_signal)
    , 1)

    final_score = min(100, max(0, final_score))

    # ── TIME TO PEAK ──
    if final_score >= 75:
        time_to_peak = "Within 24 hours 🔥"
    elif final_score >= 55:
        time_to_peak = "Within 48 hours"
    elif final_score >= 35:
        time_to_peak = "Within 72 hours"
    else:
        time_to_peak = "Not likely to trend soon"

    # ── VERDICT ──
    if final_score >= 75:
        verdict = "🔥 High Viral Potential!"
    elif final_score >= 55:
        verdict = "📈 Likely to Trend!"
    elif final_score >= 35:
        verdict = "👀 Worth Watching"
    else:
        verdict = "😴 Low Trend Potential"

    # ── SIGNAL BREAKDOWN FOR UI ──
    signals = {
        'Interest Level' : round(interest_signal, 1),
        'Growth Rate'    : round(growth_signal, 1),
        'Sentiment'      : round(sentiment_signal, 1),
        'Peak Hours'     : round(time_signal, 1),
        'Stability'      : round(rolling_signal, 1),
    }

    result = {
        'keyword'     : keyword,
        'will_trend'  : final_score >= 50,
        'trend_score' : final_score,
        'base_score'  : base_score,
        'time_to_peak': time_to_peak,
        'verdict'     : verdict,
        'signals'     : signals
    }

    return result


# ── MAIN TEST ──
if __name__ == "__main__":
    print("=" * 50)
    print("   TrendSense — ML Model Test")
    print("=" * 50)

    # Step 1 — Generate training data
    print("\n📌 Generating training data...")
    df = generate_training_data(500)

    # Step 2 — Train model
    print("\n📌 Training ML model...")
    model, scaler = train_model(df)

    # Step 3 — Save model
    print("\n📌 Saving model...")
    save_model(model, scaler)

    # Step 4 — Test predictions
    print("\n📌 Testing predictions...")

    test_topics = [
        # keyword, avg_interest, growth_rate, rolling_avg, hour, sentiment
        ("BookTok",         45, 80,  40, 14,  0.8),
        ("Karan Aujla",     5,   0,   4, 11,  0.3),
        ("SabrinaCarpenter",70, 120,  65, 20,  0.9),
        ("Monday Mood",     10,  -5,   8,  9, -0.1),
    ]

    print("\n🔮 Trend Predictions:")
    print("-" * 55)
    for topic in test_topics:
        result = predict_trend(*topic)
        if result:
            print(f"📍 {result['keyword']:<20} | Score: {result['trend_score']:>5}/100 | {result['verdict']}")
            print(f"   ⏱  {result['time_to_peak']}")
            print()

    print("✅ ML Model Test Complete!")