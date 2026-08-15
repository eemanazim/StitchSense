"""
app.py
------
Tiny Flask API that exposes color_chart.py to the React frontend.

Endpoints:
  POST /generate-chart
      form-data:
        image       -> the uploaded photo (file)
        num_colors  -> int, default 6
        grid_size   -> int, default 40
      returns JSON:
        {
          "original_base64": "...",
          "chart_base64": "...",
          "excel_url": "/download-excel"
        }

  GET /download-excel
      returns the most recently generated chart_output.xlsx as a file
      download.

Run:
    pip install -r requirements.txt
    python app.py
    # server runs on http://localhost:5000
"""

import base64
import io
import os
import tempfile

import cv2
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS

from color_chart import generate_chart

app = Flask(__name__)
CORS(app)  # allow the React dev server (different port) to call this API

LAST_EXCEL_PATH = {"path": None}


def image_to_base64(img_rgb):
    """Convert a numpy RGB image into a base64 PNG string for embedding in JSON."""
    img_bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)
    success, buffer = cv2.imencode(".png", img_bgr)
    if not success:
        raise RuntimeError("Failed to encode image")
    return base64.b64encode(buffer).decode("utf-8")


@app.route("/generate-chart", methods=["POST"])
def generate_chart_endpoint():
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded. Use form field name 'image'."}), 400

    file = request.files["image"]
    num_colors = int(request.form.get("num_colors", 6))
    grid_size = int(request.form.get("grid_size", 40))

    # Save the upload to a temp file because color_chart.py reads from disk
    suffix = os.path.splitext(file.filename)[1] or ".jpg"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        file.save(tmp.name)
        tmp_path = tmp.name

    try:
        result = generate_chart(tmp_path, n_colors=num_colors, grid_size=grid_size)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        os.remove(tmp_path)

    LAST_EXCEL_PATH["path"] = result["excel_path"]

    return jsonify({
        "original_base64": image_to_base64(result["original"]),
        "chart_base64": image_to_base64(result["chart_image"]),
        "grid_shape": result["grid_shape"],
        "excel_url": "/download-excel",
    })


@app.route("/download-excel", methods=["GET"])
def download_excel():
    path = LAST_EXCEL_PATH["path"]
    if not path or not os.path.exists(path):
        return jsonify({"error": "No chart generated yet."}), 404
    return send_file(path, as_attachment=True, download_name="stitch_chart.xlsx")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
