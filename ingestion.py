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

def safe_run():
    try:
        if hasattr(ssl, '_create_unverified_context'):
            ssl._create_default_https_context = ssl._create_unverified_context
        def feed_data():
            db = ArticleDB()
            feed = feedparser.parse("https://techcrunch.com/feed/")

            for num,entry in enumerate(feed.entries):
                if num >= 10:
                    break
                data = {
                    "url" : entry.link,
                    "title" : entry.title,
                    "description" : entry.summary,
                    "timestamp" : entry.published,
                    "status" : 0
                }
                db.add_articles(data)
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