# app/progress_tracker.py

progress_status = {}
mcq_results = {}

def set_progress(job_id, message):
    progress_status[job_id] = message

def get_progress(job_id):
    return progress_status.get(job_id, "No progress available.")

def clear_progress(job_id):
    if job_id in progress_status:
        del progress_status[job_id]

def set_mcq_result(job_id, mcqs):
    mcq_results[job_id] = mcqs

def get_mcq_result(job_id):
    return mcq_results.get(job_id, None)

def clear_mcq_result(job_id):
    if job_id in mcq_results:
        del mcq_results[job_id]
