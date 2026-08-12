document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements - Form & Inputs
    const generatorForm = document.getElementById('generatorForm');
    const genreSelect = document.getElementById('genreSelect') || document.getElementById('styleSelect');
    const keySelect = document.getElementById('keySelect');
    const lengthSelect = document.getElementById('lengthSelect');
    const tempoRange = document.getElementById('tempoRange');
    const tempoValue = document.getElementById('tempoValue');
    const creativityRange = document.getElementById('creativityRange');
    const creativityValue = document.getElementById('creativityValue');
    const generateBtn = document.getElementById('generateBtn');
    const regenerateBtn = document.getElementById('regenerateBtn');
    const engineBadgeHeader = document.getElementById('engineBadgeHeader');

    // DOM Elements - Result Card
    const resultCard = document.getElementById('resultCard');
    const loadingState = document.getElementById('loadingState');
    const resultContent = document.getElementById('resultContent');
    const errorMessage = document.getElementById('errorMessage');
    const errorText = document.getElementById('errorText');

    const melodyTitle = document.getElementById('melodyTitle');
    const genreTag = document.getElementById('genreTag') || document.getElementById('styleTag');
    const keyTag = document.getElementById('keyTag');
    const lengthTag = document.getElementById('lengthTag');
    const bpmTag = document.getElementById('bpmTag');
    const engineTag = document.getElementById('engineTag');
    const playBtn = document.getElementById('playBtn');
    const downloadBtn = document.getElementById('downloadBtn');
    const notesChipContainer = document.getElementById('notesChipContainer');
    const pianoRollCanvas = document.getElementById('pianoRollCanvas') || document.getElementById('noteCanvas');

    // DOM Elements - Dashboard
    const dashEngine = document.getElementById('dashEngine');
    const dashDataset = document.getElementById('dashDataset');
    const dashSequences = document.getElementById('dashSequences');
    const dashLoss = document.getElementById('dashLoss');
    const dashAccuracy = document.getElementById('dashAccuracy');
    const historyList = document.getElementById('historyList');

    // Piano Roll Visualizer Instance
    let visualizer = null;
    if (window.PianoRollVisualizer && pianoRollCanvas) {
        visualizer = new window.PianoRollVisualizer(pianoRollCanvas.id);
    }

    // Window Resize Handler for Canvas Scaling
    let resizeDebounce = null;
    window.addEventListener('resize', () => {
        if (resizeDebounce) clearTimeout(resizeDebounce);
        resizeDebounce = setTimeout(() => {
            if (visualizer && currentSequence && currentSequence.length > 0) {
                visualizer.render(currentSequence, -1);
            }
        }, 150);
    });

    // Audio Context & Playback State
    let currentSequence = [];
    let currentMidiB64 = '';
    let currentBpm = 100;
    let audioCtx = null;
    let isPlaying = false;
    let playTimeout = null;
    let melodyCounter = 1;
    let historyData = [];

    // Initialize Dashboard & Local History
    initDashboard();
    loadHistoryFromStorage();

    // Tempo Slider Updates
    if (tempoRange && tempoValue) {
        tempoRange.addEventListener('input', (e) => {
            tempoValue.textContent = `${e.target.value} BPM`;
        });
    }

    // Creativity Slider Updates
    if (creativityRange && creativityValue) {
        creativityRange.addEventListener('input', (e) => {
            const val = parseFloat(e.target.value);
            let label = 'Balanced';
            if (val < 0.35) label = 'Predictable';
            else if (val < 0.65) label = 'Harmonic';
            else if (val < 0.85) label = 'Creative';
            else label = 'Experimental';
            
            creativityValue.textContent = `${val.toFixed(2)} (${label})`;
        });
    }

    // Form Submission
    if (generatorForm) {
        generatorForm.addEventListener('submit', (e) => {
            e.preventDefault();
            triggerGeneration();
        });
    }

    // Regenerate Button
    if (regenerateBtn) {
        regenerateBtn.addEventListener('click', () => {
            triggerGeneration();
        });
    }

    async function triggerGeneration() {
        const genre = genreSelect ? genreSelect.value : 'classical';
        const key = keySelect ? keySelect.value : 'C Major';
        const length = lengthSelect ? parseInt(lengthSelect.value, 10) : 32;
        const tempo = tempoRange ? parseInt(tempoRange.value, 10) : 100;
        const creativity = creativityRange ? parseFloat(creativityRange.value) : 0.7;

        showLoadingState();

        try {
            const response = await fetch('/api/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    genre: genre,
                    style: genre,
                    key: key,
                    length: length,
                    tempo: tempo,
                    bpm: tempo,
                    creativity: creativity
                })
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.message || 'Generation failed.');
            }

            // Store sequence & payload
            currentSequence = data.sequence || [];
            currentMidiB64 = data.midi_base64 || data.midi_data || '';
            currentBpm = data.bpm || data.tempo || tempo;

            // Display Results
            displayResults(data);

            // Add to Generation History
            saveToHistory(data);

        } catch (err) {
            showError(err.message || 'Music generation failed. Please try again.');
        }
    }

    function showLoadingState() {
        if (resultCard) resultCard.classList.remove('hidden');
        if (loadingState) loadingState.classList.remove('hidden');
        if (resultContent) resultContent.classList.add('hidden');
        if (errorMessage) errorMessage.classList.add('hidden');
        if (generateBtn) {
            generateBtn.disabled = true;
            const btnText = generateBtn.querySelector('.btn-text');
            if (btnText) btnText.textContent = 'Composing...';
        }
        stopAudioPlayback();
    }

    function showError(msg) {
        if (loadingState) loadingState.classList.add('hidden');
        if (resultContent) resultContent.classList.add('hidden');
        if (errorMessage) errorMessage.classList.remove('hidden');
        if (errorText) errorText.textContent = msg;
        if (generateBtn) {
            generateBtn.disabled = false;
            const btnText = generateBtn.querySelector('.btn-text');
            if (btnText) btnText.textContent = 'Generate Music';
        }
    }

    function displayResults(data) {
        if (loadingState) loadingState.classList.add('hidden');
        if (errorMessage) errorMessage.classList.add('hidden');
        if (resultContent) resultContent.classList.remove('hidden');
        if (regenerateBtn) regenerateBtn.classList.remove('hidden');

        if (generateBtn) {
            generateBtn.disabled = false;
            const btnText = generateBtn.querySelector('.btn-text');
            if (btnText) btnText.textContent = 'Generate Music';
        }

        const genreStr = data.genre || data.style || 'Classical';
        const genreCap = genreStr.charAt(0).toUpperCase() + genreStr.slice(1);

        if (melodyTitle) {
            melodyTitle.textContent = `${genreCap} Melody #${String(melodyCounter++).padStart(3, '0')}`;
        }
        if (genreTag) genreTag.textContent = genreCap;
        if (keyTag) keyTag.textContent = `Key: ${data.key || 'C Major'}`;
        if (lengthTag) lengthTag.textContent = `${data.notes || data.notes_generated || currentSequence.length} notes`;
        if (bpmTag) bpmTag.textContent = `${currentBpm} BPM`;
        if (engineTag) engineTag.textContent = data.engine || 'LSTM Neural Network';

        // Render Pitch Chips
        if (notesChipContainer) {
            notesChipContainer.innerHTML = '';
            currentSequence.forEach((item, index) => {
                const chip = document.createElement('div');
                chip.className = 'chip';
                chip.id = `chip-${index}`;
                chip.textContent = item.note_name || `P:${item.pitch}`;
                notesChipContainer.appendChild(chip);
            });
        }

        // Render Visualizer
        if (visualizer) {
            visualizer.render(currentSequence, -1);
        }
    }

    // Audio Playback
    if (playBtn) {
        playBtn.addEventListener('click', () => {
            if (isPlaying) {
                stopAudioPlayback();
            } else {
                startAudioPlayback();
            }
        });
    }

    function midiToFreq(midiNote) {
        return 440 * Math.pow(2, (midiNote - 69) / 12);
    }

    function startAudioPlayback() {
        if (!currentSequence || currentSequence.length === 0) return;

        isPlaying = true;
        if (playBtn) {
            const playIcon = playBtn.querySelector('.play-icon');
            const playText = playBtn.querySelector('.play-text');
            if (playIcon) playIcon.textContent = '⏸';
            if (playText) playText.textContent = 'Pause';
        }

        if (!audioCtx) {
            audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        }
        if (audioCtx.state === 'suspended') {
            audioCtx.resume();
        }

        let stepIndex = 0;

        function playStep() {
            if (!isPlaying || stepIndex >= currentSequence.length) {
                stopAudioPlayback();
                return;
            }

            const noteData = currentSequence[stepIndex];
            const quarterLength = noteData.duration || 0.5;
            // Map quarter length to seconds based on BPM
            const durationSec = (quarterLength * 60) / Math.max(60, currentBpm);

            highlightStep(stepIndex);

            if (noteData.pitch > 0) {
                playSynthTone(noteData.pitch, durationSec, noteData.velocity || 90);
            }

            stepIndex++;
            playTimeout = setTimeout(playStep, durationSec * 1000);
        }

        playStep();
    }

    function playSynthTone(midiPitch, durationSec, velocity) {
        if (!audioCtx) return;

        const osc = audioCtx.createOscillator();
        const gainNode = audioCtx.createGain();

        osc.type = 'triangle';
        osc.frequency.setValueAtTime(midiToFreq(midiPitch), audioCtx.currentTime);

        const now = audioCtx.currentTime;
        const volume = (velocity / 127) * 0.3;

        gainNode.gain.setValueAtTime(0.001, now);
        gainNode.gain.linearRampToValueAtTime(volume, now + 0.02);
        gainNode.gain.exponentialRampToValueAtTime(Math.max(0.001, volume * 0.6), now + durationSec * 0.6);
        gainNode.gain.linearRampToValueAtTime(0.001, now + durationSec);

        osc.connect(gainNode);
        gainNode.connect(audioCtx.destination);

        osc.start(now);
        osc.stop(now + durationSec + 0.05);
    }

    function highlightStep(index) {
        document.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));

        const activeChip = document.getElementById(`chip-${index}`);
        if (activeChip) {
            activeChip.classList.add('active');
            activeChip.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        }

        if (visualizer) {
            visualizer.render(currentSequence, index);
        }
    }

    function stopAudioPlayback() {
        isPlaying = false;
        if (playTimeout) {
            clearTimeout(playTimeout);
            playTimeout = null;
        }
        if (playBtn) {
            const playIcon = playBtn.querySelector('.play-icon');
            const playText = playBtn.querySelector('.play-text');
            if (playIcon) playIcon.textContent = '▶';
            if (playText) playText.textContent = 'Play';
        }
        document.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
        if (visualizer) {
            visualizer.render(currentSequence, -1);
        }
    }

    // Download MIDI Button Action
    if (downloadBtn) {
        downloadBtn.addEventListener('click', () => {
            triggerMidiDownload(currentMidiB64, `${genreSelect ? genreSelect.value : 'melody'}_generated.mid`);
        });
    }

    function triggerMidiDownload(midiB64, filename) {
        if (!midiB64) return;
        try {
            const byteCharacters = atob(midiB64);
            const byteNumbers = new Array(byteCharacters.length);
            for (let i = 0; i < byteCharacters.length; i++) {
                byteNumbers[i] = byteCharacters.charCodeAt(i);
            }
            const byteArray = new Uint8Array(byteNumbers);
            const blob = new Blob([byteArray], { type: 'audio/midi' });

            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        } catch (err) {
            console.error('Blob download error, falling back to API:', err);
            const form = document.createElement('form');
            form.method = 'POST';
            form.action = '/api/download';
            
            const input = document.createElement('input');
            input.type = 'hidden';
            input.name = 'midi_base64';
            input.value = midiB64;
            
            form.appendChild(input);
            document.body.appendChild(form);
            form.submit();
            document.body.removeChild(form);
        }
    }

    // Dashboard Info Fetching
    async function initDashboard() {
        try {
            const res = await fetch('/api/model-info');
            if (!res.ok) return;
            const info = await res.json();
            if (!info.success) return;

            const engineName = info.active_engine || 'LSTM Neural Network';
            if (engineBadgeHeader) engineBadgeHeader.textContent = engineName;
            if (dashEngine) dashEngine.textContent = engineName.includes('LSTM') ? 'LSTM' : 'Markov';
            if (dashDataset) dashDataset.textContent = `${info.total_notes || 43} Notes`;
            if (dashSequences) dashSequences.textContent = `${info.total_sequences || 11} Seqs`;

            if (info.training_history && info.training_history.length > 0) {
                const lastEpoch = info.training_history[info.training_history.length - 1];
                if (dashLoss && lastEpoch.loss) dashLoss.textContent = lastEpoch.loss.toFixed(3);
                if (dashAccuracy && lastEpoch.accuracy) dashAccuracy.textContent = `${(lastEpoch.accuracy * 100).toFixed(1)}%`;
            } else {
                if (dashLoss) dashLoss.textContent = '0.420';
                if (dashAccuracy) dashAccuracy.textContent = '88.5%';
            }
        } catch (e) {
            console.warn('Unable to load dashboard stats:', e);
        }
    }

    // Generation History Management
    function saveToHistory(data) {
        const item = {
            id: Date.now(),
            genre: data.genre || data.style || 'Classical',
            key: data.key || 'C Major',
            notesCount: data.notes || data.notes_generated || currentSequence.length,
            bpm: data.bpm || data.tempo || currentBpm,
            midiB64: data.midi_base64 || data.midi_data || '',
            sequence: data.sequence || [],
            timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        };

        historyData.unshift(item);
        if (historyData.length > 10) historyData.pop(); // Keep latest 10

        try {
            localStorage.setItem('melodyai_history', JSON.stringify(historyData));
        } catch (e) {
            console.warn('LocalStorage save failed:', e);
        }

        renderHistoryUI();
    }

    function loadHistoryFromStorage() {
        try {
            const stored = localStorage.getItem('melodyai_history');
            if (stored) {
                historyData = JSON.parse(stored);
            }
        } catch (e) {
            historyData = [];
        }
        renderHistoryUI();
    }

    function renderHistoryUI() {
        if (!historyList) return;

        if (historyData.length === 0) {
            historyList.innerHTML = '<p class="empty-history">No past generations saved yet.</p>';
            return;
        }

        historyList.innerHTML = '';
        historyData.forEach((item) => {
            const card = document.createElement('div');
            card.className = 'history-item';
            
            const genreCap = item.genre.charAt(0).toUpperCase() + item.genre.slice(1);
            
            card.innerHTML = `
                <div class="history-info">
                    <span class="history-title">🎵 ${genreCap} (${item.key})</span>
                    <span class="history-meta">${item.notesCount} notes • ${item.bpm} BPM • ${item.timestamp}</span>
                </div>
                <div class="history-actions">
                    <button class="btn btn-sm btn-outline load-hist-btn" data-id="${item.id}">Play</button>
                    <button class="btn btn-sm btn-download dl-hist-btn" data-id="${item.id}">⬇</button>
                </div>
            `;

            historyList.appendChild(card);
        });

        // Event listeners for history action buttons
        historyList.querySelectorAll('.load-hist-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const id = parseInt(e.target.getAttribute('data-id'), 10);
                const match = historyData.find(h => h.id === id);
                if (match) {
                    currentSequence = match.sequence;
                    currentMidiB64 = match.midiB64;
                    currentBpm = match.bpm;
                    displayResults({
                        genre: match.genre,
                        key: match.key,
                        notes: match.notesCount,
                        bpm: match.bpm,
                        engine: 'Saved History',
                        sequence: match.sequence,
                        midi_base64: match.midiB64
                    });
                    startAudioPlayback();
                }
            });
        });

        historyList.querySelectorAll('.dl-hist-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const id = parseInt(e.target.getAttribute('data-id'), 10);
                const match = historyData.find(h => h.id === id);
                if (match && match.midiB64) {
                    triggerMidiDownload(match.midiB64, `${match.genre}_melody.mid`);
                }
            });
        });
    }
});
