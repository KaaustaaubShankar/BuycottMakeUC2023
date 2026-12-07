# Buycott

**Scan a product's barcode, find the company behind it, and see how recent news covers that company on the Israel–Palestine conflict.** A 24-hour build from MakeUC 2023: a Flutter app, a Flask backend on Google Cloud Run, and a GDELT news dataset tagged with stance labels.

**MakeUC 2023 — First Place Overall · Best Social Issues Hack · Best Use of Google Cloud · Wolfram Research Wolfram Award**

[![Explainer site](https://img.shields.io/badge/explainer-site-2B4C7E)](https://buycott.netlify.app/) [![License: MIT](https://img.shields.io/badge/license-MIT-1B1B1B)](LICENSE)

![Pipeline: scan, look up the brand, map it to a parent company, fuzzy-match against tagged news headlines, tally the majority label](results/pipeline.svg)
<sub>One scan, five steps. The news tagging happened offline before the demo; the app only reads the results.</sub>

## The problem

People who want to boycott (or support) a company over a political issue face two lookups at the shelf: which conglomerate owns this brand, and what has that company actually said or done. Buycott tries to do both from a barcode. It shows the evidence, a list of news articles, next to a summary label so the user can judge for themselves.

## What it does

1. **Scan.** The Flutter app photographs the barcode and decodes it on-device with Google ML Kit.
2. **Look up.** The Flask backend asks the go-upc.com API which brand the UPC belongs to.
3. **Map.** A hand-written table maps brands to parent companies for Coca-Cola, PepsiCo, P&G and Nestlé (for example, Sprite → Coca-Cola).
4. **Match.** The company name is fuzzy-matched (token-sort ratio ≥ 75) against a CSV of GDELT news headlines that the team tagged offline as *Pro-Israel*, *Pro-Palestine*, *Neutral* or *Complex*.
5. **Tally.** The backend returns the company's most common label and up to 10 headlines with links, which the app shows as a chart and a tappable list.

## How it's built

| Layer | Stack | Code |
|---|---|---|
| Mobile app | Flutter, GetX, `camera`, `google_ml_kit`, `fl_chart` | [`mobile/`](mobile) |
| Backend | Flask, pandas, `fuzzywuzzy`, Google Cloud Storage; deployed on Cloud Run | [`backend/app.py`](backend/app.py) |
| Data collection | GDELT 2.0 DOC API, one query per company for 122 large companies | [`scripts/fetch_gdelt.py`](scripts/fetch_gdelt.py) |
| Stance tagging | A text classifier run over headlines (not included in this repo) | — |

## Who did what

| Person | Role |
|---|---|
| Kaaustaaub Shankar | Backend deployment on Google Cloud, model training, Flutter front end |
| Arya Garg | Backend deployment on Google Cloud, model training, Flutter front end |
| Aniruddh Ramesh | Flutter front end, initial backend setup |
| Ary Sharma | Flutter front end |

## What the data shows

Summary of the tagged dataset the backend served from (`python scripts/summarize_labels.py`, full table in [`results/label_summary.csv`](results/label_summary.csv)):

![Bar charts: 64.4% of unique headlines are Neutral; 92 of 104 companies have Neutral as their majority label](results/label_share.svg)

| | Value |
|---|---|
| Companies queried / with tagged headlines | 122 / 104 |
| Unique headlines (by URL) | 2,460 |
| Unique headlines labelled Neutral · Pro-Israel · Pro-Palestine · Complex | 64.4% · 13.5% · 11.3% · 10.8% |
| Companies whose majority label is Neutral | 92 of 104 |

- **For most companies the honest answer is "no clear stance".** 92 of 104 come out Neutral, so a single headline label is a weak basis for a buying decision. Showing the articles next to the label mattered more than the label itself.
- **When a stance does show up, it's a minority of the coverage.** About a quarter of headlines (24.8%) carry a Pro-Israel or Pro-Palestine label, so the label needs the articles beside it to mean anything.

## Reproduce

**Backend (Python 3.11)**

```bash
pip install -r requirements-dev.txt
pytest -q                                  # offline smoke test: fakes go-upc, synthetic CSV

export GO_UPC_API_KEY=...                  # your own go-upc.com key
export BUYCOTT_CSV=data/tagged_all.csv     # or leave unset to read from GCS (GCS_BUCKET_NAME / GCS_CSV_FILE_PATH)
python backend/app.py                      # serves on :8080
curl "localhost:8080/companyname?barcode=<UPC>"
```

**Data**

The tagged dataset isn't committed. To re-collect headlines from GDELT:

```bash
python scripts/fetch_gdelt.py --companies data/companies.txt --out data/
python scripts/summarize_labels.py --csv data/tagged_all.csv
```

The stance-tagging step that turns the raw GDELT CSVs into `tagged_all.csv` (columns `company_name, title, url, sentiment, positive_confidence_percent, negative_confidence_percent`) isn't in this repo. TODO(kaaustaaub): add the tagging notebook or model link if you still have it.

**Mobile app**

```bash
cd mobile
flutter pub get
flutter run --dart-define=BUYCOTT_API=http://10.0.2.2:8080   # Android emulator → local backend
```

## Repo layout

```
backend/        Flask API (app.py) + pinned requirements
mobile/         Flutter app (lib/, android/, ios/)
scripts/        fetch_gdelt.py (data collection), summarize_labels.py (dataset stats)
data/           companies.txt; downloaded CSVs are gitignored
results/        pipeline diagram, label chart, label_summary.csv
tests/          offline backend smoke test
site/           one-page explainer (static HTML/CSS, deployed on Netlify)
```

## What I'd do next

- Replace the hand-written brand table with an ownership graph (for example, Wikidata's "owned by" property).
- Evaluate the stance labels against a small hand-labelled set before showing any label to users, and report per-label precision.
- Show evidence first and the label second, with the label hidden when agreement is low.
- Extend beyond one conflict to labor, environmental and safety records, each with its own sourced evidence.

## Acknowledgements

Built in 24 hours at MakeUC 2023 (University of Cincinnati) with help from the MakeUC mentors. UI wireframes: [Figma](https://www.figma.com/file/hLltpAIFZgDGJQ2jvNxi9M/app-layout?type=whiteboard&t=rD9BRoZCCu2BGTh9-6).

**Awards at MakeUC 2023:** First Place Overall, Best Social Issues Hack, Best Use of Google Cloud, and the Wolfram Research Wolfram Award.

News data from the [GDELT Project](https://www.gdeltproject.org/); product lookups from [go-upc.com](https://go-upc.com/).

MIT licensed — see [LICENSE](LICENSE).
