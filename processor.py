from database import ArticleDB
from processor import fetch_data

def call_llm(data:dict)->tuple:
    """Process the llm calls and gives the response as tuple"""
    
def process_data():
    """To process the unprocessed rows from the database and store the llm response"""
    db = ArticleDB()
    tabledata = db.get_unprocessed_data()#returns list of tuples

    for article in tabledata:
        id = article[0]
        url = article[1]
        title = article[2]
        description = article[3]
        elaboration = fetch_data(url)      
        news = {
            "title":title,
            "description":description,
            "elaboration":elaboration
        }
        llm_title,llm_description = call_llm(news)

