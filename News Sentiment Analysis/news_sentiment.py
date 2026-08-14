"""
News Sentiment Analysis
========================
Fetches recent news articles for a given ticker/company/topic from NewsAPI,
runs each article through a pretrained BERT model fine-tuned for financial
sentiment (FinBERT), and reports whether the overall news flow is
POSITIVE, NEGATIVE, or NEUTRAL.

Setup
-----
1. pip install -r requirements.txt
2. Get a free API key from https://newsapi.org and either:
      export NEWSAPI_KEY="your_key_here"
   or pass it with --api-key
3. Run:
      python news_sentiment.py --query "Tesla" --days 7 --page-size 30

Notes
-----
- Model: ProsusAI/finbert (BERT trained on financial text, outputs
  positive / negative / neutral with confidence scores). This is used
  instead of a generic BERT model because it is tuned for the register
  of financial/news text, which gives much more reliable labels than
  a plain sentiment BERT (e.g. one trained on product reviews).
- NewsAPI's free tier only returns articles from the last ~30 days and
  is rate limited; adjust --days / --page-size accordingly.
"""

import argparse
import os
import sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Optional

import requests

NEWSAPI_ENDPOINT = "https://newsapi.org/v2/everything"
MODEL_NAME = "ProsusAI/finbert"


# --------------------------------------------------------------------------- #
# Data classes
# --------------------------------------------------------------------------- #

@dataclass
class Article:
    title: str
    description: Optional[str]
    source: str
    url: str
    published_at: str
    text: str = field(init=False)
    label: Optional[str] = None
    score: Optional[float] = None

    def __post_init__(self):
        # Combine title + description as the text fed to the model.
        parts = [self.title or "", self.description or ""]
        self.text = ". ".join(p.strip() for p in parts if p.strip())


# --------------------------------------------------------------------------- #
# NewsAPI fetching
# --------------------------------------------------------------------------- #

def fetch_news(
    query: str,
    api_key: str,
    days: int = 7,
    page_size: int = 30,
    language: str = "en",
) -> List[Article]:
    """Fetch recent news articles for a query (ticker/company/topic)."""

    from_date = (datetime.utcnow() - timedelta(days=days)).strftime("%Y-%m-%d")

    params = {
        "q": query,
        "from": from_date,
        "sortBy": "publishedAt",
        "language": language,
        "pageSize": min(page_size, 100),  # NewsAPI max is 100 per page
        "apiKey": api_key,
    }

    resp = requests.get(NEWSAPI_ENDPOINT, params=params, timeout=15)

    if resp.status_code != 200:
        raise RuntimeError(
            f"NewsAPI request failed [{resp.status_code}]: {resp.text}"
        )

    payload = resp.json()
    if payload.get("status") != "ok":
        raise RuntimeError(f"NewsAPI error: {payload}")

    articles = []
    for item in payload.get("articles", []):
        title = item.get("title") or ""
        description = item.get("description") or ""
        if not title.strip() and not description.strip():
            continue
        articles.append(
            Article(
                title=title,
                description=description,
                source=(item.get("source") or {}).get("name", "unknown"),
                url=item.get("url", ""),
                published_at=item.get("publishedAt", ""),
            )
        )

    return articles


# --------------------------------------------------------------------------- #
# Sentiment model (BERT / FinBERT)
# --------------------------------------------------------------------------- #

class SentimentAnalyzer:
    """Wraps a pretrained BERT-based sentiment classifier (FinBERT)."""

    def __init__(self, model_name: str = MODEL_NAME, device: int = -1):
        # Imported lazily so the script can still show --help / fetch news
        # without requiring torch/transformers to be installed.
        from transformers import (
            AutoModelForSequenceClassification,
            AutoTokenizer,
            pipeline,
        )

        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
        self.pipe = pipeline(
            "text-classification",
            model=self.model,
            tokenizer=self.tokenizer,
            top_k=None,          # return scores for all classes
            truncation=True,
            max_length=512,
            device=device,        # -1 = CPU, 0 = first GPU
        )

    def predict(self, text: str) -> (str, float):
        """Return (label, confidence) for a single piece of text."""
        if not text.strip():
            return "neutral", 0.0

        result = self.pipe(text)[0]           # list of {label, score} dicts
        best = max(result, key=lambda r: r["score"])
        return best["label"].lower(), float(best["score"])

    def analyze_articles(self, articles: List[Article]) -> List[Article]:
        for art in articles:
            label, score = self.predict(art.text)
            art.label, art.score = label, score
        return articles


# --------------------------------------------------------------------------- #
# Aggregation / reporting
# --------------------------------------------------------------------------- #

def aggregate_sentiment(articles: List[Article]) -> dict:
    """Combine per-article labels into one overall verdict."""

    labeled = [a for a in articles if a.label is not None]
    if not labeled:
        return {"overall": "neutral", "counts": {}, "confidence": 0.0, "n": 0}

    counts = Counter(a.label for a in labeled)

    # Confidence-weighted score: positive=+1, negative=-1, neutral=0,
    # each weighted by the model's confidence for that article.
    weighted_sum = 0.0
    for a in labeled:
        sign = {"positive": 1, "negative": -1, "neutral": 0}.get(a.label, 0)
        weighted_sum += sign * a.score

    avg_score = weighted_sum / len(labeled)

    if avg_score > 0.15:
        overall = "positive"
    elif avg_score < -0.15:
        overall = "negative"
    else:
        overall = "neutral"

    return {
        "overall": overall,
        "counts": dict(counts),
        "confidence": round(avg_score, 3),
        "n": len(labeled),
    }


def print_report(query: str, articles: List[Article], summary: dict) -> None:
    print("\n" + "=" * 70)
    print(f" NEWS SENTIMENT REPORT: {query}")
    print("=" * 70)

    for a in articles:
        tag = f"[{a.label.upper():8s} {a.score:.2f}]" if a.label else "[--]"
        print(f"{tag} {a.source:<20.20s} | {a.title[:70]}")

    print("-" * 70)
    print(f"Articles analyzed : {summary['n']}")
    print(f"Label counts      : {summary['counts']}")
    print(f"Weighted score    : {summary['confidence']}  (-1=neg .. +1=pos)")
    print(f"OVERALL SENTIMENT : {summary['overall'].upper()}")
    print("=" * 70 + "\n")


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #

def parse_args():
    p = argparse.ArgumentParser(description="News sentiment analysis with BERT/FinBERT")
    p.add_argument("--query", "-q", required=True, help="Ticker, company name, or topic, e.g. 'Tesla' or 'TSLA'")
    p.add_argument("--api-key", default=os.environ.get("NEWSAPI_KEY"), help="NewsAPI key (or set NEWSAPI_KEY env var)")
    p.add_argument("--days", type=int, default=7, help="How many days back to search (default: 7)")
    p.add_argument("--page-size", type=int, default=30, help="Max number of articles to fetch (default: 30)")
    p.add_argument("--model", default=MODEL_NAME, help="HuggingFace model to use (default: ProsusAI/finbert)")
    p.add_argument("--gpu", action="store_true", help="Run the model on GPU (device 0) if available")
    return p.parse_args()


def main():
    args = parse_args()

    if not args.api_key:
        sys.exit(
            "No NewsAPI key found. Pass --api-key or set the NEWSAPI_KEY "
            "environment variable. Get a free key at https://newsapi.org"
        )

    print(f"Fetching news for '{args.query}' (last {args.days} days)...")
    articles = fetch_news(
        query=args.query,
        api_key=args.api_key,
        days=args.days,
        page_size=args.page_size,
    )

    if not articles:
        print("No articles found for this query/date range.")
        return

    print(f"Fetched {len(articles)} articles. Loading sentiment model ({args.model})...")
    analyzer = SentimentAnalyzer(model_name=args.model, device=0 if args.gpu else -1)

    print("Running sentiment analysis...")
    analyzer.analyze_articles(articles)

    summary = aggregate_sentiment(articles)
    print_report(args.query, articles, summary)


if __name__ == "__main__":
    main()
