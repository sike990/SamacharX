import feedparser
from database import ArticleDB
import ssl
import sqlite3
import logging
import traceback

logging.basicConfig(
    filename="ingestion_errors.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s -%(message)s"
)

FEED_URL = "https://techcrunch.com/feed/"
MAX_ARTICLES = 10


def feed_data(feed_url: str = FEED_URL, limit: int = MAX_ARTICLES) -> int:
    """Fetch the RSS feed and store new articles with status 0. Returns how many entries were read."""
    if hasattr(ssl, '_create_unverified_context'):
        ssl._create_default_https_context = ssl._create_unverified_context
    db = ArticleDB()
    feed = feedparser.parse(feed_url)
    entries = feed.entries[:limit]
    for entry in entries:
        db.add_articles({
            "url": entry.link,
            "title": entry.title,
            "description": entry.summary,
            "timestamp": entry.published,
            "status": 0
        })
    return len(entries)


def safe_run():
    """Run ingestion, logging any crash instead of raising it."""
    try:
        count = feed_data()
        print(f"Ingested {count} feed entries.")
    except Exception as e:
        error_msg = f"Crash in ingestion : {str(e)} \n {traceback.format_exc()}"
        print(error_msg)
        logging.error(error_msg)

if __name__ == "__main__":
    safe_run()
# conn = sqlite3.connect("articles.db")
# cursor = conn.cursor()
# cursor.execute("SELECT * FROM articles")
# print(cursor.fetchall())