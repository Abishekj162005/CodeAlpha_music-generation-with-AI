/**
 * Piano Roll Visualizer Renderer
 */
class PianoRollVisualizer {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas ? this.canvas.getContext('2d') : null;
        this.minPitch = 48; // C3
        this.maxPitch = 84; // C6
    }

    render(sequence, activeIndex = -1) {
        if (!this.canvas || !this.ctx) return;
        const ctx = this.ctx;
        const width = this.canvas.width = this.canvas.offsetWidth || 600;
        const height = this.canvas.height = this.canvas.offsetHeight || 160;

        ctx.clearRect(0, 0, width, height);

        // Background piano roll grid
        ctx.fillStyle = '#0a0e1a';
        ctx.fillRect(0, 0, width, height);

        const totalSteps = sequence ? sequence.length : 32;
        const stepWidth = width / Math.max(1, totalSteps);

        // Draw horizontal pitch grid lines
        const pitchCount = this.maxPitch - this.minPitch + 1;
        const noteHeight = height / pitchCount;

        ctx.strokeStyle = 'rgba(255, 255, 255, 0.05)';
        ctx.lineWidth = 1;
        for (let i = 0; i <= pitchCount; i++) {
            const y = i * noteHeight;
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(width, y);
            ctx.stroke();
        }

        // Draw vertical step grid lines
        for (let s = 0; s <= totalSteps; s++) {
            const x = s * stepWidth;
            ctx.beginPath();
            ctx.moveTo(x, 0);
            ctx.lineTo(x, height);
            ctx.stroke();
        }

        if (!sequence || sequence.length === 0) return;

        // Render Note Blocks
        sequence.forEach((n, idx) => {
            const pitch = n.pitch || 60;
            if (pitch <= 0) return; // Rest

            const stepX = idx * stepWidth;
            // Invert Y axis so higher pitch is top
            const clampedPitch = Math.max(this.minPitch, Math.min(this.maxPitch, pitch));
            const noteY = height - ((clampedPitch - this.minPitch + 1) * noteHeight);

            const isActive = idx === activeIndex;

            // Draw Note Block
            ctx.fillStyle = isActive ? '#ec4899' : '#8b5cf6';
            ctx.shadowColor = isActive ? '#ec4899' : 'rgba(139, 92, 246, 0.5)';
            ctx.shadowBlur = isActive ? 12 : 4;

            ctx.beginPath();
            ctx.roundRect(stepX + 1, noteY + 1, Math.max(4, stepWidth - 2), Math.max(4, noteHeight - 2), 3);
            ctx.fill();

            ctx.shadowBlur = 0;
        });

        // Draw Active Playhead Line
        if (activeIndex >= 0 && activeIndex < totalSteps) {
            const playheadX = (activeIndex + 0.5) * stepWidth;
            ctx.strokeStyle = '#38bdf8';
            ctx.lineWidth = 2;
            ctx.shadowColor = '#38bdf8';
            ctx.shadowBlur = 10;
            ctx.beginPath();
            ctx.moveTo(playheadX, 0);
            ctx.lineTo(playheadX, height);
            ctx.stroke();
            ctx.shadowBlur = 0;
        }
    }
}

window.PianoRollVisualizer = PianoRollVisualizer;
