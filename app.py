from flask import Flask, request
import requests
import os
from dotenv import load_dotenv
import google.generativeai as genai
# Load secret keys from .env file
load_dotenv()
app = Flask(__name__)
# Get values from .env file
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN")
ACCESS_TOKEN = os.environ.get("ACCESS_TOKEN")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
# Configure Gemini AI
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.0-flash")
# --------------------------
# WEBHOOK VERIFICATION
# --------------------------
@app.route("/webhook", methods=["GET"])
def webhook_verify():
   mode = request.args.get("hub.mode")
   token = request.args.get("hub.verify_token")
   challenge = request.args.get("hub.challenge")
   if mode == "subscribe" and token == VERIFY_TOKEN:
       return int(challenge), 200
   else:
       return "Verification failed", 403
# --------------------------
# ZOAL AI — YOUR AI ASSISTANT 🤍
# --------------------------
def get_ai_response(user_message):
   try:
       system_prompt = "You are Zoal AI, my personal helpful assistant. Be friendly, clear, and concise."
       full_message = f"{system_prompt}\n\nUser: {user_message}"
       response = model.generate_content(full_message)
       return response.text
   except Exception as e:
       return f"Sorry, I had a moment — please try again! Error: {str(e)}"
# --------------------------
# RECEIVE & SEND MESSAGES
# --------------------------
@app.route("/webhook", methods=["POST"])
def receive_message():
   data = request.get_json()
   try:
       # Extract the message
       entry = data["entry"][0]
       changes = entry["changes"][0]
       value = changes["value"]
       message = value["messages"][0]
       message_text = message["text"]["body"]
       recipient = message["from"]
       # Get reply from Zoal AI
       ai_reply = get_ai_response(message_text)
       # Send reply back to WhatsApp
       url = f"https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/messages"
       headers = {
           "Authorization": f"Bearer {ACCESS_TOKEN}",
           "Content-Type": "application/json"
       }
       payload = {
           "messaging_product": "whatsapp",
           "to": recipient,
           "text": {"body": ai_reply}
       }
       requests.post(url, headers=headers, json=payload)
       return "OK", 200
   except Exception as e:
       print(f"Error: {e}")
       return "OK", 200
if __name__ == "__main__":
   app.run(debug=True)
