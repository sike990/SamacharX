import trafilatura as tt
import json 

def fetch_data(url:str)->str:
    """Extracts the main body from the provided url"""
    raw_data = tt.fetch_url(url)
    data = tt.extract(raw_data)
    return str(data)

def parse_json(data:str)->dict:
    """Parse the json from the provided string"""
    try:
        #print("Entered parse json")
        #print("Data : ",data)
        first_brace = data.find("{")
        end_brace = data.find("}")
        #print(f"First : {first_brace} , Second : {end_brace}")
        if first_brace != -1 and end_brace != -1:
            pdata = data[first_brace:end_brace+1]
            pdata = pdata.strip()
            json_data = json.loads(data)
            return json_data
        else:
            print(f"returned empty json")
            return {}
    except Exception as e:
        print("Error parsing the llm response: ",e)

def fetch_content(raw_data:str)->tuple:
    """Fetch the llm response to return the title and description"""
    news_json = parse_json(raw_data)
    #print("Flag 6")
    #Do need work here to increase the roboustness in detecting the actual content of the json object
    keys = list(news_json.keys())
    llm_title = news_json.get(keys[0])
    llm_description = news_json.get(keys[1])
    #print("Flag 7")
    return (llm_title,llm_description)
