"""Summarize the tagged news dataset the backend serves from.

Reads tagged_all.csv (GDELT headlines with a stance label per row) and writes
results/label_summary.csv plus a few dataset-health numbers to stdout:
label shares over unique articles, majority label per company, duplicate
rows, and how many companies have too few articles for the endpoint's
10-article response.

Usage:
    python scripts/summarize_labels.py --csv data/tagged_all.csv
"""
import argparse
import os

import pandas as pd

ARTICLES_PER_RESPONSE = 10  # backend/app.py returns Title_1..Title_10


def main():
    parser = argparse.ArgumentParser(description="Summarize tagged_all.csv.")
    parser.add_argument("--csv", default="data/tagged_all.csv")
    parser.add_argument("--out", default="results/label_summary.csv")
    args = parser.parse_args()

    df = pd.read_csv(args.csv)
    unique = df.drop_duplicates("url")
    majority = df.groupby("company_name").sentiment.agg(lambda s: s.value_counts().idxmax())
    majority_rows = df.groupby("company_name").sentiment.agg(lambda s: s.value_counts().max())

    summary = pd.DataFrame({
        "unique_articles": unique.sentiment.value_counts(),
        "share_of_unique_articles": unique.sentiment.value_counts(normalize=True).round(3),
        "companies_with_this_majority_label": majority.value_counts(),
    }).fillna(0).astype({"unique_articles": int, "companies_with_this_majority_label": int})
    summary.index.name = "label"

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    summary.to_csv(args.out)

    print(summary.to_string())
    print(f"\nrows: {len(df)}  unique articles (by url): {len(unique)}  companies: {df.company_name.nunique()}")
    print(f"companies with < {ARTICLES_PER_RESPONSE} rows of their majority label: "
          f"{(majority_rows < ARTICLES_PER_RESPONSE).sum()}")


if __name__ == "__main__":
    main()
