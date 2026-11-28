import logging
import sqlite3

import pandas as pd

CSV_PATH = "data/Reviews.csv"
DB_PATH = "data/reviews.db"
ROW_LIMIT = 5000

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def extract():
    """Step 1: read the raw CSV."""
    df = pd.read_csv(CSV_PATH, nrows=ROW_LIMIT)
    logging.info("Read %d raw rows", len(df))
    return df


def transform(df):
    """Step 2: clean the data."""
    df = df.rename(columns={
        "Id": "review_id",
        "ProductId": "product_id",
        "UserId": "user_id",
        "ProfileName": "profile_name",
        "HelpfulnessNumerator": "helpful_votes",
        "HelpfulnessDenominator": "total_votes",
        "Score": "rating",
        "Time": "review_time",
        "Summary": "summary",
        "Text": "review_text",
    })

    # Remove rows with the same review ID
    df = df.drop_duplicates(subset=["review_id"])

    # Remove repeated reviews (same user, same product, same text)
    df = df.drop_duplicates(subset=["user_id", "product_id", "review_text"])

    # Remove empty reviews
    df = df.dropna(subset=["review_text"])
    df["review_text"] = df["review_text"].str.strip()
    df = df[df["review_text"] != ""]

    # Convert the Unix timestamp to a real date
    df["reviewed_at"] = pd.to_datetime(df["review_time"], unit="s")
    df = df.drop(columns=["review_time"])

    # Fill missing text values
    df["summary"] = df["summary"].fillna("")
    df["profile_name"] = df["profile_name"].fillna("unknown")

    logging.info("%d rows left after cleaning", len(df))
    return df


def validate(df):
    """Quality checks. The pipeline stops if any check fails."""
    assert df["review_id"].is_unique, "Duplicate review IDs found"
    assert df["rating"].between(1, 5).all(), "Rating outside 1-5 found"
    assert df["review_text"].str.len().min() > 0, "Empty review found"
    logging.info("All data quality checks passed")


def load(df):
    """Step 3: save into SQLite."""
    con = sqlite3.connect(DB_PATH)
    # if_exists="replace" rebuilds the table each run, so reruns never duplicate
    df.to_sql("reviews", con, if_exists="replace", index=False)
    total = con.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
    logging.info("reviews table now has %d rows", total)
    con.close()


if __name__ == "__main__":
    data = extract()
    data = transform(data)
    validate(data)
    load(data)