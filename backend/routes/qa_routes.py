from flask import Blueprint, request, jsonify, send_file
import os
import json
import logging
from services.qa_engine import answer_question_gemini
from services.pdf_generator import generate_pdf
from models.video_model import get_video

logger = logging.getLogger(__name__)
qa_bp = Blueprint("qa", __name__)

PROCESSED_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "processed_videos")


def _chat_history_path(video_folder):
    return os.path.join(video_folder, "chat_history.json")


def _load_chat(video_folder):
    path = _chat_history_path(video_folder)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def _save_chat(video_folder, history):
    with open(_chat_history_path(video_folder), "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


@qa_bp.route("/ask", methods=["POST"])
def ask():
    try:
        data = request.get_json()
        if not data or not data.get("question") or not data.get("transcript"):
            return jsonify({"error": "Missing required fields"}), 400

        question     = data["question"]
        transcript   = data["transcript"]
        video_folder = data.get("video_folder", "")

        answer = answer_question_gemini(transcript, question, folder=video_folder)

        # Persist Q&A to chat_history.json
        if video_folder and os.path.isdir(video_folder):
            history = _load_chat(video_folder)
            history.append({"role": "user", "message": question})
            history.append({"role": "ai",   "message": answer})
            _save_chat(video_folder, history)

        return jsonify({"answer": answer})
    except Exception as e:
        logger.error(f"Q&A error: {str(e)}")
        return jsonify({"error": str(e)}), 500


@qa_bp.route("/download_pdf_with_chat/<folder_name>", methods=["GET"])
def download_pdf_with_chat(folder_name):
    """Regenerate PDF including the latest chat history, then serve it."""
    try:
        safe_folder  = os.path.basename(folder_name)
        folder_path  = os.path.join(PROCESSED_DIR, safe_folder)

        if not os.path.exists(folder_path):
            return jsonify({"error": "Video not found"}), 404

        transcript_path = os.path.join(folder_path, "transcript.txt")
        summary_path    = os.path.join(folder_path, "summary.txt")
        pdf_path        = os.path.join(folder_path, "report.pdf")

        transcript = open(transcript_path, encoding="utf-8").read() if os.path.exists(transcript_path) else ""
        summary    = open(summary_path,    encoding="utf-8").read() if os.path.exists(summary_path)    else ""

        video_meta   = get_video(safe_folder) or {}
        chat_history = _load_chat(folder_path)

        metadata = {
            "title":       video_meta.get("title", safe_folder),
            "source_url":  video_meta.get("source_url", ""),
            "source_type": video_meta.get("source_type", "upload"),
            "created_at":  video_meta.get("created_at", ""),
            "save_dir":    folder_path,
        }

        generate_pdf(transcript, summary, pdf_path, metadata=metadata, chat_history=chat_history)

        return send_file(pdf_path, as_attachment=True,
                         download_name="Video_AI_Report.pdf",
                         mimetype="application/pdf")
    except Exception as e:
        logger.error(f"PDF with chat error: {str(e)}")
        return jsonify({"error": str(e)}), 500
