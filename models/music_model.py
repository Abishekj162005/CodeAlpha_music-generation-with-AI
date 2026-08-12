import numpy as np
from utils.sampling import sample_with_temperature

# Key transpose offsets relative to C
KEY_OFFSETS = {
    "C Major": 0,
    "G Major": 7,
    "D Major": 2,
    "A Minor": 9,
    "E Minor": 4,
    "C Minor": 0
}

# Scale patterns per genre (MIDI pitch numbers)
GENRE_SCALES = {
    "classical": [60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79],   # Diatonic C Major / A Minor
    "jazz": [60, 63, 65, 66, 67, 70, 72, 75, 77, 78, 79, 82],        # Blues / 7th scale
    "piano": [60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84],           # Piano express pentatonic
    "ambient": [60, 62, 64, 67, 69, 72, 74, 76, 79, 81],             # Calm floating scale
    "electronic": [60, 62, 63, 65, 67, 68, 70, 72, 74, 75, 77, 79],   # Minor rhythmic scale
    "cinematic": [57, 60, 64, 65, 67, 68, 71, 72, 76, 77, 79],        # Orchestral dramatic scale
    "random": list(range(55, 85))                                   # Chromatic range
}

GENRE_DURATIONS = {
    "classical": [0.5, 0.5, 1.0, 0.5, 1.0, 0.25, 0.25],
    "jazz": [0.5, 0.25, 0.75, 0.5, 0.25, 1.0, 0.5],
    "piano": [0.5, 1.0, 1.5, 0.5, 1.0, 2.0],
    "ambient": [1.0, 2.0, 1.5, 1.0, 2.0, 0.5],
    "electronic": [0.25, 0.25, 0.5, 0.25, 0.5, 0.25],
    "cinematic": [1.0, 1.5, 2.0, 0.5, 1.0, 3.0],
    "random": [0.25, 0.5, 0.75, 1.0]
}

def midi_to_note_name(midi_num):
    if midi_num <= 0:
        return "Rest"
    names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    octave = (midi_num // 12) - 1
    note_str = names[midi_num % 12]
    return f"{note_str}{octave}"

class SequenceModel:
    """
    Lightweight probabilistic RNN/Markov sequence model with temperature controls.
    Generates music notes when Keras LSTM is unavailable or in serverless fallback mode.
    """
    def __init__(self, genre="classical", musical_key="C Major"):
        self.genre = genre if genre in GENRE_SCALES else "classical"
        self.key = musical_key if musical_key in KEY_OFFSETS else "C Major"
        offset = KEY_OFFSETS.get(self.key, 0)
        
        # Base scale transposed to selected key
        base_scale = GENRE_SCALES[self.genre]
        self.scale = [p + offset for p in base_scale]
        self.durations = GENRE_DURATIONS[self.genre]
        self.transition_matrix = self._build_transition_matrix()

    def _build_transition_matrix(self):
        n = len(self.scale)
        matrix = np.zeros((n, n), dtype=np.float32)
        for i in range(n):
            for j in range(n):
                interval = abs(i - j)
                if interval == 0:
                    matrix[i, j] = 1.5
                elif interval in (1, 2):
                    matrix[i, j] = 3.0
                elif interval in (3, 4):
                    matrix[i, j] = 2.0
                elif interval == 5:
                    matrix[i, j] = 2.5
                else:
                    matrix[i, j] = 0.5
        return matrix

    def generate_sequence(self, length=32, creativity=0.7):
        length = max(4, min(64, int(length)))
        creativity = float(creativity)

        sequence = []
        n_notes = len(self.scale)
        current_idx = n_notes // 2

        for step in range(length):
            pitch = self.scale[current_idx]
            dur_idx = sample_with_temperature([1.0] * len(self.durations), temperature=creativity)
            dur = self.durations[dur_idx]
            
            vel = int(85 + np.random.normal(0, 10 * creativity))
            vel = max(50, min(120, vel))

            sequence.append({
                'pitch': int(pitch),
                'duration': float(dur),
                'velocity': vel,
                'note_name': midi_to_note_name(pitch),
                'step': step + 1
            })

            logits = self.transition_matrix[current_idx]
            current_idx = sample_with_temperature(logits, temperature=creativity)

        return sequence
