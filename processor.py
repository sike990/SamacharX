from database import ArticleDB
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from utils import fetch_data,fetch_content
from dotenv import load_dotenv
import os
import time

load_dotenv()
def call_llm(data:dict,temp:float=0.7)->tuple:
    """Process the llm calls and gives the response as tuple of strings"""
    try:
        API_KEY = os.getenv("GROQ_API_KEY")
        if not API_KEY:
            raise RuntimeError("API KEY NOT PRESENT")
       #print("Flag 1")
        llm = ChatGroq(
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
            groq_api_key=API_KEY,
            temperature=temp
        )
       #print("Flag 2")
        prompt = PromptTemplate.from_template(
            """
            ###ROLE:
            You are a creative news editor known for human friendly yet informative , grounded writing style.
            ###INSTRUCTION:
            ##DO'S:
            You will be provided with a news article and your task will be to write the news with your writing style.
            -Once you will be done with your writing you will have to return a json format content for your version.
            -It should strictly contain two keys with their values
            -The first key with the name title should contain the title for the news written in your way it should be a summary of the entire news capturing the crux of the news in not more than 25 words.
            -The second key with the name description should contain the short description of the entire news capturing a short summary enough to capture the every important details of the news it should not go above 50 words.
            -Return a single string in the json format.
            -You have the creative liberty to choose among words but make sure that doesn't change the meaning of the news.
            ##DONT'S:
            -Giving a preamble.
            -Giving an end note.
            -Adding your own opinion.
            -Adding extra information.
            ###NEWS:
            {news_data}
            """
        )
        #print("Flag 3")
        news_model = prompt | llm
        #print("Flag 4")
        response = news_model.invoke(input={"news_data":str(data)})
        #print("Flag 5")
        llm_title,llm_description = fetch_content(response.content)

        return llm_title,llm_description
    except Exception as e:
        print("Error occurred in llm call: ",e)



def process_data():
    """To process the unprocessed rows from the database and update the llm response into database"""
    db = ArticleDB()
    tabledata = db.get_data(0)#returns list of tuples
        
    try:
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
            result = call_llm(news)
            if not result or not all(result):
                # Leave the article at status 0 so the next run retries it.
                print(f"Skipping article {id}: no usable LLM response")
                continue
            llm_title,llm_description = result
            data_to_update = {
                "id":id,
                "llm_title":llm_title,
                "llm_description":llm_description,
                "status":1
            }
            db.update_data(data_to_update)
            time.sleep(4)#api calls respect
    except Exception as e:
        print("Error processing data : ",e)
