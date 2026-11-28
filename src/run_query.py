import sqlite3
import sys

import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)
pd.set_option("display.max_colwidth", 60)

con = sqlite3.connect("data/reviews.db")
queries = open("sql/queries.sql", encoding="utf-8").read().split(";")

# Run one query by number (e.g. py src/run_query.py 2), or all if no number is given
wanted = int(sys.argv[1]) if len(sys.argv) > 1 else None

n = 0
for q in queries:
    if not q.strip():
        continue
    n += 1
    if wanted and n != wanted:
        continue
    print(f"\n--- Query {n} ---")
    print(pd.read_sql(q, con))