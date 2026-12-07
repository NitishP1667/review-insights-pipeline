import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

DB_PATH = "data/reviews.db" if Path("data/reviews.db").exists() else "demo_data/reviews.db"

st.set_page_config(page_title="Review Insights", layout="wide")


@st.cache_data
def load_data():
    con = sqlite3.connect(DB_PATH)
    df = pd.read_sql(
        """
        SELECT r.review_id, r.product_id, r.rating, r.reviewed_at,
               r.summary, r.review_text,
               i.sentiment, i.sentiment_score, i.topic
        FROM reviews r
        JOIN review_insights i ON r.review_id = i.review_id
        """,
        con,
        parse_dates=["reviewed_at"],
    )
    con.close()
    return df


df = load_data()

st.title("Review Insights Dashboard")
st.caption("Product reviews cleaned with pandas, stored in SQLite, and labelled by AI.")

# Sidebar filter
topics = sorted(df["topic"].unique())
chosen = st.sidebar.multiselect("Filter by topic", topics, default=topics)
df = df[df["topic"].isin(chosen)]

if df.empty:
    st.warning("No reviews match the filter.")
    st.stop()

# Key numbers
c1, c2, c3 = st.columns(3)
c1.metric("Reviews scored", f"{len(df):,}")
c2.metric("Positive reviews", f"{(df['sentiment'] == 'POSITIVE').mean():.0%}")
c3.metric("Average rating", f"{df['rating'].mean():.2f}")

# Charts
left, right = st.columns(2)

with left:
    st.subheader("Sentiment split")
    st.bar_chart(df["sentiment"].value_counts())

with right:
    st.subheader("Sentiment by topic")
    st.bar_chart(pd.crosstab(df["topic"], df["sentiment"]))

st.subheader("Reviews over time")
df["month"] = df["reviewed_at"].dt.to_period("M").astype(str)
trend = df.groupby(["month", "sentiment"]).size().unstack(fill_value=0)
st.line_chart(trend)

# Top reviews
st.subheader("Most confident AI labels")
a, b = st.columns(2)
cols = ["rating", "topic", "summary", "sentiment_score"]
with a:
    st.markdown("**Top positive**")
    top_pos = df[df["sentiment"] == "POSITIVE"].nlargest(5, "sentiment_score")
    st.dataframe(top_pos[cols], hide_index=True)
with b:
    st.markdown("**Top negative**")
    top_neg = df[df["sentiment"] == "NEGATIVE"].nlargest(5, "sentiment_score")
    st.dataframe(top_neg[cols], hide_index=True)

# Search
st.subheader("Search reviews")
word = st.text_input("Type a word (for example: coffee, dog, stale)")
if word:
    found = df[df["review_text"].str.contains(word, case=False, regex=False)]
    st.write(f"{len(found)} reviews found")
    st.dataframe(found[["rating", "sentiment", "topic", "summary"]].head(50), hide_index=True)