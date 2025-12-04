from database import ArticleDB
from processor import process_data
from ingestion import feed_data
if __name__=="__main__":
    db = ArticleDB()
    data = db.get_all()
    if not data:
        print("No data present fetching now.")
        feed_data()
        data = db.get_all()
    for i,d in enumerate(data):
        if i >= 5:
            pass
        else:
            pass
            #print(d)
    print("Processing data")
    process_data()
    data = db.get_all()
    if not data:
        print("NO data provided.")
    for i,d in enumerate(data):
        if i >= 5:
            pass
        else:
            print(d)