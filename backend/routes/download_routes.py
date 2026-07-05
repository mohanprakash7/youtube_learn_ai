from flask import Blueprint, send_file, jsonify
import os
import logging

logger = logging.getLogger(__name__)
download_bp = Blueprint("download", __name__)

PROCESSED_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "processed_videos")

@download_bp.route("/download_pdf/<folder_name>")
def download_pdf(folder_name):
    try:
        safe_folder = os.path.basename(folder_name)
        pdf_path = os.path.join(PROCESSED_DIR, safe_folder, "report.pdf")
        
        if not os.path.exists(pdf_path):
            return jsonify({"error": "PDF not found"}), 404
        
        return send_file(pdf_path, as_attachment=True, mimetype='application/pdf')
    except Exception as e:
        logger.error(f"Download error: {str(e)}")
        return jsonify({"error": str(e)}), 500
