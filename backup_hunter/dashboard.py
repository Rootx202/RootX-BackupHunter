import threading
import time
from typing import List, Dict, Any
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
import uvicorn

app = FastAPI(title="RootX-BackupHunter Dashboard")

# Global state
findings: List[Dict[str, Any]] = []
stats: Dict[str, Any] = {
    "progress": 0,
    "total": 0,
    "target": "",
    "start_time": None,
    "status": "Starting..."
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RootX-BackupHunter | Real-time Dashboard</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Fira+Code:wght@400;500&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #0a0b10;
            --surface: #161b22;
            --primary: #58a6ff;
            --critical: #f85149;
            --high: #f0883e;
            --medium: #d29922;
            --low: #3fb950;
            --text: #c9d1d9;
            --text-dim: #8b949e;
        }
        body {
            background-color: var(--bg);
            color: var(--text);
            font-family: 'Inter', sans-serif;
            margin: 0;
            display: flex;
            flex-direction: column;
            height: 100vh;
        }
        header {
            padding: 1rem 2rem;
            background: var(--surface);
            border-bottom: 1px solid #30363d;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .brand {
            font-size: 1.5rem;
            font-weight: 700;
            color: var(--primary);
        }
        .stats-bar {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 1rem;
            padding: 1rem 2rem;
            background: #0d1117;
        }
        .stat-card {
            background: var(--surface);
            padding: 1rem;
            border-radius: 8px;
            border: 1px solid #30363d;
        }
        .stat-label {
            font-size: 0.8rem;
            color: var(--text-dim);
            text-transform: uppercase;
        }
        .stat-value {
            font-size: 1.2rem;
            font-weight: 600;
            margin-top: 0.5rem;
        }
        main {
            flex: 1;
            overflow-y: auto;
            padding: 2rem;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            background: var(--surface);
            border-radius: 8px;
            overflow: hidden;
        }
        th {
            text-align: left;
            padding: 1rem;
            background: #21262d;
            color: var(--text-dim);
            font-size: 0.9rem;
        }
        td {
            padding: 1rem;
            border-bottom: 1px solid #30363d;
            font-family: 'Fira Code', monospace;
            font-size: 0.9rem;
        }
        .severity {
            padding: 4px 8px;
            border-radius: 4px;
            font-weight: 600;
            font-size: 0.75rem;
        }
        .sev-CRITICAL { background: rgba(248, 81, 73, 0.15); color: var(--critical); border: 1px solid var(--critical); }
        .sev-HIGH { background: rgba(240, 136, 62, 0.15); color: var(--high); border: 1px solid var(--high); }
        .sev-MEDIUM { background: rgba(210, 153, 34, 0.15); color: var(--medium); border: 1px solid var(--medium); }
        .sev-LOW { background: rgba(63, 185, 80, 0.15); color: var(--low); border: 1px solid var(--low); }
        
        .progress-container {
            width: 100%;
            background: #21262d;
            height: 8px;
            border-radius: 4px;
            margin-top: 10px;
        }
        .progress-fill {
            height: 100%;
            background: var(--primary);
            border-radius: 4px;
            transition: width 0.3s ease;
        }
    </style>
</head>
<body>
    <header>
        <div class="brand">RootX-BackupHunter</div>
        <div id="target-display" style="color: var(--text-dim)">Target: Loading...</div>
    </header>
    
    <div class="stats-bar">
        <div class="stat-card">
            <div class="stat-label">Progress</div>
            <div class="stat-value" id="progress-text">0%</div>
            <div class="progress-container"><div class="progress-fill" id="progress-bar" style="width: 0%"></div></div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Total Findings</div>
            <div class="stat-value" id="total-findings">0</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Threads</div>
            <div class="stat-value" id="thread-count">-</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Status</div>
            <div class="stat-value" id="scan-status">Waiting</div>
        </div>
    </div>

    <main>
        <table>
            <thead>
                <tr>
                    <th>Severity</th>
                    <th>URL</th>
                    <th>Status</th>
                    <th>Size</th>
                    <th>Type</th>
                </tr>
            </thead>
            <tbody id="findings-table">
                <!-- Data will be injected here -->
            </tbody>
        </table>
    </main>

    <script>
        async function updateData() {
            try {
                const response = await fetch('/api/data');
                const data = await response.json();
                
                // Update stats
                document.getElementById('target-display').innerText = `Target: ${data.stats.target}`;
                const progress = data.stats.total > 0 ? (data.stats.progress / data.stats.total * 100).toFixed(1) : 0;
                document.getElementById('progress-text').innerText = `${progress}% (${data.stats.progress}/${data.stats.total})`;
                document.getElementById('progress-bar').style.width = `${progress}%`;
                document.getElementById('total-findings').innerText = data.findings.length;
                document.getElementById('scan-status').innerText = data.stats.status;
                
                // Update table
                const tbody = document.getElementById('findings-table');
                tbody.innerHTML = data.findings.map(f => `
                    <tr>
                        <td><span class="severity sev-${f.severity}">${f.severity}</span></td>
                        <td><a href="${f.url}" target="_blank" style="color: var(--text); text-decoration: none;">${f.url}</a></td>
                        <td>${f.status_code}</td>
                        <td>${f.content_length_human || f.content_length}</td>
                        <td>${f.content_type}</td>
                    </tr>
                `).join('');
                
            } catch (e) {
                console.error("Failed to fetch data", e);
            }
        }
        setInterval(updateData, 1000);
    </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def get_dashboard():
    return HTML_TEMPLATE

@app.get("/api/data")
async def get_data():
    return {"findings": findings, "stats": stats}

def run_server(port: int = 8000):
    try:
        uvicorn.run(app, host="127.0.0.1", port=port, log_level="error")
    except Exception as e:
        if "[Errno 10048]" in str(e) or "address already in use" in str(e).lower():
            # Try next port
            run_server(port + 1)
        else:
            print(f" [!] Dashboard error: {e}")

def start_dashboard():
    # We'll try to find a port before starting the thread to avoid silent failures
    import socket
    def find_free_port(start_port: int) -> int:
        port = start_port
        while port < 65535:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                try:
                    s.bind(("127.0.0.1", port))
                    return port
                except OSError:
                    port += 1
        return start_port

    port = find_free_port(8000)
    thread = threading.Thread(target=run_server, args=(port,), daemon=True)
    thread.start()
    print(f"[*] Dashboard started at http://127.0.0.1:{port}")
    return thread
