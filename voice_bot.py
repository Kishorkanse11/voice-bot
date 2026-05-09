from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import json
import os
from datetime import datetime
import uvicorn
import tempfile

app = FastAPI()

# Store conversation logs
CONVERSATION_FILE = "conversation_logs.json"

def load_conversations():
    """Safe load conversations from JSON file"""
    if not os.path.exists(CONVERSATION_FILE):
        # Create empty file if it doesn't exist
        with open(CONVERSATION_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f)
        return []
    
    try:
        with open(CONVERSATION_FILE, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if not content:  # Empty file
                return []
            return json.loads(content)
    except json.JSONDecodeError:
        # If file is corrupted, start fresh
        return []
    except Exception as e:
        print(f"Error loading conversations: {e}")
        return []

def save_conversation(user_msg, bot_msg):
    """Save conversation safely"""
    try:
        conversations = load_conversations()
        conversations.append({
            "timestamp": datetime.now().isoformat(),
            "user": user_msg,
            "bot": bot_msg
        })
        with open(CONVERSATION_FILE, 'w', encoding='utf-8') as f:
            json.dump(conversations, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error saving conversation: {e}")

def generate_response(user_text):
    """Generate bot response based on user input"""
    user_text = user_text.lower()
    
    # Greetings
    if any(word in user_text for word in ["namaste", "hello", "హలో", "नमस्ते", "hi", "hey", "namaskar"]):
        return "Namaste! Aapka swagat hai. Main aapki kaise madad kar sakta hoon? आप कैसे हैं?"
    
    # Name
    elif any(word in user_text for word in ["mera naam", "my name", "peru", "naam", "i am", "i'm"]):
        return "Namaste ji! Aapko dekhkar achha laga. Aapko kis cheez mein help chahiye? मैं आपकी कैसे मदद कर सकता हूँ?"
    
    # Demo request
    elif any(word in user_text for word in ["demo", "డెమో", "डेमो", "kavali", "चाहिए", "want demo", "need demo"]):
        return "Sure! Main aapke liye demo schedule kar deta hoon. Aapko kab chahiye demo? कब के लिए डेमो बुक करूं?"
    
    # Help
    elif any(word in user_text for word in ["help", "సహాయం", "मदद", "assist", "support"]):
        return "Main help kar sakta hoon. Aapko kya chahiye? Demo, information, ya kuch aur? मैं आपकी मदद के लिए तैयार हूँ!"
    
    # Software related
    elif any(word in user_text for word in ["software", "సాఫ్ట్వేర్", "सॉफ्टवेयर", "product", "application"]):
        return "Haan, humare paas bahut saare software solutions hain. Aapko kaunsa product chahiye? कौन सा सॉफ्टवेयर डेमो चाहिए?"
    
    # Schedule/Time
    elif any(word in user_text for word in ["kal", "tomorrow", "రేపు", "आज", "today", "నేడు", "schedule"]):
        return "Theek hai! Main aapko calendar invite bhejunga. Aapko email ya phone par notification milega? आपको कैसे याद दिलाऊं?"
    
    # Price/Cost
    elif any(word in user_text for word in ["price", "cost", "kitna", "dinar", "కావాలి", "ప్రైస్", "rate"]):
        return "Pricing ke liye humara sales team aapse contact karega. Kya main aapka phone number le sakta hoon? कृपया अपना नंबर दें!"
    
    # Thank you
    elif any(word in user_text for word in ["thank", "thanks", "ధన్యవాదాలు", "शुक्रिया", "dhanyavaad", "thankyou"]):
        return "Aapka dhanyavaad! Kya main aur kuch help kar sakta hoon? क्या मैं और कुछ मदद कर सकता हूँ?"
    
    # Bye/Exit
    elif any(word in user_text for word in ["bye", "exit", "बाय", "వీడ్కోలు", "goodbye", "alvida", "see you", "tata"]):
        return "Namaste! Phir milenge. Have a great day! आपका दिन शुभ हो!"
    
    # Default response
    else:
        return "Mujhe samajh nahi aaya. Kya aap dobara keh sakte hain? Meeku em kavali? कृपया धीरे-धीरे बोलें!"

@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Hindi+Telugu Voice Bot | Interactive Assistant</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            text-align: center;
        }
        .header h1 { font-size: 1.8rem; margin-bottom: 5px; }
        .header p { opacity: 0.9; font-size: 0.9rem; }
        .language-badge {
            display: inline-block;
            background: rgba(255,255,255,0.2);
            padding: 5px 12px;
            border-radius: 20px;
            margin-top: 10px;
            font-size: 0.8rem;
        }
        .chat-container {
            height: 400px;
            overflow-y: auto;
            padding: 20px;
            background: #f5f5f5;
        }
        .message {
            margin-bottom: 15px;
            display: flex;
            animation: slideIn 0.3s ease;
        }
        @keyframes slideIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .user-message { justify-content: flex-end; }
        .bot-message { justify-content: flex-start; }
        .message-bubble {
            max-width: 70%;
            padding: 10px 15px;
            border-radius: 18px;
            word-wrap: break-word;
        }
        .user-message .message-bubble {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-bottom-right-radius: 4px;
        }
        .bot-message .message-bubble {
            background: white;
            color: #333;
            border-bottom-left-radius: 4px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .timestamp {
            font-size: 0.7rem;
            margin-top: 5px;
            opacity: 0.7;
        }
        .input-area {
            padding: 20px;
            background: white;
            border-top: 1px solid #e0e0e0;
        }
        .record-button {
            width: 100%;
            padding: 15px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 50px;
            font-size: 1.1rem;
            cursor: pointer;
            transition: transform 0.2s;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
        }
        .record-button:hover { transform: translateY(-2px); }
        .record-button.recording {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            animation: pulse 1.5s infinite;
        }
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.05); }
            100% { transform: scale(1); }
        }
        .transcript-container {
            margin-top: 15px;
            padding: 10px;
            background: #f5f5f5;
            border-radius: 10px;
        }
        .transcript-label {
            font-size: 0.8rem;
            color: #666;
            margin-bottom: 5px;
        }
        .transcript-text {
            font-size: 0.9rem;
            color: #333;
            word-wrap: break-word;
        }
        .controls {
            display: flex;
            gap: 10px;
            margin-top: 15px;
        }
        .control-btn {
            flex: 1;
            padding: 10px;
            background: #f0f0f0;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            transition: background 0.2s;
            font-size: 0.9rem;
        }
        .control-btn:hover { background: #e0e0e0; }
        .status {
            margin-top: 10px;
            text-align: center;
            font-size: 0.8rem;
            color: #666;
        }
        @media (max-width: 600px) {
            .message-bubble { max-width: 85%; }
            .header h1 { font-size: 1.4rem; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎙️ Hindi+Telugu Voice Bot</h1>
            <p>बोलें हिंदी | మాట్లాడండి తెలుగు</p>
            <div class="language-badge">🇮🇳 Mix Hindi + Telugu naturally</div>
        </div>
        <div class="chat-container" id="chatContainer">
            <div class="message bot-message">
                <div class="message-bubble">
                    Namaste! Main aapki madad ke liye hoon. 🎤<br>
                    <small>Mic button दबाएं और Hindi/Telugu में बोलें</small>
                </div>
            </div>
        </div>
        <div class="input-area">
            <button class="record-button" id="recordBtn">🎤 Start Recording</button>
            <div class="transcript-container">
                <div class="transcript-label">📝 Live Transcript:</div>
                <div class="transcript-text" id="transcriptText">Press microphone and speak...</div>
            </div>
            <div class="controls">
                <button class="control-btn" id="clearChatBtn">🗑️ Clear Chat</button>
                <button class="control-btn" id="downloadLogsBtn">📥 Download Logs</button>
            </div>
            <div class="status" id="status">✅ Ready | Speak in Hindi or Telugu</div>
        </div>
    </div>

    <script>
        let recognition = null;
        let isRecording = false;
        
        const recordBtn = document.getElementById('recordBtn');
        const transcriptText = document.getElementById('transcriptText');
        const chatContainer = document.getElementById('chatContainer');
        const statusDiv = document.getElementById('status');
        
        // Check for Web Speech API support
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        
        if (!SpeechRecognition) {
            statusDiv.innerHTML = '❌ Speech recognition not supported. Please use Chrome browser.';
            recordBtn.disabled = true;
        } else {
            recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = false;
            recognition.lang = 'hi-IN'; // Hindi with Telugu support
            
            recognition.onstart = () => {
                isRecording = true;
                recordBtn.innerHTML = '⏹️ Stop Recording';
                recordBtn.classList.add('recording');
                transcriptText.textContent = "Listening... speak now 🎤";
                statusDiv.innerHTML = '🔴 Recording... speak in Hindi or Telugu';
            };
            
            recognition.onend = () => {
                isRecording = false;
                recordBtn.innerHTML = '🎤 Start Recording';
                recordBtn.classList.remove('recording');
                if (transcriptText.textContent === "Listening... speak now 🎤") {
                    transcriptText.textContent = "No speech detected. Try again.";
                }
                statusDiv.innerHTML = '✅ Ready';
            };
            
            recognition.onresult = async (event) => {
                const transcript = event.results[0][0].transcript;
                transcriptText.textContent = transcript;
                statusDiv.innerHTML = '🔄 Getting response...';
                addMessage(transcript, true);
                await getBotResponse(transcript);
            };
            
            recognition.onerror = (event) => {
                console.error('Recognition error:', event.error);
                let errorMsg = '❌ Error: ';
                if (event.error === 'no-speech') errorMsg += 'No speech detected. Please try again.';
                else if (event.error === 'audio-capture') errorMsg += 'Microphone not found. Please check your mic.';
                else if (event.error === 'not-allowed') errorMsg += 'Microphone permission denied. Please allow mic access.';
                else errorMsg += event.error;
                statusDiv.innerHTML = errorMsg;
                if (isRecording) recognition.stop();
            };
        }
        
        function addMessage(text, isUser) {
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
            const bubble = document.createElement('div');
            bubble.className = 'message-bubble';
            bubble.innerHTML = `${text}<div class="timestamp">${new Date().toLocaleTimeString()}</div>`;
            messageDiv.appendChild(bubble);
            chatContainer.appendChild(messageDiv);
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }
        
        function speak(text) {
            if ('speechSynthesis' in window) {
                window.speechSynthesis.cancel(); // Stop any ongoing speech
                const utterance = new SpeechSynthesisUtterance(text);
                utterance.lang = 'hi-IN';
                utterance.rate = 0.9;
                utterance.pitch = 1;
                
                // Try to get Hindi voice if available
                const voices = window.speechSynthesis.getVoices();
                const hindiVoice = voices.find(voice => voice.lang.includes('hi'));
                if (hindiVoice) utterance.voice = hindiVoice;
                
                window.speechSynthesis.speak(utterance);
            }
        }
        
        async function getBotResponse(userText) {
            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text: userText })
                });
                
                if (!response.ok) {
                    throw new Error('Server error');
                }
                
                const data = await response.json();
                addMessage(data.bot, false);
                speak(data.bot);
                statusDiv.innerHTML = '✅ Response played';
            } catch (error) {
                console.error('Error:', error);
                const fallback = "Mujhe samajh nahi aaya. Kripya dobara kahiye.";
                addMessage(fallback, false);
                speak(fallback);
                statusDiv.innerHTML = '❌ Error getting response';
            }
        }
        
        recordBtn.onclick = () => {
            if (!recognition) {
                alert("Speech recognition not supported. Please use Google Chrome.");
                return;
            }
            if (isRecording) {
                recognition.stop();
            } else {
                try {
                    recognition.start();
                } catch (error) {
                    console.error('Start error:', error);
                    statusDiv.innerHTML = '❌ Could not start recording. Please refresh.';
                }
            }
        };
        
        document.getElementById('clearChatBtn').onclick = () => {
            chatContainer.innerHTML = '';
            addMessage("Chat cleared! How can I help you? 🤖", false);
        };
        
        document.getElementById('downloadLogsBtn').onclick = async () => {
            try {
                const response = await fetch('/download_logs');
                if (!response.ok) throw new Error('Download failed');
                const blob = await response.blob();
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'conversation_logs.txt';
                a.click();
                URL.revokeObjectURL(url);
                statusDiv.innerHTML = '✅ Logs downloaded successfully!';
                setTimeout(() => {
                    if (statusDiv.innerHTML === '✅ Logs downloaded successfully!') {
                        statusDiv.innerHTML = '✅ Ready';
                    }
                }, 3000);
            } catch (error) {
                statusDiv.innerHTML = '❌ Failed to download logs';
            }
        };
        
        // Load voices when available
        if ('speechSynthesis' in window) {
            window.speechSynthesis.getVoices();
        }
        
        // Add welcome message with examples
        setTimeout(() => {
            addMessage("💡 Try saying: 'Namaste', 'Demo chahiye', 'Software kavali', or 'Help chahiye'", false);
        }, 1000);
    </script>
</body>
</html>
    """

@app.post("/chat")
async def chat_endpoint(user_text: dict):
    """Handle chat requests"""
    try:
        user_message = user_text.get("text", "")
        if not user_message:
            return JSONResponse({"error": "No text provided"}, status_code=400)
        
        bot_response = generate_response(user_message)
        save_conversation(user_message, bot_response)
        return {"user": user_message, "bot": bot_response}
    except Exception as e:
        print(f"Chat endpoint error: {e}")
        return JSONResponse({"error": str(e)}, status_code=500)

@app.get("/download_logs")
async def download_logs():
    """Download conversation logs as text file"""
    try:
        conversations = load_conversations()
        
        if not conversations:
            log_text = "No conversations yet.\n"
        else:
            log_text = "="*60 + "\n"
            log_text += "🤖 HINDI+TELUGU VOICE BOT - CONVERSATION LOGS\n"
            log_text += "="*60 + "\n\n"
            
            for i, conv in enumerate(conversations, 1):
                log_text += f"[{i}] Timestamp: {conv.get('timestamp', 'Unknown')}\n"
                log_text += f"👤 User: {conv.get('user', '')}\n"
                log_text += f"🤖 Bot: {conv.get('bot', '')}\n"
                log_text += "-"*60 + "\n\n"
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".txt", mode='w', encoding='utf-8')
        temp_file.write(log_text)
        temp_file.close()
        
        return FileResponse(
            temp_file.name,
            media_type="text/plain",
            headers={"Content-Disposition": "attachment; filename=voice_bot_conversation_logs.txt"}
        )
    except Exception as e:
        print(f"Download logs error: {e}")
        return JSONResponse({"error": str(e)}, status_code=500)

if __name__ == "__main__":
    print("\n" + "="*50)
    print("🚀 Hindi+Telugu Voice Bot Starting...")
    print("="*50)
    print("📱 Open your browser and go to: http://127.0.0.1:8000")
    print("🎤 Make sure to allow microphone access when prompted")
    print("💡 Try speaking: 'Namaste', 'Demo chahiye', 'Help me'")
    print("="*50 + "\n")
    uvicorn.run(app, host="127.0.0.1", port=8000)