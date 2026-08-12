import os
from music21 import stream, note, tempo

def create_seed_midi(filepath, notes_list, bpm=120):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    s = stream.Stream()
    s.append(tempo.MetronomeMark(number=bpm))
    for p, dur in notes_list:
        n = note.Note(p)
        n.quarterLength = dur
        s.append(n)
    s.write('midi', fp=filepath)
    print(f"Created seed MIDI: {filepath}")

if __name__ == "__main__":
    # Classical seed (C major scale snippet)
    create_seed_midi(
        "data/midi/classical/classical_seed1.mid",
        [(60, 0.5), (62, 0.5), (64, 0.5), (65, 0.5), (67, 1.0), (69, 0.5), (71, 0.5), (72, 1.0)],
        110
    )
    # Jazz seed (Blues scale snippet)
    create_seed_midi(
        "data/midi/jazz/jazz_seed1.mid",
        [(60, 0.5), (63, 0.25), (65, 0.5), (66, 0.25), (67, 0.5), (70, 0.75), (72, 1.0)],
        125
    )
    # Ambient seed (Floating pentatonic)
    create_seed_midi(
        "data/midi/ambient/ambient_seed1.mid",
        [(60, 1.0), (64, 1.5), (67, 2.0), (69, 1.0), (72, 2.5)],
        75
    )
