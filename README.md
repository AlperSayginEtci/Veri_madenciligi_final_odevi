# 📰 Turkish News Category Classification

An end-to-end text mining project. It **collects Turkish news articles** from three national news outlets, builds its own labelled dataset, and compares three classic machine-learning classifiers that predict an article's category: **Sports**, **Economy** or **Technology**.

Final project for the *Data Mining* course at Balıkesir University (Spring 2026).

## Pipeline

```
TRT Haber (XML) ─┐
Habertürk (RSS) ─┼─► scrape_news.py ─► news_dataset.csv ─► data_mining.py
CNN Türk (RSS) ──┘     (dedupe)          (~460 articles)       │
                                                               ├─ clean text (lowercase, strip punctuation and digits, Turkish stopwords)
                                                               ├─ TF-IDF (5,000 features)
                                                               ├─ 80/20 train/test split
                                                               └─ Naive Bayes · kNN · Decision Tree → metrics + confusion matrices
```

## Results

Test set: 92 articles (20 %).

| Model | Accuracy |
|---|---|
| **k-Nearest Neighbors** (k = 5) | **91.3 %** |
| Multinomial Naive Bayes | 90.2 % |
| Decision Tree | 80.4 % |

<p align="center">
  <img src="knn_cm.png" alt="kNN confusion matrix" width="32%">
  <img src="naive_bayes_cm.png" alt="Naive Bayes confusion matrix" width="32%">
  <img src="karar_agaclari_cm.png" alt="Decision Tree confusion matrix" width="32%">
</p>

**Observations**
- *Sports* is almost perfectly separable, because its vocabulary (team names, match terms) is very distinctive.
- Most errors happen between *Economy* and *Technology*, since tech business news shares vocabulary with both.
- The Decision Tree overfits the sparse, high-dimensional TF-IDF features and performs clearly worse than the other two models.

## Tech Stack
Python · pandas · scikit-learn · NLTK · BeautifulSoup · matplotlib · seaborn

## Getting Started

```bash
git clone https://github.com/AlperSayginEtci/Veri_madenciligi_final_odevi.git
cd Veri_madenciligi_final_odevi
pip install pandas scikit-learn nltk beautifulsoup4 requests matplotlib seaborn

python scrape_news.py    # optional: rebuild news_dataset.csv from live feeds
python data_mining.py    # train, evaluate and save confusion matrices
```

> Because the scraper reads live RSS feeds, re-running it produces a different dataset, so the numbers will vary slightly.

## Files
| File | Purpose |
|---|---|
| `scrape_news.py` | Collects and deduplicates articles from the three sources |
| `news_dataset.csv` | The collected dataset (`text`, `category`) |
| `data_mining.py` | Preprocessing, TF-IDF, model training and evaluation |
| `*_cm.png` | Confusion matrices for each model |
