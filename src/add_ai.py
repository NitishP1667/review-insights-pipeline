import logging
import sqlite3

import pandas as pd
from transformers import pipeline

DB_PATH = "data/reviews.db"
BATCH_LIMIT = 200  # reviews scored per run

TOPICS = [
    "coffee and tea",
    "snacks and candy",
    "pet food",
    "baking and cooking ingredients",
    "drinks and beverages",
    "healthy and organic food",
]

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def create_table(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS review_insights (
            review_id INTEGER PRIMARY KEY,
            sentiment TEXT,
            sentiment_score REAL,
            topic TEXT,
            topic_score REAL,
            scored_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)


def get_unscored(con, limit):
    """Reviews that have no row in review_insights yet (an anti-join)."""
    query = """
        SELECT r.review_id, r.summary, r.review_text
        FROM reviews r
        LEFT JOIN review_insights i ON r.review_id = i.review_id
        WHERE i.review_id IS NULL
        LIMIT ?
    """
    return pd.read_sql(query, con, params=(limit,))


def score(df):
    logging.info("Loading AI models (first run downloads them)...")
    sentiment_model = pipeline(
        "sentiment-analysis",
        model="distilbert-base-uncased-finetuned-sst-2-english",
    )
    topic_model = pipeline(
        "zero-shot-classification",
        model="valhalla/distilbart-mnli-12-1",
    )

    # Short text is faster and enough for both models
    texts = (df["summary"] + ". " + df["review_text"].str[:600]).tolist()

    logging.info("Scoring sentiment for %d reviews...", len(texts))
    sentiments = sentiment_model(texts, batch_size=16, truncation=True, max_length=256)

    logging.info("Scoring topics for %d reviews...", len(texts))
    topics = topic_model(texts, TOPICS, batch_size=8)

    rows = []
    for review_id, s, t in zip(df["review_id"], sentiments, topics):
        rows.append((
            int(review_id),
            s["label"],
            float(s["score"]),
            t["labels"][0],   # best topic
            float(t["scores"][0]),
        ))
    return rows


def save(con, rows):
    con.executemany(
        """INSERT OR IGNORE INTO review_insights
           (review_id, sentiment, sentiment_score, topic, topic_score)
           VALUES (?, ?, ?, ?, ?)""",
        rows,
    )
    con.commit()


if __name__ == "__main__":
    con = sqlite3.connect(DB_PATH)
    create_table(con)
    todo = get_unscored(con, BATCH_LIMIT)
    if todo.empty:
        logging.info("Nothing to score. All reviews already have insights.")
    else:
        save(con, score(todo))
        total = con.execute("SELECT COUNT(*) FROM review_insights").fetchone()[0]
        logging.info("review_insights now has %d rows", total)
    con.close()