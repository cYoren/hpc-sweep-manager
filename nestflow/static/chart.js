function renderChart(sweepId) {
    const canvas = document.getElementById("results-chart");
    if (!canvas) return;

    fetch(`/sweep/${sweepId}/results`)
        .then(r => r.json())
        .then(runs => drawScatter(canvas, runs));
}

function drawScatter(canvas, runs) {
    const ctx = canvas.getContext("2d");
    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;
    ctx.scale(dpr, dpr);

    const w = rect.width;
    const h = rect.height;
    const pad = { top: 20, right: 20, bottom: 40, left: 60 };

    const done = runs.filter(r => r.status === "done" && r.metric_value !== null);
    if (done.length === 0) {
        ctx.fillStyle = "#8b949e";
        ctx.font = "14px monospace";
        ctx.textAlign = "center";
        ctx.fillText("No completed runs yet", w / 2, h / 2);
        return;
    }

    const metricKey = done[0].metric_key;
    const values = done.map(r => r.metric_value);
    const minVal = Math.min(...values);
    const maxVal = Math.max(...values);
    const range = maxVal - minVal || 1;

    const plotW = w - pad.left - pad.right;
    const plotH = h - pad.top - pad.bottom;

    ctx.fillStyle = "#0d1117";
    ctx.fillRect(0, 0, w, h);

    ctx.strokeStyle = "#21262d";
    ctx.lineWidth = 1;
    const gridLines = 5;
    for (let i = 0; i <= gridLines; i++) {
        const y = pad.top + (plotH / gridLines) * i;
        ctx.beginPath();
        ctx.moveTo(pad.left, y);
        ctx.lineTo(w - pad.right, y);
        ctx.stroke();

        const val = maxVal - (range / gridLines) * i;
        ctx.fillStyle = "#8b949e";
        ctx.font = "11px monospace";
        ctx.textAlign = "right";
        ctx.fillText(val.toPrecision(3), pad.left - 8, y + 4);
    }

    ctx.fillStyle = "#8b949e";
    ctx.font = "12px monospace";
    ctx.textAlign = "center";
    ctx.fillText(metricKey, w / 2, h - 5);
    ctx.fillText("Run Index", w / 2, h - 5);

    done.forEach((r, i) => {
        const x = pad.left + (i / Math.max(done.length - 1, 1)) * plotW;
        const y = pad.top + plotH - ((r.metric_value - minVal) / range) * plotH;

        ctx.beginPath();
        ctx.arc(x, y, 5, 0, Math.PI * 2);
        ctx.fillStyle = "#58a6ff";
        ctx.fill();

        ctx.beginPath();
        ctx.arc(x, y, 5, 0, Math.PI * 2);
        ctx.strokeStyle = "#1f6feb";
        ctx.lineWidth = 1.5;
        ctx.stroke();
    });

    if (done.length > 1) {
        ctx.beginPath();
        ctx.strokeStyle = "rgba(88, 166, 255, 0.3)";
        ctx.lineWidth = 1;
        done.forEach((r, i) => {
            const x = pad.left + (i / (done.length - 1)) * plotW;
            const y = pad.top + plotH - ((r.metric_value - minVal) / range) * plotH;
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        });
        ctx.stroke();
    }
}
