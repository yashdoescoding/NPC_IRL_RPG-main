import base64
import os
from dotenv import load_dotenv
from openai import OpenAI
import time



load_dotenv()

openAI_api_key = os.getenv("OPENAI_API_KEY")
openAI_client = OpenAI(api_key=openAI_api_key)

def open_ai_generation(prompt, model="gpt-4.1-mini", max_retries=3):
    for attempt in range(max_retries):
        try:
            response = openAI_client.responses.create(
                model=model,
                input=prompt
            )

            return response.output_text.strip()

        except Exception as e:
            print(f"⚠️ Error: {e}")

            if attempt < max_retries - 1:
                time.sleep(2)

    print("❌ Request failed after retries")
    return None