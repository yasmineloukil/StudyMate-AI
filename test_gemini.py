
import os
from google import genai

# Read the API key from Codespaces
api_key = os.getenv("YESMIN")

if not api_key:
    raise ValueError("Gemini API key not found!")

# Connect to Gemini
client = genai.Client(api_key=api_key)

# Send a test message
response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents="Hello! Introduce yourself in one sentence."
)

# Display Gemini's response
print(response.text)

client.close()

