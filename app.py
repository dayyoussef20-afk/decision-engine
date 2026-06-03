from flask import Flask, request, jsonify, render_template_string
import requests
from dotenv import load_dotenv
import os

load_dotenv()
app = Flask(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
    <title>DecideIQ — AI Purchasing Engine</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }

        body {
            font-family: 'Inter', sans-serif;
            background: #060918;
            color: #e2e8f0;
            min-height: 100vh;
            transition: background 0.3s, color 0.3s;
        }

        body.light {
            background: #f8fafc;
            color: #1e293b;
        }

        /* Nav */
        nav {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 20px 40px;
            border-bottom: 1px solid rgba(255,255,255,0.06);
            background: rgba(6,9,24,0.95);
            backdrop-filter: blur(10px);
            position: sticky;
            top: 0;
            z-index: 100;
            transition: background 0.3s;
        }
        body.light nav {
            background: rgba(248,250,252,0.95);
            border-bottom: 1px solid rgba(0,0,0,0.08);
        }
        .logo { color: #6366f1; font-size: 1.3em; font-weight: 700; letter-spacing: -0.5px; }
        .logo span { color: #e2e8f0; }
        body.light .logo span { color: #1e293b; }
        .nav-right { display: flex; align-items: center; gap: 15px; }
        .nav-badge { background: rgba(99,102,241,0.15); border: 1px solid rgba(99,102,241,0.3); color: #6366f1; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 500; }
        .theme-btn { background: none; border: 1px solid rgba(255,255,255,0.1); color: #64748b; padding: 6px 12px; border-radius: 8px; cursor: pointer; font-size: 13px; font-family: 'Inter', sans-serif; transition: all 0.3s; width: auto; margin-top: 0; }
        .theme-btn:hover { border-color: #6366f1; color: #818cf8; }
        body.light .theme-btn { border-color: rgba(0,0,0,0.1); }

        /* Hero */
        .hero {
            text-align: center;
            padding: 80px 20px 50px;
            background: radial-gradient(ellipse at top, rgba(99,102,241,0.15) 0%, transparent 70%);
        }
        .hero-badge {
            display: inline-block;
            background: rgba(99,102,241,0.1);
            border: 1px solid rgba(99,102,241,0.3);
            color: #818cf8;
            padding: 6px 16px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 500;
            margin-bottom: 24px;
            letter-spacing: 1px;
            text-transform: uppercase;
        }
        .hero h1 {
            font-size: 3em;
            font-weight: 700;
            letter-spacing: -1px;
            margin-bottom: 16px;
            background: linear-gradient(135deg, #e2e8f0 0%, #818cf8 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        body.light .hero h1 {
            background: linear-gradient(135deg, #1e293b 0%, #6366f1 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .hero p { color: #64748b; font-size: 1.1em; max-width: 500px; margin: 0 auto 40px; line-height: 1.6; }

        /* Stats */
        .stats { display: flex; justify-content: center; gap: 40px; margin-bottom: 50px; }
        .stat { text-align: center; }
        .stat-number { font-size: 1.8em; font-weight: 700; color: #6366f1; }
        .stat-label { font-size: 12px; color: #64748b; text-transform: uppercase; letter-spacing: 1px; }

        /* Main */
        .main { max-width: 900px; margin: 0 auto; padding: 0 20px 60px; }

        /* Card */
        .card {
            background: rgba(255,255,255,0.03);
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 16px;
            padding: 30px;
            margin-bottom: 20px;
            transition: border-color 0.3s, background 0.3s;
        }
        body.light .card { background: white; border-color: rgba(0,0,0,0.08); box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
        .card:hover { border-color: rgba(99,102,241,0.3); }
        .card-label { font-size: 12px; font-weight: 600; color: #64748b; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 12px; }

        /* Category buttons */
        .cat-buttons { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 15px; }
        .cat-btn { background: rgba(99,102,241,0.1); border: 1px solid rgba(99,102,241,0.2); color: #818cf8; padding: 8px 16px; border-radius: 20px; cursor: pointer; font-size: 13px; font-family: 'Inter', sans-serif; transition: all 0.3s; width: auto; margin-top: 0; }
        .cat-btn:hover { background: rgba(99,102,241,0.25); border-color: #6366f1; }
        body.light .cat-btn { background: rgba(99,102,241,0.08); }

        /* Textarea */
        textarea {
            width: 100%;
            height: 130px;
            padding: 15px;
            border-radius: 10px;
            background: rgba(0,0,0,0.3);
            color: #e2e8f0;
            border: 1px solid rgba(255,255,255,0.08);
            font-size: 14px;
            font-family: 'Inter', sans-serif;
            resize: vertical;
            line-height: 1.6;
            transition: border-color 0.3s;
        }
        body.light textarea { background: #f8fafc; color: #1e293b; border-color: rgba(0,0,0,0.1); }
        textarea:focus { outline: none; border-color: #6366f1; }
        textarea::placeholder { color: #475569; }

        /* Buttons */
        .btn-primary { width: 100%; padding: 15px; background: linear-gradient(135deg, #6366f1, #818cf8); color: white; border: none; border-radius: 10px; font-size: 15px; font-weight: 600; cursor: pointer; margin-top: 15px; transition: all 0.3s; font-family: 'Inter', sans-serif; letter-spacing: 0.3px; }
        .btn-primary:hover { transform: translateY(-1px); box-shadow: 0 8px 25px rgba(99,102,241,0.4); }
        .btn-primary:disabled { background: #1e293b; color: #475569; transform: none; box-shadow: none; cursor: not-allowed; }
        .btn-secondary { width: 100%; padding: 12px; background: transparent; color: #64748b; border: 1px solid rgba(255,255,255,0.08); border-radius: 10px; font-size: 13px; font-weight: 500; cursor: pointer; margin-bottom: 10px; transition: all 0.3s; font-family: 'Inter', sans-serif; }
        .btn-secondary:hover { border-color: #6366f1; color: #818cf8; }
        body.light .btn-secondary { border-color: rgba(0,0,0,0.1); }

        /* Spinner */
        #spinner { display: none; text-align: center; padding: 30px; color: #64748b; font-size: 14px; }
        .spinner-dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: #6366f1; margin: 0 3px; animation: bounce 1.4s infinite ease-in-out; }
        .spinner-dot:nth-child(2) { animation-delay: 0.2s; }
        .spinner-dot:nth-child(3) { animation-delay: 0.4s; }
        @keyframes bounce { 0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; } 40% { transform: scale(1); opacity: 1; } }

        .counter { text-align: center; color: #475569; font-size: 12px; margin-top: 10px; }

        /* Result */
        #resultContainer { display: none; }
        .section-title { font-size: 12px; font-weight: 600; color: #64748b; text-transform: uppercase; letter-spacing: 2px; margin-bottom: 15px; display: flex; align-items: center; gap: 8px; }
        .section-title::after { content: ''; flex: 1; height: 1px; background: rgba(255,255,255,0.06); }
        body.light .section-title::after { background: rgba(0,0,0,0.08); }

        /* Table */
        .table-card { background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08); border-radius: 16px; overflow: hidden; margin-bottom: 20px; }
        body.light .table-card { background: white; border-color: rgba(0,0,0,0.08); }
        table { width: 100%; border-collapse: collapse; }
        th { background: rgba(99,102,241,0.1); padding: 14px 16px; text-align: center; font-size: 13px; font-weight: 600; color: #818cf8; letter-spacing: 0.5px; border-bottom: 1px solid rgba(255,255,255,0.06); }
        th:first-child { text-align: left; }
        td { padding: 14px 16px; border-bottom: 1px solid rgba(255,255,255,0.04); font-size: 13px; text-align: center; color: #cbd5e1; }
        body.light td { color: #334155; border-bottom-color: rgba(0,0,0,0.04); }
        td:first-child { text-align: left; font-weight: 500; color: #94a3b8; }
        tr:last-child td { border-bottom: none; }
        tr:hover td { background: rgba(99,102,241,0.05); }
        .score-bar { height: 4px; background: rgba(255,255,255,0.06); border-radius: 2px; margin-top: 6px; }
        .score-fill { height: 100%; border-radius: 2px; width: 0%; transition: width 1.5s ease-in-out; }
        .best { background: rgba(99,102,241,0.08) !important; }

        /* Recommendation */
        .rec-card { background: linear-gradient(135deg, rgba(99,102,241,0.1), rgba(129,140,248,0.05)); border: 1px solid rgba(99,102,241,0.3); border-radius: 16px; padding: 24px; margin-bottom: 20px; }
        .rec-card h3 { color: #818cf8; font-size: 13px; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 10px; }
        .rec-card p { color: #e2e8f0; font-size: 14px; line-height: 1.7; }
        body.light .rec-card p { color: #1e293b; }

        /* Confidence */
        .conf-card { background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08); border-radius: 16px; padding: 24px; margin-bottom: 20px; }
        body.light .conf-card { background: white; border-color: rgba(0,0,0,0.08); }
        .conf-card h3 { color: #64748b; font-size: 12px; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 15px; }
        .conf-bar { height: 6px; background: rgba(255,255,255,0.06); border-radius: 3px; overflow: hidden; }
        .conf-fill { height: 100%; border-radius: 3px; background: linear-gradient(to right, #6366f1, #22d3ee); width: 0%; transition: width 1.5s ease-in-out; }
        #confText { color: #64748b; font-size: 13px; margin-top: 10px; }

        /* Chart */
        .chart-card { background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08); border-radius: 16px; padding: 24px; margin-bottom: 20px; }
        body.light .chart-card { background: white; border-color: rgba(0,0,0,0.08); }
        .chart-card h3 { color: #64748b; font-size: 12px; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 20px; }

        /* History */
        .history-item { background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.06); border-radius: 12px; padding: 16px; margin-bottom: 10px; border-left: 3px solid #6366f1; }
        body.light .history-item { background: white; border-color: rgba(0,0,0,0.06); }
        .history-time { color: #334155; font-size: 11px; text-transform: uppercase; letter-spacing: 1px; }
        .history-prompt { color: #64748b; margin-top: 6px; font-size: 13px; }
        .history-rec { color: #6366f1; margin-top: 6px; font-size: 13px; font-weight: 500; }
    </style>
</head>
<body>
    <nav>
        <div class="logo">Decide<span>IQ</span></div>
        <div class="nav-right">
            <button class="theme-btn" onclick="toggleTheme()">🌙 Dark / ☀️ Light</button>
            <div class="nav-badge">⚡ Powered by AI</div>
        </div>
    </nav>

    <div class="hero">
        <div class="hero-badge">AI Decision Engine</div>
        <h1>Make Smarter<br>Purchasing Decisions</h1>
        <p>Stop guessing. Let AI analyze your options and deliver a clear, data-driven recommendation in seconds.</p>
        <div class="stats">
            <div class="stat">
                <div class="stat-number" id="totalCount">0</div>
                <div class="stat-label">Decisions Made</div>
            </div>
            <div class="stat">
                <div class="stat-number">7</div>
                <div class="stat-label">Criteria Analyzed</div>
            </div>
            <div class="stat">
                <div class="stat-number">AI</div>
                <div class="stat-label">Powered</div>
            </div>
        </div>
    </div>

    <div class="main">
        <div class="card">
            <p class="card-label">Select Category</p>
            <div class="cat-buttons">
                <button class="cat-btn" onclick="setCategory('Compare laptops for coding')">💻 Tech</button>
                <button class="cat-btn" onclick="setCategory('Compare cybersecurity software for a company')">🔒 Security</button>
                <button class="cat-btn" onclick="setCategory('Compare smartphones for everyday use')">📱 Mobile</button>
                <button class="cat-btn" onclick="setCategory('Compare cars for daily commuting')">🚗 Cars</button>
                <button class="cat-btn" onclick="setCategory('Compare cloud services for a startup')">☁️ Cloud</button>
            </div>
            <p class="card-label">Describe your decision</p>
            <textarea id="prompt" placeholder="Example: I am an IT manager comparing CrowdStrike, Norton and McAfee for cybersecurity. Budget is 10,000 euros."></textarea>
            <button class="btn-primary" id="btn" onclick="runAnalyze()">⚡ Analyze and Compare</button>
            <p class="counter" id="counter"></p>
        </div>

        <div id="spinner">
            <div>
                <span class="spinner-dot"></span>
                <span class="spinner-dot"></span>
                <span class="spinner-dot"></span>
            </div>
            <p style="margin-top:15px;" id="spinnerText">Consulting the AI oracle...</p>
        </div>

        <div id="resultContainer">
            <p class="section-title">📊 Comparison Matrix</p>
            <div class="table-card">
                <div id="tableContainer"></div>
            </div>

            <div class="rec-card" id="recommendation" style="display:none;"></div>

            <div class="conf-card" id="confidenceSection" style="display:none;">
                <h3>🎯 Confidence Score</h3>
                <div class="conf-bar">
                    <div class="conf-fill" id="confBar"></div>
                </div>
                <p id="confText"></p>
            </div>

            <div class="chart-card" id="chartSection" style="display:none;">
                <h3>📈 Score Comparison Chart</h3>
                <canvas id="radarChart"></canvas>
            </div>

            <button class="btn-secondary" onclick="exportResult()">📋 Export as .txt</button>
            <button class="btn-secondary" onclick="copyResult()">📄 Copy to Clipboard</button>
            <button class="btn-secondary" onclick="clearHistory()" style="margin-bottom:30px;">🗑️ Clear History</button>

            <div id="historySection" style="display:none;">
                <p class="section-title">🕐 Previous Comparisons</p>
                <div id="historyList"></div>
            </div>
        </div>
    </div>

    <script>
        var historyList = [];
        var decisionCount = 0;
        var radarChartInstance = null;
        var loadingMessages = [
            'Consulting the AI oracle... 🔮',
            'Crunching the numbers... 📊',
            'Analyzing your options... 🧠',
            'Comparing like a pro... ⚡',
            'Almost there... 🎯'
        ];
        var msgIndex = 0;
        var msgInterval;

        function toggleTheme() {
            document.body.classList.toggle('light');
        }

        function setCategory(text) {
            document.getElementById('prompt').value = text + '. ';
            document.getElementById('prompt').focus();
        }

        function runAnalyze() {
            var prompt = document.getElementById('prompt').value;
            if (!prompt) { alert('Please enter your question!'); return; }
            document.getElementById('spinner').style.display = 'block';
            document.getElementById('resultContainer').style.display = 'none';
            document.getElementById('btn').disabled = true;

            msgIndex = 0;
            document.getElementById('spinnerText').innerText = loadingMessages[0];
            msgInterval = setInterval(function() {
                msgIndex = (msgIndex + 1) % loadingMessages.length;
                document.getElementById('spinnerText').innerText = loadingMessages[msgIndex];
            }, 1500);

            fetch('/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ prompt: prompt })
            })
            .then(function(res) { return res.json(); })
            .then(function(data) {
                clearInterval(msgInterval);
                if (!data.result) {
                    alert('Something went wrong, try again!');
                    document.getElementById('spinner').style.display = 'none';
                    document.getElementById('btn').disabled = false;
                    return;
                }
                renderTable(data.result);
                document.getElementById('spinner').style.display = 'none';
                document.getElementById('resultContainer').style.display = 'block';
                document.getElementById('btn').disabled = false;
                decisionCount++;
                document.getElementById('totalCount').innerText = decisionCount;
                document.getElementById('counter').innerText = decisionCount + ' decision' + (decisionCount > 1 ? 's' : '') + ' analyzed this session';
            })
            .catch(function() {
                clearInterval(msgInterval);
                alert('Something went wrong, try again!');
                document.getElementById('spinner').style.display = 'none';
                document.getElementById('btn').disabled = false;
            });
        }

        function renderTable(text) {
            text = text.replace(/\*\*/g, '');
            var recommendation = '';
            var recMatch = text.match(/Final Recommendation[:\s]+(.+)/i);
            if (recMatch) recommendation = recMatch[1].trim();

            var lines = text.split('\n').filter(function(l) { return l.includes('|'); });
            var rows = [];

            for (var i = 0; i < lines.length; i++) {
                var line = lines[i];
                if (line.includes('---')) continue;
                var cells = line.split('|').map(function(c) { return c.trim(); }).filter(function(c) { return c !== ''; });
                if (cells.length === 0) continue;
                if (cells[0].toLowerCase().includes('final recommendation')) continue;
                rows.push(cells);
            }

            if (rows.length === 0) {
                document.getElementById('tableContainer').innerHTML = '<p style="color:#475569; text-align:center; padding:30px;">Could not parse table. Please try again.</p>';
                return;
            }

            var bestCol = -1;
            var maxScore = 0;
            for (var r = 0; r < rows.length; r++) {
                if (rows[r][0].toLowerCase().includes('score')) {
                    for (var c = 1; c < rows[r].length; c++) {
                        var match = rows[r][c].match(/(\d+\.?\d*)/);
                        if (match && parseFloat(match[1]) > maxScore) {
                            maxScore = parseFloat(match[1]);
                            bestCol = c;
                        }
                    }
                }
            }

            var scoreData = [];
            var html = '<table>';
            for (var r = 0; r < rows.length; r++) {
                if (r === 0) {
                    html += '<tr>';
                    for (var c = 0; c < rows[r].length; c++) {
                        var label = rows[r][c];
                        if (c === bestCol) label += ' <span style="background:rgba(99,102,241,0.2); color:#818cf8; padding:2px 8px; border-radius:10px; font-size:11px; margin-left:4px;">⭐ Best</span>';
                        html += '<th>' + label + '</th>';
                    }
                    html += '</tr>';
                } else {
                    html += '<tr>';
                    for (var c = 0; c < rows[r].length; c++) {
                        var content = rows[r][c];
                        var scoreMatch = content.match(/^(\d+\.?\d*)\/10$|^(\d+\.?\d*)$/);
                        if (rows[r][0].toLowerCase().includes('score') && scoreMatch) {
                            var score = parseFloat(content);
                            var color = (c === bestCol) ? '#6366f1' : '#334155';
                            var barId = 'bar_' + r + '_' + c;
                            scoreData.push({ id: barId, width: score * 10, color: color });
                            content = content + '<div class="score-bar"><div class="score-fill" id="' + barId + '" style="background:' + color + '"></div></div>';
                        }
                        var isBest = (c === bestCol) ? 'class="best"' : '';
                        html += '<td ' + isBest + '>' + content + '</td>';
                    }
                    html += '</tr>';
                }
            }
            html += '</table>';
            document.getElementById('tableContainer').innerHTML = html;

            setTimeout(function() {
                for (var i = 0; i < scoreData.length; i++) {
                    var el = document.getElementById(scoreData[i].id);
                    if (el) el.style.width = scoreData[i].width + '%';
                }
            }, 100);

            if (recommendation) {
                document.getElementById('recommendation').style.display = 'block';
                document.getElementById('recommendation').innerHTML = '<h3>🏆 Final Recommendation</h3><p>' + recommendation + '</p>';
            } else {
                document.getElementById('recommendation').style.display = 'none';
            }

            showConfidence(rows);
            buildRadarChart(rows);
            saveToHistory(document.getElementById('prompt').value, recommendation);
        }

        function showConfidence(rows) {
            var scores = [];
            for (var r = 0; r < rows.length; r++) {
                if (rows[r][0].toLowerCase().includes('score')) {
                    for (var c = 1; c < rows[r].length; c++) {
                        var match = rows[r][c].match(/(\d+\.?\d*)/);
                        if (match) scores.push(parseFloat(match[1]));
                    }
                }
            }
            if (scores.length === 0) return;
            var max = Math.max.apply(null, scores);
            var min = Math.min.apply(null, scores);
            var confidence = Math.round(((max - min) / max) * 100);
            if (confidence < 20) confidence = 20;
            document.getElementById('confidenceSection').style.display = 'block';
            setTimeout(function() {
                document.getElementById('confBar').style.width = confidence + '%';
            }, 100);
            document.getElementById('confText').innerText = confidence + '% confidence — ' + (confidence > 60 ? 'Strong recommendation' : confidence > 40 ? 'Moderate recommendation' : 'Close call between options');
        }

        function buildRadarChart(rows) {
            var labels = [];
            var datasets = [];
            var colors = ['rgba(99,102,241,0.7)', 'rgba(34,211,238,0.7)', 'rgba(52,211,153,0.7)', 'rgba(251,191,36,0.7)'];
            var options = [];

            if (rows.length > 0) {
                for (var c = 1; c < rows[0].length; c++) {
                    options.push({ name: rows[0][c], data: [] });
                }
            }

            for (var r = 1; r < rows.length; r++) {
                var rowLabel = rows[r][0];
                if (rowLabel.toLowerCase().includes('score') || rowLabel.toLowerCase().includes('price') || rowLabel.toLowerCase().includes('best')) continue;
                var hasNumbers = false;
                for (var c = 1; c < rows[r].length; c++) {
                    var match = rows[r][c].match(/(\d+\.?\d*)/);
                    if (match) hasNumbers = true;
                }
                if (!hasNumbers) continue;
                labels.push(rowLabel);
                for (var c = 1; c < rows[r].length; c++) {
                    var match = rows[r][c].match(/(\d+\.?\d*)/);
                    if (options[c-1]) options[c-1].data.push(match ? parseFloat(match[1]) : 0);
                }
            }

            if (labels.length < 2) {
                document.getElementById('chartSection').style.display = 'none';
                return;
            }

            for (var i = 0; i < options.length; i++) {
                datasets.push({
                    label: options[i].name,
                    data: options[i].data,
                    backgroundColor: colors[i % colors.length].replace('0.7', '0.2'),
                    borderColor: colors[i % colors.length],
                    borderWidth: 2,
                    pointBackgroundColor: colors[i % colors.length]
                });
            }

            document.getElementById('chartSection').style.display = 'block';
            if (radarChartInstance) radarChartInstance.destroy();
            var ctx = document.getElementById('radarChart').getContext('2d');
            radarChartInstance = new Chart(ctx, {
                type: 'radar',
                data: { labels: labels, datasets: datasets },
                options: {
                    responsive: true,
                    plugins: { legend: { labels: { color: '#94a3b8', font: { family: 'Inter', size: 12 } } } },
                    scales: {
                        r: {
                            angleLines: { color: 'rgba(255,255,255,0.06)' },
                            grid: { color: 'rgba(255,255,255,0.06)' },
                            pointLabels: { color: '#94a3b8', font: { family: 'Inter', size: 12 } },
                            ticks: { color: '#475569', backdropColor: 'transparent' }
                        }
                    }
                }
            });
        }

        function saveToHistory(prompt, recommendation) {
            historyList.unshift({ prompt: prompt, recommendation: recommendation, time: new Date().toLocaleTimeString() });
            if (historyList.length > 5) historyList.pop();
            renderHistory();
        }

        function renderHistory() {
            if (historyList.length === 0) return;
            document.getElementById('historySection').style.display = 'block';
            var html = '';
            for (var i = 0; i < historyList.length; i++) {
                html += '<div class="history-item">';
                html += '<p class="history-time">🕐 ' + historyList[i].time + '</p>';
                html += '<p class="history-prompt">' + historyList[i].prompt + '</p>';
                html += '<p class="history-rec">→ ' + historyList[i].recommendation + '</p>';
                html += '</div>';
            }
            document.getElementById('historyList').innerHTML = html;
        }

        function exportResult() {
            var table = document.getElementById('tableContainer').innerText;
            var rec = document.getElementById('recommendation').innerText;
            var conf = document.getElementById('confText').innerText;
            var text = 'DECIDEIQ — AI PURCHASING DECISION ENGINE\n\n' + table + '\n\n' + rec + '\n' + conf;
            var blob = new Blob([text], { type: 'text/plain' });
            var a = document.createElement('a');
            a.href = URL.createObjectURL(blob);
            a.download = 'decision_result.txt';
            a.click();
        }

        function copyResult() {
            var table = document.getElementById('tableContainer').innerText;
            var rec = document.getElementById('recommendation').innerText;
            var text = table + '\n\n' + rec;
            navigator.clipboard.writeText(text);
            alert('Copied to clipboard! ✅');
        }

        function clearHistory() {
            historyList = [];
            document.getElementById('historySection').style.display = 'none';
            document.getElementById('historyList').innerHTML = '';
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML)

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    user_prompt = data.get('prompt', '')
    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {"role": "system", "content": "You are an AI purchasing decision assistant. Respond with a pipe table where the first row is the header with: Criteria | Option1 | Option2 | Option3. Include only relevant criteria rows from: Price, Performance, Security, Ease of Use, Support, Best For, Score (X/10). Never use markdown bold or asterisks. After the table write exactly: Final Recommendation: We recommend [winner name] because [one sentence reason]."},
                    {"role": "user", "content": user_prompt}
                ]
            }
        )
        result = response.json()
        answer = result['choices'][0]['message']['content']
        return jsonify({"result": answer})
    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == '__main__':
    app.run(debug=True, port=5001)