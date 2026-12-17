import sqlite3
import pandas as pd
import streamlit as st
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from datetime import datetime

# 1. Database Setup (SQLite)
conn = sqlite3.connect("ecommerce_data.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS product_reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_name TEXT,
        price REAL,
        review_text TEXT,
        sentiment TEXT,
        compound_score REAL,
        scraped_date TEXT
    )
""")
conn.commit()

# 2. Sample Scraped Data + Sentiment Analysis
analyzer = SentimentIntensityAnalyzer()

sample_data = [
    ("Wireless Noise Cancelling Headphones", 4999, "Amazing sound quality and battery life lasts 30 hours!"),
    ("Wireless Noise Cancelling Headphones", 4799, "Good headphones, slightly tight on ears after long use."),
    ("Wireless Noise Cancelling Headphones", 4599, "Worst Bluetooth connectivity, keeps disconnecting."),
    ("Smart Fitness Watch Pro", 2499, "Accurate step tracking and bright AMOLED display. Worth the price."),
    ("Smart Fitness Watch Pro", 2299, "Average battery backup, charger stopped working in a week.")
]

cursor.execute("SELECT COUNT(*) FROM product_reviews")
if cursor.fetchone()[0] == 0:
    for prod, price, review in sample_data:
        score = analyzer.polarity_scores(review)["compound"]
        label = "Positive" if score >= 0.05 else ("Negative" if score <= -0.05 else "Neutral")
        cursor.execute(
            "INSERT INTO product_reviews (product_name, price, review_text, sentiment, compound_score, scraped_date) VALUES (?, ?, ?, ?, ?, ?)",
            (prod, price, review, label, score, datetime.now().strftime("%Y-%m-%d"))
        )
    conn.commit()

# 3. Streamlit Dashboard UI
st.title("E-Commerce Price & Sentiment Tracker")
df = pd.read_sql_query("SELECT * FROM product_reviews", conn)

selected_product = st.selectbox("Select Product", df["product_name"].unique())
filtered_df = df[df["product_name"] == selected_product]

col1, col2 = st.columns(2)
col1.metric("Latest Price", f"Rs. {filtered_df['price'].iloc[-1]}")
col2.metric("Total Reviews Analyzed", len(filtered_df))

st.subheader("Sentiment Breakdown")
st.bar_chart(filtered_df["sentiment"].value_counts())

st.subheader("Customer Reviews & Scores")
st.dataframe(filtered_df[["price", "review_text", "sentiment", "compound_score"]])
