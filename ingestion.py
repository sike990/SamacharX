import feedparser
from database import ArticleDB
import ssl
import sqlite3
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

# conn = sqlite3.connect("articles.db")
# cursor = conn.cursor()
# cursor.execute("SELECT * FROM articles")
# print(cursor.fetchall())