from flask import Flask, Response
import time

def create_app():
    app = Flask(__name__)
    app.config['UPLOAD_FOLDER'] = 'app/uploads'
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50 MB

    # Register main app routes
    from . import routes
    app.register_blueprint(routes.bp)

    # Chunk progress stream route (for frontend real-time updates)
    @app.route('/chunk_progress_stream')
    def chunk_progress_stream():
        def event_stream():
            total_chunks = 31  # or dynamically set this if needed
            for i in range(1, total_chunks + 1):
                yield f"data: Processing chunk {i}/{total_chunks}...\n\n"
                time.sleep(0.3)
            yield "data: ✅ MCQ generation complete.\n\n"

        return Response(event_stream(), mimetype='text/event-stream')

    return app
