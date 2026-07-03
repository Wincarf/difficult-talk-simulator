from dotenv import load_dotenv
load_dotenv(override=True)
import os

key = os.getenv("GOOGLE_API_KEY", "")
if key:
    print(f"Key found: {key[:10]}...{key[-5:]}")
    print(f"Key length: {len(key)}")
else:
    print("GOOGLE_API_KEY is NOT set")

# Quick validation: try calling the API
from google import genai
client = genai.Client(api_key=key)
try:
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents="Say hello in one word."
    )
    print(f"SUCCESS: {response.text}")
except Exception as e:
    print(f"ERROR: {e}")
