# PDF to MCQ Generator — Flask App

## Description:

A Flask-based web application that allows users to upload PDF files, extracts text from the PDFs, sends the text to the Mistral LLM API to generate multiple-choice questions (MCQs), and displays progress in real-time using Server-Sent Events (SSE).

The system splits large PDF text into chunks, generates MCQs for each chunk, and displays a progress bar with live status updates while processing.

## Directory Structure:

project/
│
├── app/
│ ├── **init**.py
│ ├── routes.py
│ ├── pdf_utils.py
│ ├── mistral_api.py
│ ├── progress_tracker.py
│ ├── templates/
│ │ └── index.html
│ ├── static/
│ │ ├── css/
│ │ │ └── style.css
│ │ └── js/
│ │ └── script.js
│ └── uploads/
│
├── run.py
├── .env
├── requirements.txt
└── README.txt

## Setup Instructions:

1. Install dependencies:

2. Add your Mistral API key to a `.env` file:

3. Run the application:

4. Visit in your browser:

## Features:

- Upload PDF files
- Extract text via pdfplumber
- Split text into manageable chunks
- Send to Mistral LLM API for MCQ generation
- Track processing progress via Server-Sent Events (SSE)
- Display live status and progress bar
- Display final MCQs neatly on the frontend

## Key Files Explained:

- `run.py` — App runner
- `app/__init__.py` — Flask app factory
- `app/routes.py` — All HTTP routes and SSE streaming
- `app/pdf_utils.py` — PDF text extraction logic
- `app/mistral_api.py` — API calls and chunk-wise MCQ generation
- `app/progress_tracker.py` — In-memory progress tracking per job
- `static/css/style.css` — Custom UI styling
- `static/js/script.js` — Handles uploads, progress, SSE and rendering

## Dependencies:

Flask==3.0.3  
pdfplumber==0.10.3  
requests==2.32.3  
python-dotenv==1.0.1

## API Notes:

- Uses Mistral LLM for text-to-MCQ generation
- Streaming real-time progress through SSE

# 📖 Mistral AI API Setup Guide

This document explains how to configure and use the Mistral AI API in your Python/Flask project for generating multiple-choice questions (MCQs) from text or PDF content.

## ✅ Step 1: Create a Mistral AI Account and Get API Key

- Visit: https://mistral.ai/
- Sign up or log in to your account.
- Navigate to the **API Access** section.
- Copy your personal API key — it will look something like this:
  mistral-abc123xyz456...

## ✅ Step 2: Install Required Python Libraries

Use pip to install the necessary packages:

pip install requests python-dotenv

vbnet
Copy
Edit

- `requests` is for making HTTP API calls.
- `python-dotenv` is to securely load your API key from a `.env` file into environment variables.

## ✅ Step 3: Create a .env File in Your Project Directory

At the root of your project folder, create a new text file named `.env` with the following content:

MISTRAL_API_KEY=your_actual_mistral_api_key_here

vbnet
Copy
Edit
⚠️ **Important:** Never share or commit this `.env` file to public repositories like GitHub.

## ✅ Step 4: Load Your API Key in Python Code

In your Python module (e.g., `mistral_api.py`), use the following code to load the `.env` and access your API key:

```python
from dotenv import load_dotenv
import os

load_dotenv()
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")

✅ Step 5: Define Mistral API Endpoint and Headers
Set your API endpoint and authorization headers like this:

python
Copy
Edit
API_URL = "https://api.mistral.ai/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {MISTRAL_API_KEY}",
    "Content-Type": "application/json"
}
✅ Step 6: Make a Test API Call
To test if your setup works, you can run the following Python code:

python
Copy
Edit
import requests
from dotenv import load_dotenv
import os

load_dotenv()
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")

API_URL = "https://api.mistral.ai/v1/chat/completions"
headers = {
    "Authorization": f"Bearer {MISTRAL_API_KEY}",
    "Content-Type": "application/json"
}

payload = {
    "model": "mistral-medium",
    "messages": [{"role": "user", "content": "Generate a short poem about sunrise."}],
    "temperature": 0.5,
    "max_tokens": 300
}

response = requests.post(API_URL, headers=headers, json=payload)
print(response.json())
If everything is correct, this should return a JSON response containing the generated content.

✅ Step 7: Troubleshoot API Key Loading
To verify your API key is being read correctly:

python
Copy
Edit
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('MISTRAL_API_KEY'))"
If it prints your API key, your dotenv setup works.

✅ Step 8: Notes
Always keep your .env file secure and private.

Avoid hardcoding the API key in your Python scripts.

Mistral API has usage limits and billing plans — check your account dashboard for quota.

✅ Done!

## Author:

Kartik Patel
```
