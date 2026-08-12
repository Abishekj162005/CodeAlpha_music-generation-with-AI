import os
import io
import json
import base64
from flask import Flask, render_template, request, jsonify, send_file

from utils.music_generator import generate_music_sequence, load_keras_model_if_available

app = Flask(__name__, template_folder="templates", static_folder="static")

ALLOWED_GENRES = ["classical", "jazz", "piano", "ambient", "electronic", "cinematic", "random"]
ALLOWED_KEYS = ["C Major", "G Major", "D Major", "A Minor", "E Minor", "C Minor"]
MIN_LENGTH, MAX_LENGTH = 4, 64
MIN_CREATIVITY, MAX_CREATIVITY = 0.1, 1.0
MIN_TEMPO, MAX_TEMPO = 60, 180

def validate_generation_params(data):
    """
    Strict validation helper for API inputs.
    Returns (clean_params, error_response, status_code).
    """
    genre = str(data.get("genre", data.get("style", ""))).lower().strip()
    if not genre or genre not in ALLOWED_GENRES:
        return None, jsonify({
            "success": False,
            "message": f"Invalid genre '{genre}'. Allowed genres: {', '.join(ALLOWED_GENRES)}"
        }), 400

    try:
        length = int(data.get("length", 32))
        if length < MIN_LENGTH or length > MAX_LENGTH:
            return None, jsonify({
                "success": False,
                "message": f"Invalid sequence length. Must be between {MIN_LENGTH} and {MAX_LENGTH} notes."
            }), 400
    except (ValueError, TypeError):
        return None, jsonify({"success": False, "message": "Invalid sequence length format."}), 400

    try:
        creativity = float(data.get("creativity", 0.7))
        if creativity < MIN_CREATIVITY or creativity > MAX_CREATIVITY:
            return None, jsonify({
                "success": False,
                "message": f"Creativity must be between {MIN_CREATIVITY} and {MAX_CREATIVITY}."
            }), 400
    except (ValueError, TypeError):
        return None, jsonify({"success": False, "message": "Invalid creativity value format."}), 400

    try:
        tempo = int(data.get("tempo", data.get("bpm", 100)))
        if tempo < MIN_TEMPO or tempo > MAX_TEMPO:
            return None, jsonify({
                "success": False,
                "message": f"Tempo must be between {MIN_TEMPO} and {MAX_TEMPO} BPM."
            }), 400
    except (ValueError, TypeError):
        return None, jsonify({"success": False, "message": "Invalid tempo format."}), 400

    key_sig = str(data.get("key", "C Major")).strip()
    if key_sig not in ALLOWED_KEYS:
        return None, jsonify({
            "success": False,
            "message": f"Invalid musical key '{key_sig}'. Allowed keys: {', '.join(ALLOWED_KEYS)}"
        }), 400

    return {
        "genre": genre,
        "length": length,
        "creativity": creativity,
        "tempo": tempo,
        "key": key_sig
    }, None, 200

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/health", methods=["GET"])
def health_check():
    model, mapping = load_keras_model_if_available()
    return jsonify({
        "status": "healthy",
        "service": "MelodyAI Music Generator",
        "model_loaded": model is not None
    }), 200

@app.route("/api/model-info", methods=["GET"])
def model_info():
    model, mapping = load_keras_model_if_available()
    history_file = os.path.join("models", "training_history.json")
    history_data = {}
    if os.path.exists(history_file):
        try:
            with open(history_file, "r") as f:
                history_data = json.load(f)
        except Exception:
            pass

    return jsonify({
        "success": True,
        "model_name": history_data.get("model_name", "LSTM Neural Network / Markov Predictor"),
        "active_engine": "LSTM Neural Network" if model is not None else "Markov Scale Predictor",
        "model_loaded": model is not None,
        "sequence_length": 32,
        "vocab_size": mapping.get("vocab_size", 11) if mapping else 11,
        "total_notes": mapping.get("total_notes", 43) if mapping else 43,
        "total_sequences": mapping.get("total_sequences", 11) if mapping else 11,
        "supported_genres": ALLOWED_GENRES,
        "supported_keys": ALLOWED_KEYS,
        "training_history": history_data.get("history", [])
    }), 200

@app.route("/api/generate", methods=["POST"])
def generate_music():
    try:
        data = request.get_json() or {}
        params, error_resp, status_code = validate_generation_params(data)
        if error_resp:
            return error_resp, status_code

        result = generate_music_sequence(
            genre=params["genre"],
            length=params["length"],
            creativity=params["creativity"],
            tempo=params["tempo"],
            key_sig=params["key"]
        )

        return jsonify({
            "success": True,
            "message": "Music generated successfully",
            "style": result["genre"],
            "genre": result["genre"],
            "notes": result["length"],
            "notes_generated": result["length"],
            "tempo": result["tempo"],
            "bpm": result["tempo"],
            "key": result["key"],
            "creativity": result["creativity"],
            "engine": result["engine"],
            "sequence": result["notes"],
            "midi_base64": result["midi_base64"],
            "midi_data": result["midi_base64"]
        }), 200

    except Exception as e:
        print(f"Generation error: {e}")
        return jsonify({
            "success": False,
            "message": "Music generation failed. Please try again."
        }), 500

@app.route("/api/regenerate", methods=["POST"])
def regenerate_music():
    return generate_music()

@app.route("/api/download", methods=["POST", "GET"])
def download_midi():
    try:
        if request.method == "POST":
            data = request.get_json() or {}
            midi_b64 = data.get("midi_data", data.get("midi_base64", ""))
            filename = data.get("filename", "melodyai_generated.mid")
        else:
            midi_b64 = request.args.get("midi_data", request.args.get("midi_base64", ""))
            filename = request.args.get("filename", "melodyai_generated.mid")

        if not midi_b64:
            return jsonify({"error": "No MIDI data provided"}), 400

        midi_bytes = base64.b64decode(midi_b64)
        buffer = io.BytesIO(midi_bytes)
        buffer.seek(0)

        return send_file(
            buffer,
            mimetype="audio/midi",
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        return jsonify({"error": "Unable to create MIDI download file"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
