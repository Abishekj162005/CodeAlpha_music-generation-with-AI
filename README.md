# MelodyAI — AI Music Generator

MelodyAI is a modern, lightweight web application that generates short original MIDI music sequences using an AI-inspired sequence model. Users can select a music style, generation length, and creativity level to compose melodies, listen to in-browser synthesizations, and download standard `.mid` files.

Designed for instant Vercel serverless deployment with zero persistent database overhead.

---

## 🌟 Key Features

- **AI Sequence Model**: Probabilistic RNN / Markov matrix transition engine with temperature-based softmax sampling for creativity control.
- **Multiple Music Styles**:
  - 🎻 **Classical**: C Major / A Minor diatonic scale structure.
  - 🎷 **Jazz**: Blues / 7th chord interval structures & syncopated rhythms.
  - 🌌 **Ambient**: Floating pentatonic scale with extended note durations.
  - ⚡ **Electronic**: Natural/Harmonic minor scales with energetic tempo.
  - 🎲 **Random**: Dynamic chromatic scale exploration.
- **Adjustable Parameters**:
  - Note Length: 8, 16, 24, 32, 48 notes.
  - Creativity (Temperature): 0.1 (Predictable) to 1.0 (Experimental).
- **In-Browser Web Audio Synthesizer**: Play generated melodies live directly in the browser with visual note chip highlights & pitch canvas visualizer.
- **Stateless MIDI Download**: Generates standard binary `.mid` files delivered via in-memory base64 payloads and stream downloads.
- **Vercel Serverless Ready**: Designed with `api/index.py` and `vercel.json` rewrites for instant edge serverless deployment.

---

## 🛠️ Technology Stack

- **Backend**: Python 3.x, Flask, music21, NumPy
- **Frontend**: HTML5, Vanilla CSS3 (Glassmorphism Dark Mode), JavaScript (Web Audio API)
- **Deployment**: Vercel Serverless Functions (`api/index.py`, `@vercel/python`)
- **Testing**: unittest / pytest

---

## 📁 Project Structure

```
MelodyAI/
│
├── app.py                      # Flask core application & REST API routes
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation
├── .gitignore                  # Git exclusions
├── vercel.json                 # Vercel serverless configuration
│
├── api/
│   └── index.py                # Serverless entrypoint exporting Flask app
│
├── data/
│   └── midi/
│       ├── classical/          # Seed MIDI samples
│       ├── jazz/               # Seed MIDI samples
│       └── ambient/            # Seed MIDI samples
│
├── models/
│   └── music_model.py          # Sequence model & temperature scaling logits
│
├── utils/
│   ├── midi_processor.py       # music21 MIDI parsing & dataset extraction
│   ├── music_generator.py      # Note generator coordinator
│   └── midi_writer.py          # music21 Stream to MIDI byte converter
│
├── templates/
│   └── index.html              # Modern responsive UI
│
├── static/
│   ├── css/
│   │   └── style.css           # Glassmorphism design system & animations
│   └── js/
│       └── script.js           # Client logic & Web Audio synth engine
│
└── tests/
    └── test_music_generator.py # Automated unit & integration tests
```

---

## 🚀 Installation & Local Run

### 1. Clone the repository
```bash
git clone https://github.com/your-username/MelodyAI.git
cd MelodyAI
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run application
```bash
python app.py
```

Open your browser at `http://127.0.0.1:5000`.

---

## 🧪 Running Tests

To run the automated test suite:

```bash
python -m unittest tests/test_music_generator.py
```

---

## 📡 API Reference

### Health Check
- **`GET /api/health`**
- **Response**:
```json
{
  "status": "healthy",
  "service": "MelodyAI Music Generator",
  "version": "1.0.0"
}
```

### Generate Music
- **`POST /api/generate`**
- **Request Body**:
```json
{
  "style": "classical",
  "length": 16,
  "creativity": 0.7
}
```
- **Response**:
```json
{
  "success": true,
  "message": "Music generated successfully",
  "style": "classical",
  "notes": 16,
  "bpm": 110,
  "creativity": 0.7,
  "sequence": [
    { "pitch": 60, "duration": 0.5, "velocity": 90, "note_name": "C4" }
  ],
  "midi_base64": "TVRoZAAAAAYAAQ..."
}
```

### Download MIDI
- **`POST /api/download`** or **`GET /api/download?midi_base64=...`**
- **Returns**: `audio/midi` binary stream download.

---

## 🌐 Deploying to Vercel

1. Push your repository to GitHub.
2. Connect your GitHub repository to Vercel.
3. Vercel automatically detects `vercel.json` and `api/index.py`.
4. Click **Deploy**!

---

## 📜 License

MIT License &copy; 2026 MelodyAI.
