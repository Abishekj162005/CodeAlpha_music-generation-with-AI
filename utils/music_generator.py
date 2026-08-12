import os
import json
import base64
import random
import numpy as np

from models.music_model import SequenceModel, GENRE_SCALES, KEY_OFFSETS, midi_to_note_name
from utils.sampling import sample_with_temperature
from utils.midi_writer import create_midi_bytes

# Cached Keras model & mapping reference
_KERAS_MODEL = None
_NOTE_MAPPING = None
_MODEL_LOAD_ATTEMPTED = False

def load_keras_model_if_available():
    global _KERAS_MODEL, _NOTE_MAPPING, _MODEL_LOAD_ATTEMPTED
    if _MODEL_LOAD_ATTEMPTED:
        return _KERAS_MODEL, _NOTE_MAPPING

    _MODEL_LOAD_ATTEMPTED = True
    model_path = os.path.join("models", "melody_model.keras")
    mapping_path = os.path.join("models", "note_mapping.json")

    if os.path.exists(model_path) and os.path.exists(mapping_path):
        try:
            import tensorflow as tf
            _KERAS_MODEL = tf.keras.models.load_model(model_path)
            with open(mapping_path, "r") as f:
                _NOTE_MAPPING = json.load(f)
            print("Successfully loaded Keras LSTM model for production generation!")
        except Exception as e:
            print(f"Keras model load exception (using fallback engine): {e}")

    return _KERAS_MODEL, _NOTE_MAPPING

def generate_music_sequence(genre="classical", length=32, creativity=0.7, tempo=100, key_sig="C Major"):
    """
    Generates music sequence using Keras LSTM if available, or scale-constrained sequence model.
    """
    if genre == "random":
        genre = random.choice(["classical", "jazz", "piano", "ambient", "electronic", "cinematic"])

    keras_model, note_mapping = load_keras_model_if_available()
    engine_type = "Markov Scale Engine"
    notes = []

    if keras_model is not None and note_mapping is not None:
        try:
            engine_type = "LSTM Neural Network"
            int_to_note = note_mapping["int_to_note"]
            seq_length = note_mapping["seq_length"]
            pitchnames = note_mapping["pitchnames"]
            
            # Create seed input sequence
            seed = [random.randint(0, len(pitchnames) - 1) for _ in range(seq_length)]
            pattern = seed[:]

            for step in range(length):
                input_eval = np.array([pattern[-seq_length:]])
                prediction_probabilities = keras_model.predict(input_eval, verbose=0)[0]
                
                # Apply temperature sampling
                idx = sample_with_temperature(prediction_probabilities, temperature=creativity)
                pattern.append(idx)
                
                pitch_str = int_to_note[str(idx)]
                pitch_val = int(pitch_str)
                
                notes.append({
                    "pitch": pitch_val,
                    "duration": 0.5,
                    "velocity": 90,
                    "note_name": midi_to_note_name(pitch_val),
                    "step": step + 1
                })
        except Exception as e:
            print(f"Error during Keras prediction, falling back to SequenceModel: {e}")
            notes = []

    if not notes:
        # Fallback engine
        seq_model = SequenceModel(genre=genre, musical_key=key_sig)
        notes = seq_model.generate_sequence(length=length, creativity=creativity)

    # Convert to MIDI bytes
    midi_bytes = create_midi_bytes(
        notes,
        bpm=tempo,
        key_signature=key_sig,
        instrument_name="Acoustic Grand Piano"
    )
    midi_b64 = base64.b64encode(midi_bytes).decode('utf-8')

    return {
        "success": True,
        "genre": genre,
        "length": len(notes),
        "creativity": creativity,
        "tempo": tempo,
        "key": key_sig,
        "engine": engine_type,
        "notes": notes,
        "midi_base64": midi_b64
    }
