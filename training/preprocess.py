import os
import json
from music21 import converter, note, chord

def parse_midi_file(filepath):
    """
    Extracts note pitch representations from a MIDI file using music21.
    """
    notes = []
    try:
        midi = converter.parse(filepath)
        try:
            notes_to_parse = midi.flatten().notes
        except AttributeError:
            notes_to_parse = midi.recurse().notes

        for element in notes_to_parse:
            if isinstance(element, note.Note):
                notes.append(str(element.pitch.midi))
            elif isinstance(element, chord.Chord):
                # Pitch string for chord root/top note
                notes.append(str(element.pitches[-1].midi))
            elif isinstance(element, note.Rest):
                notes.append("0")
    except Exception as e:
        print(f"Error parsing {filepath}: {e}")
    return notes

def preprocess_dataset(dataset_dir="data/midi", output_dir="models", seq_length=32):
    """
    Parses all MIDI files in dataset_dir, creates note vocabulary mappings,
    generates input/target sequences, and saves JSON artifacts to output_dir.
    """
    os.makedirs(output_dir, exist_ok=True)
    all_notes = []
    genre_data = {}

    print(f"Scanning MIDI dataset in: {dataset_dir}...")
    
    for root, dirs, files in os.walk(dataset_dir):
        midi_files = [f for f in files if f.endswith(('.mid', '.midi'))]
        genre = os.path.basename(root)
        if midi_files:
            genre_notes = []
            for f in midi_files:
                filepath = os.path.join(root, f)
                parsed = parse_midi_file(filepath)
                if parsed:
                    genre_notes.extend(parsed)
                    all_notes.extend(parsed)
            if genre_notes:
                genre_data[genre] = genre_notes

    # Default fallback vocabulary if empty dataset
    if not all_notes:
        print("No MIDI files found in dataset. Creating default scale vocabulary...")
        default_pitches = [60, 62, 64, 65, 67, 69, 71, 72]
        all_notes = [str(p) for p in default_pitches * 10]

    # Create unique note vocabulary
    pitchnames = sorted(list(set(all_notes)))
    vocab_size = len(pitchnames)
    note_to_int = {n: i for i, n in enumerate(pitchnames)}
    int_to_note = {i: n for i, n in enumerate(pitchnames)}

    # Create fixed-length input sequences (X) and target outputs (y)
    network_input = []
    network_output = []

    # Prepare training sequence pairs
    for i in range(0, len(all_notes) - seq_length):
        sequence_in = all_notes[i:i + seq_length]
        sequence_out = all_notes[i + seq_length]
        network_input.append([note_to_int[char] for char in sequence_in])
        network_output.append(note_to_int[sequence_out])

    # Handle short datasets by padding if necessary
    if not network_input:
        padded_seq = [note_to_int[n] for n in all_notes[:seq_length]]
        while len(padded_seq) < seq_length:
            padded_seq.append(padded_seq[-1])
        network_input.append(padded_seq)
        network_output.append(padded_seq[-1])

    # Save note mapping artifact
    note_mapping = {
        "note_to_int": note_to_int,
        "int_to_note": int_to_note,
        "vocab_size": vocab_size,
        "pitchnames": pitchnames,
        "seq_length": seq_length,
        "total_notes": len(all_notes),
        "total_sequences": len(network_input)
    }

    mapping_file = os.path.join(output_dir, "note_mapping.json")
    with open(mapping_file, "w") as f:
        json.dump(note_mapping, f, indent=2)

    # Save preprocessed dataset artifact
    processed_data = {
        "X": network_input,
        "y": network_output,
        "vocab_size": vocab_size,
        "seq_length": seq_length
    }

    data_file = os.path.join(output_dir, "preprocessed_data.json")
    with open(data_file, "w") as f:
        json.dump(processed_data, f)

    print(f"Preprocessing completed successfully!")
    print(f"Total Notes: {len(all_notes)} | Vocab Size: {vocab_size} | Sequences Created: {len(network_input)}")
    print(f"Mappings saved to: {mapping_file}")
    
    return note_mapping, processed_data

if __name__ == "__main__":
    preprocess_dataset()
