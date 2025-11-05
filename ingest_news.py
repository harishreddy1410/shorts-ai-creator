# ingest_news.py
import feedparser
from datetime import datetime, timezone

RSS_FEEDS = [
  "http://rss.cnn.com/rss/edition.rss",
  "https://feeds.bbci.co.uk/news/rss.xml"
]

def fetch_latest(limit=5):
    items = []
    for feed in RSS_FEEDS:
        d = feedparser.parse(feed)
        for entry in d.entries[:limit]:
            items.append({
                "title": entry.title,
                "summary": getattr(entry, "summary", ""),
                "link": entry.link,
                "published": getattr(entry, "published", "")
            })
    # sort by published if possible
    items.sort(key=lambda x: x.get("published", ""), reverse=True)
    return items

if __name__ == "__main__":
    news = fetch_latest(3)
    for i,n in enumerate(news):
        print(i+1, n["title"], n["published"])
