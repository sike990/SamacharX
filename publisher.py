import requests
import json
import time
import os
from database import ArticleDB
from dotenv import load_dotenv

load_dotenv() # Load your API keys

class WhatsAppPublisher:
    def __init__(self):
        # Load credentials from .env
        self.token = os.getenv("WHATSAPP_TOKEN")
        self.phone_number_id = os.getenv("WHATSAPP_PHONE_ID")
        self.verify_token()
        
    def verify_token(self):
        if not self.token or not self.phone_number_id:
            raise ValueError("❌ Missing WhatsApp Credentials in .env")

    def send_message(self, recipient_phone, message_text):
        """Sends a text message via WhatsApp Cloud API"""
        
        url = f"https://graph.facebook.com/v17.0/{self.phone_number_id}/messages"
        
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        
        # WhatsApp API Payload Structure
        payload = {
            "messaging_product": "whatsapp",
            "to": recipient_phone,
            "type": "text",
            "text": {
                "body": message_text
            }
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status() # Raises error if status != 200
            return True, response.json()
        except Exception as e:
            return False, str(e)

def run_publisher():
    db = ArticleDB()
    # 1. Get APPROVED articles (Status = 2)
    # Note: You need to implement get_data(2) in DB if you haven't yet
    articles = db.get_data(2) 
    
    if not articles:
        print("No approved articles to publish.")
        return

    publisher = WhatsAppPublisher()
    
    # TARGET PHONE NUMBER (For testing, this must be YOUR number verified in Meta Dashboard)
    target_phone = os.getenv("MY_PHONE_NUMBER") 

    for article in articles:
        # Article tuple index: 0=id, 5=llm_title, 6=llm_desc
        article_id = article[0]
        title = article[5]
        summary = article[6]
        
        # 2. Format the Message (Make it pretty!)
        # ??? YOUR CODE HERE: Combine title and summary with emojis and formatting
        final_msg = f"📰*{title}*\n\n{summary}" 
        
        print(f"🚀 Publishing: {title}")
        
        # 3. Send
        success, response = publisher.send_message(target_phone, final_msg)
        
        # 4. Update DB based on result
        if success:
            print("✅ Published successfully!")
            db.update_status(article_id, 3) # 3 = PUBLISHED
        else:
            print(f"❌ Failed: {response}")
            db.update_status(article_id, 4) # 4 = ERROR

if __name__ == "__main__":
    run_publisher()