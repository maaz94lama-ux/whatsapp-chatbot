from dotenv import load_dotenv
import os
import requests
from flask import Flask, request
load_dotenv()
app = Flask(__name__)
ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")
PHONE_ID = os.getenv("PHONE_NUMBER_ID")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")

def send_whatsapp_message(recipient_number, message_text):
   url = f"https://graph.facebook.com/v24.0/{PHONE_ID}/messages"
   headers = {
       "Authorization": f"Bearer {ACCESS_TOKEN}",
       "Content-Type": "application/json"
   }
   payload = {
       "messaging_product": "whatsapp",
       "to": recipient_number,
       "text": {"body": message_text}
   }
   requests.post(url, headers=headers, json=payload)

@app.route("/webhook", methods=["GET"])
def webhook_verify():
   mode = request.args.get("hub.mode")
   token = request.args.get("hub.verify_token")
   challenge = request.args.get("hub.challenge")
   if mode == "subscribe" and token == VERIFY_TOKEN:
       return challenge, 200
   else:
       return "Verification failed", 403

@app.route("/webhook", methods=["POST"])
def receive_message():
   data = request.get_json()
   try:
       message = data["entry"][0]["changes"][0]["value"]["messages"][0]
       customer_number = message["from"]
       customer_text = message["text"]["body"].lower()
       if "opening" in customer_text or "time" in customer_text:
           bot_reply = "We are open Monday to Saturday, 8am until 6pm!"
       elif "price" in customer_text or "cost" in customer_text:
           bot_reply = "Could you tell me which service you are asking about?"
       elif "book" in customer_text or "appointment" in customer_text:
           bot_reply = "Great! Please call us directly tomorrow morning to book!"
       else:
           bot_reply = "Hello! Thank you for messaging us. How can I help you today?"
       send_whatsapp_message(customer_number, bot_reply)
   except Exception as e:
       print("Error:", e)
   return "OK", 200

if __name__ == "__main__":
   app.run(debug=True)