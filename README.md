# Review Insights Pipeline
A data pipeline that cleans product reviews, stores them in a database,
adds AI sentiment labels, and shows results on a dashboard.

## Flow
CSV -> Clean with pandas -> SQLite -> AI sentiment -> Streamlit dashboard

## Data
Amazon Fine Food Reviews (Kaggle). Download `Reviews.csv` into `data/`.

## Status
Work in progress (Day 1 of 5)