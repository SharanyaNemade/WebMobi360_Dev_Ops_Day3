from .text_utils import split_text_into_chunks, summarize_chunk
from .progress_tracker import set_progress  # 👈 import progress tracker

import requests
import os
from dotenv import load_dotenv

load_dotenv()

#MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
MISTRAL_API_KEY= 'EBuU5QKgoHdEyQTKojowAGbURyc7QE9D'
API_URL = "https://api.mistral.ai/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {MISTRAL_API_KEY}",
    "Content-Type": "application/json"
}

def generate_mcqs_from_text(text, mcq_count):
    # prompt = f"""
    # Generate {mcq_count} multiple-choice questions based on the following text.
    # Each question should have 4 options and indicate the correct answer.

    # Text:
    # {text}
    # """

    prompt = f"""
    Generate {mcq_count} multiple-choice questions based on the following text.

    Formatting Instructions:
    - Start each question with "Q:"
    - Provide 4 options labeled A., B., C., and D.
    - Mark the correct answer clearly using "✅ Correct Answer: <option label>. <option text>"
    - Do NOT write just "✅ Correct:" — always include both letter and text in the correct answer line.
    - After each question, provide a short explanation prefixed with "Explanation:" on a new line
    - Add a difficulty level (Easy, Medium, or Hard) on a new line starting with "Difficulty:"
    - Do NOT include any introduction or extra explanation.

    Example Format:
    Q: What is the capital of France?
    A. Berlin
    B. Madrid
    C. Paris
    D. Rome
    ✅ Correct Answer: C. Paris
    Explanation: Paris is the capital city of France.
    Difficulty: Easy

    Now use the following text to generate the MCQs:

    Text:
    {text}
    """

    payload = {
        "model": "mistral-medium",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.5,
        "max_tokens": 2048
    }

    try:
        response = requests.post(API_URL, headers=headers, json=payload)
        print("API RAW RESPONSE TEXT:\n", response.text)

        if response.status_code != 200:
            print(f"API ERROR: {response.status_code} - {response.text}")
            return "Failed to generate MCQs due to API error."

        result = response.json()
        if 'choices' in result and result['choices']:
            return result['choices'][0]['message']['content']
        else:
            print("ERROR: 'choices' missing in response.")
            return "Failed to generate MCQs — no choices in response."

    except Exception as e:
        print("ERROR WHILE PARSING API RESPONSE:", e)
        return "Failed to generate MCQs due to an unexpected error."


def generate_mcqs_from_large_text(full_text, job_id="default", mcq_count=10):
    chunks = split_text_into_chunks(full_text)
    all_mcqs = ""

    for idx, chunk in enumerate(chunks):
        status_msg = f"Processing chunk {idx+1}/{len(chunks)}..."
        print(f"\n--- {status_msg} ---")
        set_progress(job_id, status_msg)  # 👈 update progress status

        mcqs = generate_mcqs_from_text(chunk, mcq_count)
        all_mcqs += f"\n\n[Chunk {idx+1} MCQs]\n{mcqs}"

    set_progress(job_id, "MCQ generation complete ✅")  # 👈 final update
    return all_mcqs
