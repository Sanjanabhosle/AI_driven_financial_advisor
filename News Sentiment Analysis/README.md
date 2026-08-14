# News Sentiment Analysis (NewsAPI + FinBERT)

Fetches recent news for a ticker/company/topic via [NewsAPI](https://newsapi.org),
then classifies each article as **positive / negative / neutral** using a
pretrained BERT model (**FinBERT**, `ProsusAI/finbert`), and prints an overall
verdict for the whole news set.

## 1. Install dependencies

```bash
pip install -r requirements.txt
```

## 2. Get a NewsAPI key

Sign up free at https://newsapi.org, then either:

```bash
export NEWSAPI_KEY="your_key_here"
```

or pass it directly with `--api-key`.

## 3. Run it

```bash
python news_sentiment.py --query "Tesla" --days 7 --page-size 30
```

Example output:

```
======================================================================
 NEWS SENTIMENT REPORT: Tesla
======================================================================
[POSITIVE 0.91] Reuters              | Tesla beats Q2 delivery estimates
[NEGATIVE 0.85] Bloomberg            | Tesla stock plunges on price cuts
[NEUTRAL  0.70] CNBC                 | Tesla announces new factory location
----------------------------------------------------------------------
Articles analyzed : 30
Label counts      : {'positive': 14, 'negative': 9, 'neutral': 7}
Weighted score    : 0.18  (-1=neg .. +1=pos)
OVERALL SENTIMENT : POSITIVE
======================================================================
```

## How it works

1. **`fetch_news()`** — queries NewsAPI's `/v2/everything` endpoint for the
   given ticker/company/topic over the last N days.
2. **`SentimentAnalyzer`** — loads `ProsusAI/finbert`, a BERT model fine-tuned
   on financial text, via HuggingFace `transformers`. It's used instead of a
   generic sentiment BERT because financial/news language ("beats estimates",
   "guidance cut", "downgrade") isn't scored well by models trained on things
   like product reviews.
3. Each article's title + description is run through the model to get a
   label (positive/negative/neutral) and confidence score.
4. **`aggregate_sentiment()`** combines all per-article results into one
   confidence-weighted score and an overall POSITIVE / NEGATIVE / NEUTRAL
   verdict.

## Swapping the model

Pass `--model` to use a different HuggingFace checkpoint, e.g. a general
purpose model:

```bash
python news_sentiment.py --query "AI regulation" --model nlptown/bert-base-multilingual-uncased-sentiment
```

Note: `nlptown`'s model returns 1–5 star labels rather than
positive/negative/neutral, so `aggregate_sentiment()`'s label-to-sign mapping
would need a small tweak if you switch to it.

## Notes / limits

- NewsAPI's free developer tier only covers roughly the last month of
  articles and has a request-rate limit.
- The first run downloads the FinBERT model (~400MB) from HuggingFace; it's
  cached locally afterward.
- `--gpu` runs inference on GPU (device 0) if you have one available;
  otherwise it runs on CPU by default.
