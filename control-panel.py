from flask import Flask, render_template, request, jsonify
import subprocess
import threading
import os
import psutil
import time
from datetime import datetime

app = Flask(__name__)
bot_process = None
bot_logs = []

class BotManager:
    def __init__(self):
        self.process = None
        self.logs = ["Bot control panel started!", "Upload your app.py and requirements.txt"]
    
    def start_bot(self):
        global bot_process
        try:
            if self.process and self.process.poll() is None:
                return False, "Bot is already running"
            
            if not os.path.exists("app.py"):
                return False, "ERROR: No app.py found! Upload your bot file first."
            
            # Install requirements
            if os.path.exists("requirements.txt"):
                self.add_log("Installing dependencies...")
                result = subprocess.run(["pip", "install", "-r", "requirements.txt"], 
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    self.add_log("Dependencies installed successfully")
                else:
                    self.add_log("Failed to install some dependencies")
            
            # Start bot
            self.add_log("Starting Discord bot...")
            self.process = subprocess.Popen(
                ["python", "app.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            # Start log reader
            threading.Thread(target=self.read_logs, daemon=True).start()
            return True, "SUCCESS: Bot started successfully!"
        except Exception as e:
            return False, f"ERROR: {str(e)}"
    
    def stop_bot(self):
        try:
            if self.process:
                self.process.terminate()
                self.process.wait(timeout=10)
                self.add_log("Bot stopped")
                return True, "SUCCESS: Bot stopped successfully"
            return False, "ERROR: No bot process running"
        except Exception as e:
            return False, f"ERROR: {str(e)}"
    
    def kill_bot(self):
        try:
            if self.process:
                self.process.kill()
                self.add_log("Bot killed forcefully")
                return True, "SUCCESS: Bot killed"
            return False, "ERROR: No bot process running"
        except Exception as e:
            return False, f"ERROR: {str(e)}"
    
    def read_logs(self):
        while self.process and self.process.poll() is None:
            try:
                output = self.process.stdout.readline()
                if output:
                    self.add_log(output.strip())
            except:
                break
    
    def add_log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.logs.append(f"[{timestamp}] {message}")
        if len(self.logs) > 50:
            self.logs.pop(0)

bot_manager = BotManager()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/start', methods=['POST'])
def start_bot():
    success, message = bot_manager.start_bot()
    return jsonify({"success": success, "message": message})

@app.route('/api/stop', methods=['POST'])
def stop_bot():
    success, message = bot_manager.stop_bot()
    return jsonify({"success": success, "message": message})

@app.route('/api/kill', methods=['POST'])
def kill_bot():
    success, message = bot_manager.kill_bot()
    return jsonify({"success": success, "message": message})

@app.route('/api/restart', methods=['POST'])
def restart_bot():
    bot_manager.stop_bot()
    time.sleep(2)
    success, message = bot_manager.start_bot()
    return jsonify({"success": success, "message": message})

@app.route('/api/status')
def get_status():
    cpu = psutil.cpu_percent()
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    bot_running = bot_manager.process and bot_manager.process.poll() is None
    
    return jsonify({
        "bot_status": "running" if bot_running else "stopped",
        "cpu": cpu,
        "memory": memory.percent,
        "disk": disk.percent,
        "logs": bot_manager.logs[-20:]  # Last 20 logs
    })

@app.route('/api/upload', methods=['POST'])
def upload_files():
    try:
        if 'app_file' in request.files:
            file = request.files['app_file']
            if file.filename:
                file.save('app.py')
                bot_manager.add_log(f"Uploaded: {file.filename}")
        
        if 'req_file' in request.files:
            file = request.files['req_file']
            if file.filename:
                file.save('requirements.txt')
                bot_manager.add_log(f"Uploaded: {file.filename}")
        
        return jsonify({"success": True, "message": "SUCCESS: Files uploaded successfully!"})
    except Exception as e:
        return jsonify({"success": False, "message": f"ERROR: Upload failed: {str(e)}"})

# SIMPLE HTML TEMPLATE - NO EMOJI ISSUES
html_template = '''<!DOCTYPE html>
<html>
<head>
    <title>ABPS Bot Hosting</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            margin: 0;
            padding: 20px;
            min-height: 100vh;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        .header {
            text-align: center;
            margin-bottom: 30px;
        }
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        .card {
            background: rgba(255,255,255,0.1);
            padding: 20px;
            border-radius: 15px;
            margin-bottom: 20px;
            backdrop-filter: blur(10px);
        }
        .controls {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 10px;
            margin: 20px 0;
        }
        .btn {
            padding: 12px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            transition: 0.3s;
        }
        .btn-start { background: #28a745; color: white; }
        .btn-stop { background: #dc3545; color: white; }
        .btn-kill { background: #ffc107; color: black; }
        .btn-restart { background: #17a2b8; color: white; }
        .btn:hover { opacity: 0.8; transform: translateY(-2px); }
        .log-container {
            background: #1e1e1e;
            color: #00ff00;
            padding: 15px;
            border-radius: 10px;
            font-family: monospace;
            height: 300px;
            overflow-y: auto;
            margin-bottom: 20px;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 15px;
            margin: 20px 0;
        }
        .stat-card {
            background: rgba(0,0,0,0.3);
            padding: 15px;
            border-radius: 10px;
            text-align: center;
        }
        .stat-value {
            font-size: 1.5em;
            font-weight: bold;
            margin: 10px 0;
        }
        .upload-btn {
            background: #6f42c1;
            color: white;
            padding: 10px 20px;
            border-radius: 8px;
            cursor: pointer;
            display: inline-block;
            margin: 10px 0;
            border: none;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>ABPS Discord Bot Hosting</h1>
            <p>24/7 Free Cloud Hosting</p>
        </div>
        
        <div class="card">
            <h3>System Resources</h3>
            <div class="stats">
                <div class="stat-card">
                    <div>CPU</div>
                    <div class="stat-value" id="cpu-value">0%</div>
                </div>
                <div class="stat-card">
                    <div>Memory</div>
                    <div class="stat-value" id="memory-value">0%</div>
                </div>
                <div class="stat-card">
                    <div>Disk</div>
                    <div class="stat-value" id="disk-value">0%</div>
                </div>
            </div>
        </div>
        
        <div class="card">
            <h3>Bot Status: <span id="bot-status">STOPPED</span></h3>
            <div class="controls">
                <button class="btn btn-start" onclick="controlBot('start')">Start</button>
                <button class="btn btn-stop" onclick="controlBot('stop')">Stop</button>
                <button class="btn btn-kill" onclick="controlBot('kill')">Kill</button>
                <button class="btn btn-restart" onclick="controlBot('restart')">Restart</button>
            </div>
            
            <button class="upload-btn" onclick="uploadFiles()">Upload Bot Files (app.py + requirements.txt)</button>
        </div>
        
        <div class="card">
            <h3>Console Logs</h3>
            <div class="log-container" id="logs"></div>
        </div>
    </div>

    <script>
        async function controlBot(action) {
            const response = await fetch('/api/' + action, {method: 'POST'});
            const result = await response.json();
            alert(result.message);
            updateStatus();
        }
        
        async function uploadFiles() {
            const input = document.createElement('input');
            input.type = 'file';
            input.multiple = true;
            input.onchange = async (e) => {
                const formData = new FormData();
                for (let file of e.target.files) {
                    if (file.name === 'app.py' || file.name === 'requirements.txt') {
                        formData.append(file.name.replace('.', '_file'), file);
                    }
                }
                const response = await fetch('/api/upload', {method: 'POST', body: formData});
                const result = await response.json();
                alert(result.message);
                updateStatus();
            };
            input.click();
        }
        
        async function updateStatus() {
            const response = await fetch('/api/status');
            const data = await response.json();
            document.getElementById('bot-status').textContent = data.bot_status.toUpperCase();
            document.getElementById('cpu-value').textContent = data.cpu.toFixed(1) + '%';
            document.getElementById('memory-value').textContent = data.memory.toFixed(1) + '%';
            document.getElementById('disk-value').textContent = data.disk.toFixed(1) + '%';
            document.getElementById('logs').innerHTML = data.logs.map(log => '<div>' + log + '</div>').join('');
            document.getElementById('logs').scrollTop = document.getElementById('logs').scrollHeight;
        }
        
        setInterval(updateStatus, 2000);
        updateStatus();
    </script>
</body>
</html>'''

if __name__ == '__main__':
    os.makedirs('templates', exist_ok=True)
    
    # Create HTML file without encoding issues
    with open('templates/index.html', 'w', encoding='utf-8') as f:
        f.write(html_template)
    
    print("ABPS Bot Control Panel Starting...")
    print("Local Access: http://localhost:5000")
    print("Upload your app.py and requirements.txt via the web interface!")
    app.run(host='0.0.0.0', port=5000, debug=False)