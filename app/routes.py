from flask import Blueprint, request, render_template, jsonify, Response, send_file
from .pdf_utils import extract_text_from_pdf
from .mistral_api import generate_mcqs_from_large_text
from .progress_tracker import set_progress, get_progress, clear_progress, set_mcq_result, get_mcq_result
import os
import uuid
import threading
import time
from .text_utils import summarize_chunk

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/upload_pdf', methods=['POST'])
def upload_pdf():
    mcq_count = int(request.form.get("mcq_count", 10))
    pdf_file = request.files.get('file')
    if not pdf_file:
        return jsonify({"error": "No file uploaded"}), 400

    file_path = os.path.join('app/uploads', pdf_file.filename)
    pdf_file.save(file_path)

    extracted_text = extract_text_from_pdf(file_path)

    job_id = str(uuid.uuid4())
    set_progress(job_id, "Starting MCQ generation...")

    # Background thread to process MCQs
    def process_mcqs():
        mcqs = generate_mcqs_from_large_text(extracted_text, job_id, mcq_count)
        set_mcq_result(job_id, mcqs)  # ✅ store the final MCQs against job_id
        set_progress(job_id, "✅ MCQ generation complete.")

    threading.Thread(target=process_mcqs).start()

    return jsonify({"job_id": job_id})

# SSE progress stream route
@bp.route('/progress_stream/<job_id>')
def progress_stream(job_id):
    def event_stream():
        last_status = ""
        while True:
            status = get_progress(job_id)
            if status != last_status:
                yield f"data: {status}\n\n"
                last_status = status
            if "complete" in status.lower():
                break
            time.sleep(0.5)

    return Response(event_stream(), mimetype="text/event-stream")

# Route to fetch final MCQs
@bp.route('/result/<job_id>')
def get_result(job_id):
    result = get_mcq_result(job_id)
    if result is None:
        return jsonify({"error": "MCQs not ready yet."}), 404
    return jsonify({"mcqs": result})

@bp.route('/pdf_text/<filename>')
def get_pdf_text(filename):
    file_path = os.path.join('app/uploads', filename)
    if not os.path.exists(file_path):
        return jsonify({"error": "File not found"}), 404

    text = extract_text_from_pdf(file_path)
    return jsonify({"text": text})

@bp.route('/pdf_summary/<filename>')
def get_pdf_summary(filename):
    file_path = os.path.join('app/uploads', filename)
    if not os.path.exists(file_path):
        return jsonify({"error": "File not found"}), 404

    from .pdf_utils import extract_text_from_pdf
    full_text = extract_text_from_pdf(file_path)
    summary = summarize_chunk(full_text)
    return jsonify({"summary": summary})

@bp.errorhandler(413)
def file_too_large(e):
    return jsonify({'error': 'File too large. Maximum allowed size is 50MB.'}), 413



