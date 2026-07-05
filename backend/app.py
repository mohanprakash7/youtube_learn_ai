from flask import Flask, jsonify
from flask_cors import CORS
import os
import logging
from config import ALLOWED_ORIGINS, MAX_FILE_SIZE_MB
from models.video_model import init_db
from routes.video_routes import video_bp
from routes.qa_routes import qa_bp
from routes.download_routes import download_bp

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='../frontend', static_url_path='/')
CORS(app, origins=ALLOWED_ORIGINS)
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE_MB * 1024 * 1024

app.register_blueprint(video_bp)
app.register_blueprint(qa_bp)
app.register_blueprint(download_bp)

@app.route("/")
def index():
    return app.send_static_file("index.html")

@app.errorhandler(413)
def file_too_large(e):
    return jsonify({"error": f"File too large. Max size: {MAX_FILE_SIZE_MB}MB"}), 413

if __name__ == "__main__":
    from config import FLASK_HOST, FLASK_PORT, FLASK_DEBUG
    init_db()
    os.makedirs(os.path.join(os.path.dirname(__file__), "processed_videos"), exist_ok=True)
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG, threaded=True, use_reloader=False)