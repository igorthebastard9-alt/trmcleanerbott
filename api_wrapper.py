import io
import os
import shutil
import sys
import tempfile
import zipfile
from typing import List

from flask import Blueprint, current_app, jsonify, request, send_file
from werkzeug.utils import secure_filename
import subprocess

api_bp = Blueprint("api", __name__)


def _get_api_key() -> str:
    return os.environ.get("CLEANER_API_KEY", "")


def _verify_api_key() -> bool:
    provided_key = request.headers.get("x-api-key", "")
    expected_key = _get_api_key()
    if not expected_key:
        current_app.logger.warning("CLEANER_API_KEY environment variable is not set.")
    return expected_key and provided_key == expected_key


def _cleaner_script_path() -> str:
    # Resolve the absolute path to regenerator.py in the project root
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "regenerator.py")


@api_bp.route("/health", methods=["GET"])
def health_check():
    return jsonify({"ok": True})


@api_bp.route("/api/clean", methods=["POST"])
def clean_images():
    if not _verify_api_key():
        return jsonify({"error": "Unauthorized"}), 401

    if "files" not in request.files:
        return jsonify({"error": "No files provided", "details": "Upload 1-10 images using the 'files' field."}), 400

    uploads: List = [file for file in request.files.getlist("files") if file and file.filename]

    if not uploads:
        return jsonify({"error": "No files provided", "details": "Upload 1-10 images using the 'files' field."}), 400

    if not 1 <= len(uploads) <= 10:
        return jsonify({"error": "Invalid file count", "details": "Provide between 1 and 10 files."}), 400

    job_dir = tempfile.mkdtemp(prefix="cleaner_job_")
    job_input = os.path.join(job_dir, "input")
    job_output = os.path.join(job_dir, "output")
    os.makedirs(job_input, exist_ok=True)
    os.makedirs(job_output, exist_ok=True)

    try:
        # Save uploads to temp input directory
        for upload in uploads:
            filename = secure_filename(upload.filename) or "file"
            input_path = os.path.join(job_input, filename)
            upload.save(input_path)

        script_path = _cleaner_script_path()
        if not os.path.exists(script_path):
            return jsonify({"error": "Cleaner script not found"}), 500

        command = [sys.executable, script_path]
        result = subprocess.run(
            command,
            cwd=job_dir,
            check=False,
            capture_output=True,
            text=True,
        )

        if result.stdout:
            print(result.stdout, end="")
        if result.stderr:
            print(result.stderr, end="")

        if result.returncode != 0:
            combined_output = (result.stdout or "") + "\n" + (result.stderr or "")
            return jsonify({
                "error": "Cleaner execution failed",
                "details": combined_output[-2000:],
            }), 500

        produced_files = []
        for root, _, files in os.walk(job_output):
            for file_name in files:
                produced_files.append(os.path.join(root, file_name))

        if not produced_files:
            return jsonify({"error": "Cleaner produced no output", "details": "No files found in temp output directory."}), 500

        memory_file = io.BytesIO()
        with zipfile.ZipFile(memory_file, mode="w", compression=zipfile.ZIP_DEFLATED) as zipf:
            for file_path in produced_files:
                arcname = os.path.relpath(file_path, job_output)
                zipf.write(file_path, arcname)
        memory_file.seek(0)

        response = send_file(
            memory_file,
            mimetype="application/zip",
            as_attachment=True,
            download_name="cleaned.zip",
        )
        return response
    finally:
        shutil.rmtree(job_dir, ignore_errors=True)
