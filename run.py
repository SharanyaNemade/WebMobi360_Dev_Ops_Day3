from flask import Flask, request, jsonify
import requests
import os
import re

# ==== MISTRAL CONFIG ====
MISTRAL_API_KEY = 'EBuU5QKgoHdEyQTKojowAGbURyc7QE9D'  # Store securely in env in production
API_URL = "https://api.mistral.ai/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {MISTRAL_API_KEY}",
    "Content-Type": "application/json"
}

# ==== FLASK APP ====
app = Flask(__name__)

# ---- Mistral MCQ Generator ----
def generate_mcqs_from_text(text, mcq_count):
    prompt = f"""
    Generate {mcq_count} multiple-choice questions based on the following text.

    Formatting Instructions:
    - Start each question with "Q:"
    - Provide 4 options labeled A., B., C., and D.
    - Mark the correct answer clearly using "✅ Correct Answer: <option label>. <option text>"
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

    response = requests.post(API_URL, headers=headers, json=payload)
    if response.status_code != 200:
        return None, f"API Error: {response.text}"

    result = response.json()
    if 'choices' not in result or not result['choices']:
        return None, "No choices returned from Mistral."

    mcq_text = result['choices'][0]['message']['content']
    return mcq_text, None

# ---- MCQ Text Parser ----
def parse_mcqs(mcq_text):
    questions = []
    blocks = re.split(r'\n(?=Q:)', mcq_text.strip())

    for block in blocks:
        q_match = re.search(r'Q:\s*(.*)', block)
        if not q_match:
            continue
        question = q_match.group(1).strip()

        options = []
        for opt_label in ["A", "B", "C", "D"]:
            opt_match = re.search(rf"{opt_label}\.\s*(.*)", block)
            if opt_match:
                options.append({"text": opt_match.group(1).strip(), "label": opt_label, "is_correct": False})

        correct_match = re.search(r"✅ Correct Answer:\s*([A-D])\.\s*(.*)", block)
        if correct_match:
            correct_label = correct_match.group(1)
            for opt in options:
                if opt["label"] == correct_label:
                    opt["is_correct"] = True

        explanation_match = re.search(r"Explanation:\s*(.*)", block)
        explanation = explanation_match.group(1).strip() if explanation_match else ""

        difficulty_match = re.search(r"Difficulty:\s*(.*)", block)
        difficulty = difficulty_match.group(1).strip() if difficulty_match else ""

        questions.append({
            "question": question,
            "options": options,
            "explanation": explanation,
            "difficulty": difficulty
        })

    return questions

# ---- API Routes ----
@app.route("/generate_mcqs", methods=["POST"])
def generate_mcqs():
    data = request.json
    content = data.get("content", "")
    count = data.get("count", 3)

    mcq_text, error = generate_mcqs_from_text(content, count)
    if error:
        return jsonify({"error": error}), 500

    parsed_mcqs = parse_mcqs(mcq_text)
    return jsonify({"mcqs": parsed_mcqs})

@app.route("/evaluate", methods=["POST"])
def evaluate():
    data = request.json
    mcqs = data.get("mcqs", [])
    answers = data.get("answers", {})

    correct_count = 0
    results = []

    for idx, q in enumerate(mcqs):
        correct_option = next(opt for opt in q["options"] if opt["is_correct"])
        is_correct = answers.get(str(idx)) == correct_option["label"]
        if is_correct:
            correct_count += 1
        results.append({
            "question": q["question"],
            "your_answer": answers.get(str(idx)),
            "correct_answer": correct_option["label"],
            "is_correct": is_correct,
            "explanation": q.get("explanation", ""),
            "difficulty": q.get("difficulty", "")
        })

    score = (correct_count / len(mcqs)) * 100 if mcqs else 0
    report = {
        "score": score,
        "total_questions": len(mcqs),
        "correct_answers": correct_count,
        "details": results
    }
    return jsonify(report)

if __name__ == "__main__":
    app.run(debug=True)
