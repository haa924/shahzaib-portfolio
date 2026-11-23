from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import numpy as np
import pandas as pd
import os
import logging

# -------- CONFIG --------
# Image path (use this exact path in frontend or fetch from /logo)
LOGO_PATH = "/mnt/data/A_user_interface_screenshot_displays_a_flood_forec.png"

# Put your model.pkl inside the same backend folder or set MODEL_PATH to its location
MODEL_FILENAME = "model.pkl"
# ------------------------

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("flood-backend")

# Load model safely
model = None
model_path = os.path.join(os.path.dirname(__file__), MODEL_FILENAME)
if os.path.exists(model_path):
    try:
        with open(model_path, "rb") as f:
            model = pickle.load(f)
        logger.info(f"Loaded model from {model_path}")
    except Exception as e:
        logger.exception("Failed to load model.pkl")
        model = None
else:
    logger.warning(f"Model file not found at {model_path}. Predictions will return error until model is placed.")

@app.route("/")
def home():
    return jsonify({"msg": "Backend running", "logo": LOGO_PATH})

@app.route("/logo", methods=["GET"])
def logo():
    """
    Return the logo/image URL or path so frontend can use it.
    (Frontend may directly use the /mnt/data/... path in this environment.)
    """
    return jsonify({"url": LOGO_PATH})

@app.route("/zones", methods=["GET"])
def zones():
    """
    Return sample GeoJSON for map polygons and sensor points.
    Replace coordinates with real values when you have them.
    """
    geojson = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {"name": "High risk zone A", "level": "high"},
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [
                        [
                            [72.800, 31.520], [72.805, 31.520], [72.805, 31.525], [72.800, 31.525], [72.800, 31.520]
                        ]
                    ]
                }
            },
            {
                "type": "Feature",
                "properties": {"name": "Medium risk zone B", "level": "medium"},
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [
                        [
                            [72.810, 31.515], [72.815, 31.515], [72.815, 31.52], [72.810, 31.52], [72.810, 31.515]
                        ]
                    ]
                }
            },
            {
                "type": "Feature",
                "properties": {"name": "Sensor-1", "type": "sensor", "water_level": 2.3},
                "geometry": {"type": "Point", "coordinates": [72.803, 31.522]}
            },
            {
                "type": "Feature",
                "properties": {"name": "Sensor-2", "type": "sensor", "water_level": 4.1},
                "geometry": {"type": "Point", "coordinates": [72.812, 31.517]}
            }
        ]
    }
    return jsonify(geojson)


@app.route("/predict", methods=["POST"])
def predict():
    """
    Expect JSON:
    { "rainfall": float, "river_level": float, "humidity": float, "soil_moisture": float }
    Returns: { "risk": 0 or 1 } or error message.
    """
    if model is None:
        return jsonify({"error": "Model not loaded on server."}), 500

    try:
        data = request.get_json(force=True)
        required = ["rainfall", "river_level", "humidity", "soil_moisture"]
        for k in required:
            if k not in data:
                return jsonify({"error": f"Missing field: {k}"}), 400

        # Build DataFrame with column names — matches how model was trained
        X = pd.DataFrame([{
            "rainfall": float(data["rainfall"]),
            "river_level": float(data["river_level"]),
            "humidity": float(data["humidity"]),
            "soil_moisture": float(data["soil_moisture"])
        }])

        # Predict
        pred = model.predict(X)[0]
        # If model returns probability or similar, adapt here
        return jsonify({"risk": int(pred)})
    except Exception as e:
        logger.exception("Prediction error")
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    # For development only. In production use a WSGI server.
    # Use host='0.0.0.0' only if you want to allow external access.
    app.run(debug=True, port=5000)
