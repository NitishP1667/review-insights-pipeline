# Review Insights Pipeline
A data pipeline that cleans product reviews, stores them in a database,
adds AI sentiment labels, and shows results on a dashboard.

## Flow
CSV -> Clean with pandas -> SQLite -> AI sentiment -> Streamlit dashboard

## Data
Amazon Fine Food Reviews (Kaggle). Download `Reviews.csv` into `data/`.

## Status
Work in progress (Day 1 of 5)

# Review Insights Pipeline

An end-to-end data pipeline that cleans 5,000 Amazon food reviews, loads them
into SQLite, enriches them with AI sentiment and topic labels, and visualizes
the results in a Streamlit dashboard.

![Pipeline flow](docs/flow.png)
![Dashboard](docs/dashboard.png)

## What it does
1. **Extract:** reads raw reviews from a CSV file.
2. **Transform:** renames columns, removes duplicates and empty reviews, converts timestamps.
3. **Validate:** data quality checks stop the pipeline if rules are broken.
4. **Load:** saves clean data into a SQLite database.
5. **AI enrichment:** a Hugging Face model labels sentiment and a zero-shot model labels topics.
6. **Serve:** a Streamlit dashboard shows trends, topics, and search.

## Tech stack
| Tool | Why I used it |
|---|---|
| Python + pandas | Standard tools for cleaning data |
| SQLite | Simple file-based database, no setup |
| SQL | Analysis queries (see `sql/queries.sql`) |
| Hugging Face Transformers | Free pre-trained AI models |
| Streamlit | Fast dashboards in pure Python |
| pytest | Tests for the cleaning logic |

## Design decisions
- **Idempotent loads:** rebuilding the `reviews` table means reruns never create duplicates.
- **Incremental AI scoring:** an anti-join (`LEFT JOIN ... IS NULL`) finds unscored reviews, so each run only does new work.
- **Separate insights table:** AI results live in `review_insights`, so reloading raw data does not erase them.
- **Data quality checks:** `validate()` fails fast instead of saving bad data.

## How to run
```bash
pip install -r requirements.txt
# download Reviews.csv from Kaggle into data/
python src/load_reviews.py
python src/add_ai.py
python -m streamlit run src/dashboard.py
```

## Results
- Reviews classified by AI sentiment, with POSITIVE reviews averaging a clearly higher star rating than NEGATIVE ones (a sanity check that the model works).

## Limitations and next steps
- Uses a 5,000-review sample. Next: process the full dataset.
- Add a daily schedule (GitHub Actions or Airflow).
- Move SQL transformations to dbt.
- Move storage to a cloud warehouse (BigQuery or Snowflake).

## Data
Amazon Fine Food Reviews from Kaggle.