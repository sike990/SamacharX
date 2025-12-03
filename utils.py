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
        first_brace = data.find("{")
        end_brace = data.find("}")
        if first_brace and second_brace:
            pdata = data[first_brace:second_brace+1]
            json_data = json.load(pdata.strip())
            return json_data
        else:
            return {}
    except Exception as e:
        print("Error parsing the llm response: ",e)