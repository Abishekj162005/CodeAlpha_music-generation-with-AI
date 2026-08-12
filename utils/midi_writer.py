import os
import tempfile
from music21 import stream, note, tempo, key, instrument

KEY_MAPPINGS = {
    "C Major": key.Key("C", "major"),
    "G Major": key.Key("G", "major"),
    "D Major": key.Key("D", "major"),
    "A Minor": key.Key("A", "minor"),
    "E Minor": key.Key("E", "minor"),
    "C Minor": key.Key("C", "minor")
}

def create_midi_bytes(note_sequence, bpm=120, key_signature="C Major", instrument_name="Acoustic Grand Piano"):
    """
    Converts note sequence into MIDI bytes, embedding musical key signature and tempo.

    note_sequence: List of dicts [{'pitch': int, 'duration': float, 'velocity': int}]
    bpm: Beats Per Minute (60 to 180)
    key_signature: Key name string
    """
    s = stream.Stream()

    # Add tempo mark
    s.append(tempo.MetronomeMark(number=int(bpm)))

    # Add key signature
    if key_signature in KEY_MAPPINGS:
        s.append(KEY_MAPPINGS[key_signature])
    else:
        s.append(key.Key("C", "major"))

    # Add instrument
    try:
        if instrument_name == "Electric Piano":
            s.append(instrument.ElectricPiano())
        elif instrument_name == "Synthesizer" or instrument_name == "Synth":
            s.append(instrument.ElectricOrgan())
        elif instrument_name == "Acoustic Guitar":
            s.append(instrument.AcousticGuitar())
        else:
            s.append(instrument.Piano())
    except Exception:
        s.append(instrument.Piano())

    for item in note_sequence:
        if isinstance(item, dict):
            p = item.get('pitch', 60)
            dur = item.get('duration', 0.5)
            vel = item.get('velocity', 90)
        elif isinstance(item, (int, float)):
            p = int(item)
            dur = 0.5
            vel = 90
        else:
            continue

        if p <= 0:
            r = note.Rest()
            r.quarterLength = float(dur)
            s.append(r)
        else:
            n = note.Note(int(p))
            n.quarterLength = float(dur)
            n.volume.velocity = int(vel)
            s.append(n)

    # Temporary file output for music21 serialization
    tmp_fd, tmp_path = tempfile.mkstemp(suffix='.mid')
    try:
        os.close(tmp_fd)
        s.write('midi', fp=tmp_path)
        with open(tmp_path, 'rb') as f:
            midi_bytes = f.read()
        return midi_bytes
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
