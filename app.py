from flask import Flask, request

import requests

import os

from dotenv import load_dotenv

import anthropic

# Load secret keys from .env file

load_dotenv()

app = Flask(__name__)

# Get values from environment variables

VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN")

ACCESS_TOKEN = os.environ.get("ACCESS_TOKEN")

PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID")

CLAUDE_API_KEY = os.environ.get("CLAUDE_API_KEY")

# Configure Claude AI

client = anthropic.Anthropic(api_key=CLAUDE_API_KEY)

# --------------------------

# ZOAL AI RESPONSE FUNCTION

# --------------------------

def get_ai_response(user_message):

    print(f"💬 Asking Claude: {user_message}")

    try:

        system_prompt = "You are Zoal AI, my personal helpful assistant. Be friendly, clear, and concise."

        message = client.messages.create(

            model="claude-3-haiku-20240307",

            max_tokens=512,

            system=system_prompt,

            messages=[

                {"role": "user", "content": user_message}

            ]

        )

        print(f"✅ Claude replied successfully")

        return message.content[0].text

    except Exception as e:

        print(f"❌ Claude Error: {str(e)}")

        return "Thanks for your message! 🥤 We've received it and will get back to you shortly!"

# --------------------------

# WEBHOOK VERIFICATION (GET)

# --------------------------

@app.route("/webhook", methods=["GET"])

def webhook_verify():

    mode = request.args.get("hub.mode")

    token = request.args.get("hub.verify_token")

    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:

        print("✅ WEBHOOK VERIFIED!")

        return challenge, 200

    else:

        return "Verification failed", 403

# --------------------------

# RECEIVE & SEND MESSAGES (POST)

# --------------------------

@app.route("/webhook", methods=["POST"])

def receive_message():

    data = request.get_json()

    print(f"📩 Full data received: {data}")

    try:

        entry = data["entry"][0]

        changes = entry["changes"][0]

        value = changes["value"]

        if "messages" in value:

            message = value["messages"][0]

            message_text = message["text"]["body"]

            recipient = message["from"]

            print(f"💬 From {recipient}: {message_text}")

            ai_reply = get_ai_response(message_text)

            print(f"🤖 Zoal replies: {ai_reply}")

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

            response = requests.post(url, headers=headers, json=payload)

            print(f"📤 Sent to WhatsApp: {response.status_code}")

        else:

            print("ℹ️ Not a message event — skipping")

        return "OK", 200

    except Exception as e:

        print(f"❌ Error: {str(e)}")

        return "Error", 500

if __name__ == "__main__":

    app.run(host="0.0.0.0", port=10000)
 
