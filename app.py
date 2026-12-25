from flask import Flask, request

import requests

import os

from dotenv import load_dotenv

import google.generativeai as genai

load_dotenv()

app = Flask(__name__)

VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN")

ACCESS_TOKEN = os.environ.get("ACCESS_TOKEN")

PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID")

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)

def get_ai_response(user_message):

    print(f"💬 Asking Gemini: {user_message}")

    try:

        system_prompt = "You are Zoal AI, my personal helpful assistant. Be friendly, clear, and concise."

        full_message = f"{system_prompt}\n\nUser: {user_message}"

        model = genai.GenerativeModel("gemini-1.5-flash")

        response = model.generate_content(full_message)

        print(f"✅ Gemini replied successfully")

        return response.text

    except Exception as e:

        print(f"❌ Error: {str(e)}")

        return "Thanks for your message! 🥤 We've received it and will get back to you shortly!"
 
