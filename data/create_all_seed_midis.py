import os
from music21 import stream, note, tempo, key

def create_seed_midi(filepath, notes_list, bpm=120, key_name="C"):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    s = stream.Stream()
    s.append(tempo.MetronomeMark(number=bpm))
    s.append(key.Key(key_name))
    for p, dur in notes_list:
        if p <= 0:
            r = note.Rest()
            r.quarterLength = dur
            s.append(r)
        else:
            n = note.Note(p)
            n.quarterLength = dur
            s.append(n)
    s.write('midi', fp=filepath)
    print(f"Created seed MIDI: {filepath}")

if __name__ == "__main__":
    # Classical seed
    create_seed_midi(
        "data/midi/classical/classical_seed1.mid",
        [(60, 0.5), (62, 0.5), (64, 0.5), (65, 0.5), (67, 1.0), (69, 0.5), (71, 0.5), (72, 1.0), (67, 0.5), (64, 0.5), (60, 1.0)],
        110, "C"
    )
    # Jazz seed
    create_seed_midi(
        "data/midi/jazz/jazz_seed1.mid",
        [(60, 0.5), (63, 0.25), (65, 0.5), (66, 0.25), (67, 0.5), (70, 0.75), (72, 1.0), (67, 0.5), (63, 0.5), (60, 1.0)],
        125, "C"
    )
    # Piano seed
    create_seed_midi(
        "data/midi/piano/piano_seed1.mid",
        [(60, 1.0), (64, 1.0), (67, 1.0), (72, 2.0), (71, 1.0), (69, 1.0), (67, 2.0), (64, 1.0), (60, 2.0)],
        90, "C"
    )
    # Ambient seed
    create_seed_midi(
        "data/midi/ambient/ambient_seed1.mid",
        [(60, 1.5), (64, 1.5), (67, 2.0), (69, 1.5), (72, 2.5), (67, 2.0), (60, 3.0)],
        75, "C"
    )
