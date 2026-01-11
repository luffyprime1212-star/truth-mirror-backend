"""
TRUTH MIRROR AI - COMPLETE WORKING VERSION
With OpenAI API + Android Support
"""

# ---------- IMPORTS ----------
from flask import Flask, request, jsonify
from flask_cors import CORS  # Android ke liye
import sqlite3
from datetime import datetime
import openai
import os

# ---------- INITIALIZE ----------
app = Flask(__name__)
CORS(app)  # Android/iOS ke liye zaroori

# ---------- OPENAI SETUP ----------
# YAHAN APNA OPENAI API KEY DALO
import openai
import os

openai.api_key = os.getenv("OPENROUTER_API_KEY")
openai.api_base = "https://openrouter.ai/api/v1"

def get_ai_response(user_input, mode="truth"):
    """OpenAI se smart response lao"""
    try:
        if mode == "truth":
            prompt = f"""Tum ek brutal Indian mentor ho. Hinglish me bolo.
            User ne kaha: "{user_input}"
            Excuse pakdo. Ek line me gali do. Phir practical task do.
            End with: "Aaj ka kaam: <task>"
            Example: "Arey bewakoof! Kal ka kal hota rahega. Aaj ka kaam: 10 minute baith ke HTML likho"
            
            Response:"""
            
        elif mode == "code":
            prompt = f"""User chahta hai: {user_input}
            Complete working code do HTML/CSS/JS ya Python me.
            Beginner-friendly code. Comments Hindi me.
            
            Code:"""
            
        elif mode == "content":
            prompt = f"""Instagram Reels ka content idea do.
            Include: Hook, Visual idea, Music, Editing steps.
            Template: 
            1. Hook (0-2 sec)
            2. Process (3-5 sec)  
            3. Result (6-8 sec)
            4. CTA (9-10 sec)
            
            Idea:"""
        
        response = openai.ChatCompletion.create(
            model="openai/gpt-3.5-turbo"
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=300
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        # Fallback responses
        fallbacks = {
            "truth": "Arey! Server ko bhi aaram chahiye kya? Aaj ka kaam: 5 minute fresh ho ke aao.",
            "code": "<html><body><h1>Code aayega thoda wait karo</h1></body></html>",
            "content": "Reel Idea: Before/After coding struggle dikhao. Music: Lofi beats."
        }
        return fallbacks.get(mode, "Try again.")

# ---------- DATABASE ----------
def init_db():
    conn = sqlite3.connect('truth_mirror.db')
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT,
                  created TEXT)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS tasks
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  task TEXT,
                  completed INTEGER DEFAULT 0,
                  created TEXT)''')
    
    conn.commit()
    conn.close()

init_db()

# ---------- APIS ----------

@app.route('/api/truth', methods=['POST'])
def api_truth():
    """Main API for Truth Check"""
    data = request.json
    text = data.get('text', '')
    user_id = data.get('user_id', 1)
    
    # AI se response lo
    ai_response = get_ai_response(text, "truth")
    
    # Database me save karo
    conn = sqlite3.connect('truth_mirror.db')
    c = conn.cursor()
    c.execute("INSERT INTO tasks (user_id, task, created) VALUES (?, ?, ?)",
              (user_id, ai_response, datetime.now().isoformat()))
    conn.commit()
    conn.close()
    
    return jsonify({
        "success": True,
        "response": ai_response,
        "task_added": True
    })

@app.route('/api/code', methods=['POST'])
def api_code():
    """Code Generator API"""
    data = request.json
    request_text = data.get('request', 'Make a calculator')
    language = data.get('lang', 'html')
    
    ai_response = get_ai_response(f"{request_text} in {language}", "code")
    
    return jsonify({
        "success": True,
        "code": ai_response,
        "language": language
    })

@app.route('/api/content', methods=['POST'])
def api_content():
    """Content Ideas API"""
    data = request.json
    niche = data.get('niche', 'coding motivation')
    
    ai_response = get_ai_response(f"{niche} niche content", "content")
    
    return jsonify({
        "success": True,
        "idea": ai_response,
        "platform": "Instagram Reels"
    })

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    """Get user's tasks"""
    user_id = request.args.get('user_id', 1, type=int)
    
    conn = sqlite3.connect('truth_mirror.db')
    c = conn.cursor()
    c.execute("SELECT task, completed FROM tasks WHERE user_id=? ORDER BY id DESC LIMIT 10", (user_id,))
    tasks = c.fetchall()
    conn.close()
    
    return jsonify({
        "success": True,
        "tasks": [{"task": t[0], "done": bool(t[1])} for t in tasks]
    })

@app.route('/api/test', methods=['GET'])
def test_api():
    """Test API"""
    return jsonify({
        "status": "Running",
        "message": "Truth Mirror AI is working!",
        "apis": [
            "POST /api/truth - Get brutal truth",
            "POST /api/code - Get code",
            "POST /api/content - Get content ideas",
            "GET /api/tasks?user_id=1 - Get tasks"
        ]
    })

# ---------- WEB INTERFACE ----------
@app.route('/')
def home():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Truth Mirror AI</title>
        <style>
            body { font-family: Arial; padding: 20px; background: #f0f0f0; }
            .container { max-width: 600px; margin: auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }
            input, textarea, button { width: 100%; padding: 12px; margin: 10px 0; border: 1px solid #ddd; border-radius: 5px; }
            button { background: #007bff; color: white; border: none; cursor: pointer; font-size: 16px; }
            button:hover { background: #0056b3; }
            .result { background: #e9ecef; padding: 15px; border-radius: 5px; margin-top: 20px; white-space: pre-wrap; }
            .api-box { background: #f8f9fa; padding: 15px; border-left: 4px solid #007bff; margin: 20px 0; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🤖 Truth Mirror AI</h1>
            <p><i>No fake motivation, only real work</i></p>
            
            <div>
                <h3>🪞 Truth Check</h3>
                <textarea id="truthInput" placeholder="Apna excuse likho... 'kal karta hu'"></textarea>
                <button onclick="getTruth()">Mirror Dikhao</button>
                <div class="result" id="truthResult"></div>
            </div>
            
            <div>
                <h3>💻 Code Generator</h3>
                <input type="text" id="codeInput" placeholder="Kya code chahiye? (calculator, website, etc)">
                <button onclick="getCode()">Code Lo</button>
                <div class="result" id="codeResult"></div>
            </div>
            
            <div>
                <h3>🎬 Content Ideas</h3>
                <input type="text" id="contentInput" placeholder="Apna niche (coding, motivation, etc)">
                <button onclick="getContent()">Idea Lo</button>
                <div class="result" id="contentResult"></div>
            </div>
            
            <div class="api-box">
                <h3>📱 Android App APIs</h3>
                <p><strong>Base URL:</strong> <span id="baseUrl"></span></p>
                <code>
                    POST /api/truth - {"text": "excuse", "user_id": 1}<br>
                    POST /api/code - {"request": "calculator", "lang": "html"}<br>
                    POST /api/content - {"niche": "coding"}<br>
                    GET /api/tasks?user_id=1
                </code>
                <button onclick="copyAPIs()" style="width: auto;">Copy APIs</button>
            </div>
        </div>
        
        <script>
            const BASE_URL = window.location.origin;
            document.getElementById('baseUrl').textContent = BASE_URL;
            
            async function getTruth() {
                const text = document.getElementById('truthInput').value;
                if (!text) return alert('Kuch to likho!');
                
                const response = await fetch(BASE_URL + '/api/truth', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({text: text, user_id: 1})
                });
                
                const data = await response.json();
                document.getElementById('truthResult').textContent = data.response;
            }
            
            async function getCode() {
                const request = document.getElementById('codeInput').value;
                if (!request) return alert('Kya banana hai?');
                
                const response = await fetch(BASE_URL + '/api/code', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({request: request, lang: 'html'})
                });
                
                const data = await response.json();
                document.getElementById('codeResult').textContent = data.code;
            }
            
            async function getContent() {
                const niche = document.getElementById('contentInput').value;
                
                const response = await fetch(BASE_URL + '/api/content', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({niche: niche || 'motivation'})
                });
                
                const data = await response.json();
                document.getElementById('contentResult').textContent = data.idea;
            }
            
            function copyAPIs() {
                const apis = document.querySelector('code').innerText;
                navigator.clipboard.writeText(apis);
                alert('APIs copied to clipboard!');
            }
            
            // Test API on load
            fetch(BASE_URL + '/api/test').then(r => r.json()).then(data => {
                console.log('API Status:', data.status);
            });
        </script>
    </body>
    </html>
    '''

# ---------- RUN ----------
if __name__ == '__main__':
    print("""
    🚀 Truth Mirror AI Started!
    
    🔗 Web Interface: http://localhost:5000
    📱 Android APIs Ready
    🤖 OpenAI Integrated
    
    📌 APIs:
    - POST /api/truth      -> Get brutal truth
    - POST /api/code       -> Generate code
    - POST /api/content    -> Content ideas
    - GET  /api/tasks      -> User tasks
    
    ⚠️  Don't forget to add your OpenAI API key!
    """)
    
    # Get OpenAI key from environment or use default
    if openai.api_key.startswith("sk-xxx"):
        print("\n❌ WARNING: OpenAI API key not set!")
        print("Get one from: https://platform.openai.com/api-keys")
        print("Then change line: openai.api_key = 'sk-...your-key...'")
    
    app.run(host='0.0.0.0', port=5000, debug=True)