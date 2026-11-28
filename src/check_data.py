import sqlite3
import pandas as pd

con = sqlite3.connect("data/reviews.db")
query = """
    SELECT review_id, rating, reviewed_at, summary
    FROM reviews
    ORDER BY reviewed_at DESC
    LIMIT 5
"""
print(pd.read_sql(query, con))