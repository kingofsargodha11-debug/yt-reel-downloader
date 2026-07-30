from flask import Flask, render_template_string, request, jsonify
import subprocess
import os

app = Flask(__name__)

# Single-Page Web Dashboard (HTML + CSS + JS)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Cloud YouTube Chunk & Reel Downloader</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 20px; }
        .card { max-width: 650px; margin: 40px auto; background: #1e293b; padding: 30px; border-radius: 16px; box-shadow: 0 10px 25px rgba(0,0,0,0.5); border: 1px solid #334155; }
        h2 { text-align: center; color: #38bdf8; margin-top: 0; font-size: 26px; }
        p.subtitle { text-align: center; color: #94a3b8; font-size: 14px; margin-bottom: 25px; }
        .form-group { margin-bottom: 20px; }
        label { font-weight: 600; display: block; margin-bottom: 8px; color: #cbd5e1; }
        input, select { width: 100%; padding: 12px; background: #0f172a; border: 1px solid #475569; border-radius: 8px; color: #fff; font-size: 14px; box-sizing: border-box; }
        input:focus, select:focus { border-color: #38bdf8; outline: none; }
        .flex-row { display: flex; gap: 15px; }
        .flex-row > div { flex: 1; }
        .grid-buttons { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 15px; }
        button { padding: 14px; background: #2563eb; color: white; border: none; border-radius: 8px; cursor: pointer; font-weight: bold; font-size: 14px; transition: 0.2s; }
        button:hover { background: #1d4ed8; }
        #status { margin-top: 25px; padding: 15px; background: #0f172a; border-left: 4px solid #38bdf8; border-radius: 6px; display: none; font-size: 14px; line-height: 1.5; }
        .badge { background: #0284c7; color: #fff; padding: 3px 8px; border-radius: 4px; font-size: 12px; }
    </style>
</head>
<body>

<div class="card">
    <h2>🎬 Cloud Video & Reel Downloader</h2>
    <p class="subtitle">🔒 Secure Cloud Proxied • 9:16 Auto-Crop • Custom 30-Min Chunks</p>

    <div class="form-group">
        <label>🔗 YouTube Video URL:</label>
        <input type="text" id="url" placeholder="https://www.youtube.com/watch?v=..." value="https://www.youtube.com/watch?v=QVnYjrQNhqo">
    </div>

    <div class="flex-row">
        <div>
            <label>📺 Max Quality:</label>
            <select id="quality">
                <option value="1080">1080p (Recommended)</option>
                <option value="1440">2K (1440p)</option>
                <option value="2160">4K (2160p)</option>
            </select>
        </div>
        <div>
            <label>📐 Aspect Ratio (Crop):</label>
            <select id="ratio">
                <option value="9:16">9:16 (Vertical Reel / Shorts)</option>
                <option value="4:5">4:5 (Instagram Portrait)</option>
                <option value="16:9">16:9 (Original Landscape)</option>
            </select>
        </div>
    </div>

    <hr style="margin: 25px 0; border: 0; border-top: 1px solid #334155;">

    <label>📦 Select Video Chunk To Process:</label>
    <div class="grid-buttons">
        <button onclick="downloadChunk('Part 1', '00:00:00', '00:30:00')">⚡ Part 1 (00:00 - 00:30)</button>
        <button onclick="downloadChunk('Part 2', '00:30:00', '01:00:00')">⚡ Part 2 (00:30 - 01:00)</button>
        <button onclick="downloadChunk('Part 3', '01:00:00', '01:30:00')">⚡ Part 3 (01:00 - 01:30)</button>
        <button onclick="downloadChunk('Part 4', '01:30:00', '02:00:00')">⚡ Part 4 (01:30 - 02:00)</button>
    </div>

    <div id="status"></div>
</div>

<script>
async function downloadChunk(partName, startTime, endTime) {
    const url = document.getElementById('url').value;
    const quality = document.getElementById('quality').value;
    const ratio = document.getElementById('ratio').value;
    const statusDiv = document.getElementById('status');

    if (!url) {
        alert('Pehle YouTube URL enter karein!');
        return;
    }

    statusDiv.style.display = 'block';
    statusDiv.innerHTML = `⏳ <b>${partName}</b> process ho raha hai Cloud Server par (${quality}p | ${ratio})...<br><small style="color:#94a3b8">Is me 1-2 minute lag sakte hain, please wait!</small>`;

    try {
        const response = await fetch('/download', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url, quality, ratio, startTime, endTime, partName })
        });

        const data = await response.json();
        if (data.status === 'success') {
            statusDiv.innerHTML = `✅ <b>Processing Done!</b><br>File Name: <code>${data.filename}</code><br><span class="badge">Render Cloud Server IP used</span>`;
        } else {
            statusDiv.innerHTML = `❌ <b>Error:</b> ${data.message}`;
        }
    } catch (err) {
        statusDiv.innerHTML = `❌ <b>Server Request Timeout!</b> Video barhi hone ki waja se process time ziada le rahi hai.`;
    }
}
</script>

</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/download', methods=['POST'])
def process_video():
    data = request.json
    url = data.get('url')
    quality = data.get('quality')
    ratio = data.get('ratio')
    start_t = data.get('startTime')
    end_t = data.get('endTime')
    part_name = data.get('partName')

    output_file = f"{part_name.replace(' ', '_')}.mp4"
    time_range = f"*{start_t}-{end_t}"

    format_map = {
        "1080": "bestvideo[height<=1080]+bestaudio/bestvideo[height<=1080]+bestaudio",
        "1440": "bestvideo[height<=1440]+bestaudio/bestvideo[height<=1440]+bestaudio",
        "2160": "bestvideo[height<=2160]+bestaudio/bestvideo[height<=2160]+bestaudio"
    }

    crop_map = {
        "9:16": "crop=w=ih*9/16:h=ih:x=(iw-ow)/2:y=0",
        "4:5": "crop=w=ih*4/5:h=ih:x=(iw-ow)/2:y=0",
        "16:9": None
    }

    selected_format = format_map.get(quality, "bestvideo+bestaudio")
    crop_filter = crop_map.get(ratio)

    command = [
        "yt-dlp",
        "--force-overwrites",
        "--download-sections", time_range,
        "-f", selected_format,
        "--extractor-args", "youtube:player_client=ios,mweb",
        "--merge-output-format", "mp4"
    ]

    # Standard CPU libx264 encoding (Works on Render Linux Servers)
    if crop_filter:
        command.extend(["--postprocessor-args", f"ffmpeg:-vf {crop_filter} -c:v libx264 -c:a copy"])

    command.extend(["-o", output_file, url])

    try:
        res = subprocess.run(command)
        if res.returncode == 0:
            return jsonify({"status": "success", "filename": output_file})
        else:
            return jsonify({"status": "error", "message": "Download failed inside cloud environment."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)