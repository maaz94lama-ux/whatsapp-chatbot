from flask import Flask, request

import requests

import os

from dotenv import load_dotenv

import google.generativeai as genai

# Load environment variables

load_dotenv()

app = Flask(__name__)

# --------------------------

# CONFIGURATION

# Get these from your Render Environment Variables

# --------------------------

VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN")

ACCESS_TOKEN = os.environ.get("ACCESS_TOKEN")

PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID")

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

# Configure Gemini AI

genai.configure(api_key=GEMINI_API_KEY)

# --------------------------

# AI RESPONSE FUNCTION

# --------------------------

def get_ai_response(user_message):

    print(f"💬 Message received: {user_message}")

    try:

        system_prompt = "You are Zoal AI, a friendly and helpful assistant. Keep replies short and natural."

        full_prompt = f"{system_prompt}\n\nUser: {user_message}"

        model = genai.GenerativeModel("gemini-1.5-flash")

        response = model.generate_content(full_prompt)

        print(f"✅ AI reply generated")

        return response.text

    except Exception as e:

        print(f"❌ AI Error: {str(e)}")

        return "Thanks for your message! We'll get back to you soon."

# --------------------------

# WEBHOOK VERIFICATION - THIS IS WHAT META CALLS FIRST

# --------------------------

@app.route("/webhook", methods=["GET"])

def webhook_verify():

    print("🔍 Webhook verification requested...")

    mode = request.args.get("hub.mode")

    token = request.args.get("hub.verify_token")

    challenge = request.args.get("hub.challenge")

    print(f"   Mode: {mode}")

    print(f"   Token received: {token}")

    print(f"   Token expected: {VERIFY_TOKEN}")

    if mode == "subscribe" and token == VERIFY_TOKEN:

        print("✅ WEBHOOK VERIFIED SUCCESSFULLY!")

        return challenge, 200

    else:

        print("❌ Verification FAILED — tokens don't match or wrong mode")

        return "Verification failed", 403

# --------------------------

# RECEIVE MESSAGES FROM WHATSAPP

# --------------------------

@app.route("/webhook", methods=["POST"])

def receive_message():

    data = request.get_json()

    print(f"📩 Incoming webhook data received")

    try:

        entry = data["entry"][0]

        changes = entry["changes"][0]

        value = changes["value"]

        if "messages" in value:

            message = value["messages"][0]

            # Skip if it's not a text message

            if message["type"] != "text":

                return "OK", 200

            message_text = message["text"]["body"]

            sender_number = message["from"]

            print(f"💬 From {sender_number}: {message_text}")

            # Get AI reply

            ai_reply = get_ai_response(message_text)

            print(f"🤖 Replying: {ai_reply}")

            # Send reply back to WhatsApp

            url = f"https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/messages"

            headers = {

                "Authorization": f"Bearer {ACCESS_TOKEN}",

                "Content-Type": "application/json"

            }

            payload = {

                "messaging_product": "whatsapp",

                "to": sender_number,

                "text": {"body": ai_reply}

            }

            response = requests.post(url, headers=headers, json=payload)

            print(f"📤 WhatsApp response: Status {response.status_code}")

        return "OK", 200

    except Exception as e:

        print(f"❌ Error processing message: {str(e)}")

        return "Error", 500

# --------------------------

# HEALTH CHECK ROUTE

# --------------------------

@app.route("/", methods=["GET"])

def home():

    return "Zoal AI Chatbot is running! ✅ Go to /webhook for the webhook endpoint.", 200

if __name__ == "__main__":

    app.run(host="0.0.0.0", port=10000)
 
 
