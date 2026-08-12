import os
from music21 import converter, instrument, note, chord

def parse_midi_file(filepath):
    """
    Parses a single MIDI file using music21 and extracts pitch integers and durations.
    
    Returns: List of dicts [{'pitch': int, 'duration': float}]
    """
    notes = []
    try:
        midi = converter.parse(filepath)
        notes_to_parse = None

        try:
            notes_to_parse = midi.flatten().notes
        except AttributeError:
            notes_to_parse = midi.recurse().notes

        for element in notes_to_parse:
            if isinstance(element, note.Note):
                notes.append({
                    'pitch': element.pitch.midi,
                    'duration': float(element.quarterLength)
                })
            elif isinstance(element, chord.Chord):
                # For chords, take highest note for melody representation
                notes.append({
                    'pitch': element.pitches[-1].midi,
                    'duration': float(element.quarterLength)
                })
            elif isinstance(element, note.Rest):
                notes.append({
                    'pitch': 0,
                    'duration': float(element.quarterLength)
                })
    except Exception as e:
        print(f"Error processing MIDI file {filepath}: {e}")
        
    return notes

def load_midi_dataset(dataset_dir):
    """
    Scans a directory for .mid/.midi files and extracts sequence data grouped by style.
    
    Returns: Dict mapping style_name -> list of note dicts
    """
    dataset = {}
    if not os.path.exists(dataset_dir):
        return dataset

    for root, dirs, files in os.walk(dataset_dir):
        style = os.path.basename(root)
        midi_files = [f for f in files if f.endswith(('.mid', '.midi'))]
        if midi_files:
            dataset[style] = []
            for f in midi_files:
                full_path = os.path.join(root, f)
                parsed_notes = parse_midi_file(full_path)
                if parsed_notes:
                    dataset[style].extend(parsed_notes)

    return dataset
