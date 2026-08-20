import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("Error: GEMINI_API_KEY not found in .env file.")
else:
    client = genai.Client(api_key=api_key)

    print("--- AVAILABLE MODELS FOR YOUR ACCOUNT ---")
    for model in client.models.list():
        # Clean up 'models/' prefix if present
        clean_name = model.name.replace("models/", "")
        print(f"- {clean_name}")