import requests
import os
from dotenv import load_dotenv

load_dotenv()

#MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
MISTRAL_API_KEY = "EBuU5QKgoHdEyQTKojowAGbURyc7QE9D"
API_URL = "https://api.mistral.ai/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {MISTRAL_API_KEY}",
    "Content-Type": "application/json"
}

def split_text_into_chunks(text, chunk_size=8000):
    """
    Splits a large text into smaller chunks of specified character size.
    """
    return [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]

def summarize_chunk(chunk):
    """
    Summarizes a given chunk of text using the Mistral API.
    Returns the summarized text or an error message.
    """
    prompt = f"""
    Summarize the following text in a concise, clear format, focusing on key points:

    Text:
    {chunk}
    """

    payload = {
        "model": "mistral-medium",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.5,
        "max_tokens": 1024
    }

    try:
        response = requests.post(API_URL, headers=headers, json=payload)

        if response.status_code != 200:
            print(f"API Error {response.status_code}: {response.text}")
            return "Failed to summarize."

        result = response.json()
        if 'choices' in result and result['choices']:
            return result['choices'][0]['message']['content']
        else:
            print("ERROR: 'choices' missing in summary API response.")
            return "Failed to summarize — no choices in response."

    except Exception as e:
        print("Error summarizing chunk:", e)
        return "Failed to summarize due to an unexpected error."
