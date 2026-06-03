from flask import Flask, request, jsonify, render_template_string
import requests
from dotenv import load_dotenv
import os

load_dotenv()
app = Flask(__name__)

OPENROUTER_API_KEY = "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"

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>AI Decision Engine</title>
    <style>
        body { font-family: Arial; background: #1a1a2e; color: white; padding: 40px 20px; }
        .container { max-width: 1000px; margin: 0 auto; }
        h1 { color: #e94560; text-align: center; margin-bottom: 5px; }
        .tagline { text-align: center; color: #e94560; font-size: 12px; margin-bottom: 5px; letter-spacing: 2px; }
        .subtitle { text-align: center; color: #aaa; margin-bottom: 30px; }
        textarea { width: 100%; height: 150px; padding: 15px; border-radius: 10px; background: #16213e; color: white; border: 2px solid #e94560; font-size: 15px; }
        button { background: #e94560; color: white; padding: 14px 35px; border: none; border-radius: 10px; cursor: pointer; font-size: 16px; margin-top: 15px; width: 100%; }
        button:hover { background: #c73652; }
        button:disabled { background: #555; cursor: not-allowed; }
        #spinner { display: none; text-align: center; margin-top: 20px; color: #aaa; font-size: 18px; }
        #resultContainer { display: none; margin-top: 30px; }
        .result-title { color: #e94560; font-size: 1.4em; margin-bottom: 15px; text-align: center; }
        table { width: 100%; border-collapse: collapse; border-radius: 10px; overflow: hidden; }
        th { background: #e94560; padding: 14px 15px; text-align: center; font-size: 15px; }
        td { padding: 12px 15px; border-bottom: 1px solid #2a2a4a; font-size: 14px; text-align: center; background: #16213e; }
        td:first-child { text-align: left; font-weight: bold; color: #e94560; }
        tr:hover td { background: #1e2a4a; }
        .score-bar { height: 8px; background: #2a2a4a; border-radius: 4px; margin-top: 6px; }
        .score-fill { height: 100%; border-radius: 4px; width: 0%; transition: width 1.5s ease-in-out; }
        .best { background: #1a3a2a !important; border-left: 4px solid #4caf50; }
        .recommendation { margin-top: 20px; background: #16213e; border: 2px solid #4caf50; border-radius: 10px; padding: 20px; }
        .recommendation h3 { color: #4caf50; margin-bottom: 10px; }
        .confidence { margin-top: 20px; background: #16213e; border-radius: 10px; padding: 20px; border: 2px solid #e94560; }
        .confidence h3 { color: #e94560; margin-bottom: 10px; }
        .conf-bar { height: 20px; background: #2a2a4a; border-radius: 10px; overflow: hidden; }
        .conf-fill { height: 100%; border-radius: 10px; background: linear-gradient(to right, #e94560, #4caf50); width: 0%; transition: width 1.5s ease-in-out; }
        .export-btn { background: #16213e; border: 2px solid #4caf50; color: #4caf50; padding: 10px 20px; border-radius: 8px; cursor: pointer; font-size: 14px; margin-top: 15px; width: 100%; }
        .export-btn:hover { background: #4caf50; color: white; }
        .counter { text-align: center; color: #aaa; font-size: 13px; margin-top: 10px; }
        .history { margin-top: 40px; }
        .history-item { background: #16213e; border-radius: 10px; padding: 15px; margin-bottom: 10px; border-left: 4px solid #e94560; }
        .history-time { color: #aaa; font-size: 12px; }
        .history-prompt { color: white; margin-top: 5px; font-size: 13px; }
        .history-rec { color: #4caf50; margin-top: 5px; font-size: 13px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 AI Purchasing Decision Engine</h1>
        <p class="tagline">POWERED BY AI • BUILT IN PYTHON • ZERO CHAOS, PURE CLARITY</p>
        <p class="subtitle">Describe your purchasing decision and let AI help you choose the best option</p>
        <p class="counter" id="counter">0 decisions analyzed so far</p>
        <textarea id="prompt" placeholder="Example: Compare MacBook Pro, Dell XPS and Lenovo ThinkPad for coding with a budget of 1500 euros"></textarea>
        <button id="btn" onclick="runAnalyze()">⚡ Analyze and Compare</button>
        <div id="spinner">⏳ <span id="spinnerText">Consulting the AI oracle...</span></div>
        <div id="resultContainer">
            <p class="result-title">📊 Comparison Matrix</p>
            <div id="tableContainer"></div>
            <div class="recommendation" id="recommendation"></div>
            <div class="confidence" id="confidenceSection" style="display:none;">
                <h3>🎯 AI Confidence Score</h3>
                <div class="conf-bar">
                    <div class="conf-fill" id="confBar"></div>
                </div>
                <p id="confText" style="color:#aaa; margin-top:8px; font-size:14px;"></p>
            </div>
            <button class="export-btn" onclick="exportResult()">📋 Export Result</button>
        </div>
        <div class="history" id="historySection" style="display:none;">
            <p class="result-title">🕐 Previous Comparisons</p>
            <div id="historyList"></div>
        </div>
    </div>

    <script>
        var historyList = [];
        var decisionCount = 0;
        var loadingMessages = [
            'Consulting the AI oracle... 🔮',
            'Crunching the numbers... 📊',
            'Analyzing your options... 🧠',
            'Comparing like a pro... ⚡',
            'Almost there... 🎯'
        ];
        var msgIndex = 0;
        var msgInterval;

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
                document.getElementById('counter').innerText = decisionCount + ' decision' + (decisionCount > 1 ? 's' : '') + ' analyzed so far';
            })
            .catch(function() {
                clearInterval(msgInterval);
                alert('Something went wrong, try again!');
                document.getElementById('spinner').style.display = 'none';
                document.getElementById('btn').disabled = false;
            });
        }

        function renderTable(text) {
            var recommendation = '';
            var recMatch = text.match(/Final Recommendation[:\s]+(.+)/i);
            if (recMatch) recommendation = recMatch[1].trim();

            var lines = text.split('\\n').filter(function(l) { return l.includes('|'); });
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
                document.getElementById('tableContainer').innerHTML = '<p style="color:#aaa; text-align:center">Could not parse table. Please try again.</p>';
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
                        if (c === bestCol) label += ' <span style="background:#4caf50; color:white; padding:2px 8px; border-radius:10px; font-size:12px;">⭐ Best</span>';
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
                            var color = (c === bestCol) ? '#4caf50' : '#e94560';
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
                html += '<p class="history-rec">✅ ' + historyList[i].recommendation + '</p>';
                html += '</div>';
            }
            document.getElementById('historyList').innerHTML = html;
        }

        function exportResult() {
            var table = document.getElementById('tableContainer').innerText;
            var rec = document.getElementById('recommendation').innerText;
            var conf = document.getElementById('confText').innerText;
            var text = 'AI PURCHASING DECISION ENGINE\\n\\n' + table + '\\n\\n' + rec + '\\n' + conf;
            var blob = new Blob([text], { type: 'text/plain' });
            var a = document.createElement('a');
            a.href = URL.createObjectURL(blob);
            a.download = 'decision_result.txt';
            a.click();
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
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "openai/gpt-3.5-turbo",
                "messages": [
                    {"role": "system", "content": "You are an AI purchasing decision assistant. Respond with a pipe table where the first row is the header with: Criteria | Option1 | Option2 | Option3. Include these criteria rows: Price, Performance, Design, Battery Life, Build Quality, Best For, Score (X/10). After the table write exactly: Final Recommendation: We recommend [winner name] because [one sentence reason]."},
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