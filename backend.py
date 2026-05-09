from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from gtts import gTTS
import speech_recognition as sr
import json
import os
import uuid
from datetime import datetime
import tempfile

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

CONVERSATION_FILE = "conversation_logs.json"

def load_conversations():
    if os.path.exists(CONVERSATION_FILE):
        with open(CONVERSATION_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_conversation(user_msg, bot_msg):
    conversations = load_conversations()
    conversations.append({
        "timestamp": datetime.now().isoformat(),
        "user": user_msg,
        "bot": bot_msg
    })
    with open(CONVERSATION_FILE, 'w', encoding='utf-8') as f:
        json.dump(conversations, f, ensure_ascii=False, indent=2)
    return conversations


def generate_response(user_text):
    user_text = user_text.lower()
    
    
    if any(word in user_text for word in ["namaste", "hello", "హలో", "नमस्ते"]):
        return "Namaste! Mee peru cheppandi. आप अपना नाम बताइए।"
    
    
    elif any(word in user_text for word in ["peru", "naam", "name", "राजू", "రాజు", "मैं"]):
        
        return "Namaste ji! Aapko kaise help chahiye? मैं आपकी कैसे मदद कर सकता हूँ?"
    
    
    elif any(word in user_text for word in ["demo", "డెమో", "डेमो", "kavali", "चाहिए"]):
        return "Sure! Meeku demo schedule chestanu. कब के लिए डेमो चाहिए?"
    
   
    elif any(word in user_text for word in ["help", "సహాయం", "मदद"]):
        return "Main aapki madad kar sakta hoon. मैं आपकी मदद कर सकता हूँ - demo schedule karna, information dena, ya koi aur kaam?"
    
    elif any(word in user_text for word in ["software", "సాఫ్ట్వేర్", "सॉफ्टवेयर", "product", "ప్రోడక్ట్"]):
        return "Haan, humare paas bahut saare software solutions hain. कौन सा software demo chahiye aapko?"
    
    
    elif any(word in user_text for word in ["kal", "tomorrow", "రేపు", "आज", "today", "నేడు"]):
        return "Theek hai! Main aapko calendar invite bhejunga. आपको email ya phone par notification milega?"
    
    elif any(word in user_text for word in ["price", "cost", "kitna", "dinalu", "కావాలి", "ప్రైస్"]):
        return "Pricing ke liye humara sales team aapse contact karega. क्या मैं aapka phone number le sakta hoon?"
    
    
    elif any(word in user_text for word in ["thank", "thanks", "ధన్యవాదాలు", "शुक्रिया"]):
        return "Aapka dhanyavaad! Koi aur help chahiye? मुझसे फिर से बात करने के लिए धन्यवाद!"
    
    
    elif any(word in user_text for word in ["bye", "exit", "बाय", "వీడ్కోలు", "goodbye"]):
        return "Namaste! Phir milenge. మళ్ళీ కలుద్దాం!"
    
    
    else:
        return "Mujhe samajh nahi aaya. क्या आप दोबारा कह सकते हैं? Meeku em kavali?"

@app.get("/")
async def serve_frontend():
    return FileResponse("static/index.html")

@app.post("/stt")
async def speech_to_text(audio: UploadFile = File(...)):
    try:
        
        temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        content = await audio.read()
        temp_audio.write(content)
        temp_audio.close()
        
        
        recognizer = sr.Recognizer()
        with sr.AudioFile(temp_audio.name) as source:
            audio_data = recognizer.record(source)
            
        try:
           
            text = recognizer.recognize_google(audio_data, language="hi-IN")
        except:
            try:
                text = recognizer.recognize_google(audio_data, language="te-IN")
            except:
                try:
                    text = recognizer.recognize_google(audio_data, language="en-IN")
                except:
                    text = ""
        
        os.unlink(temp_audio.name)  
        
        if text:
            return JSONResponse({"text": text})
        else:
            return JSONResponse({"text": "", "error": "Could not understand audio"}, status_code=400)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat_endpoint(user_text: dict):
    user_message = user_text.get("text", "")
    
    bot_response = generate_response(user_message)
    
   
    save_conversation(user_message, bot_response)
    
    return JSONResponse({
        "user": user_message,
        "bot": bot_response
    })

@app.post("/tts")
async def text_to_speech(text_data: dict):
    try:
        text = text_data.get("text", "")
        
       
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
        
        
        tts = gTTS(text=text, lang="hi", slow=False)
        tts.save(temp_file.name)
        
        return FileResponse(
            temp_file.name,
            media_type="audio/mpeg",
            headers={"Content-Disposition": "attachment; filename=response.mp3"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/logs")
async def get_logs():
    conversations = load_conversations()
    return JSONResponse(conversations)

@app.get("/download_logs")
async def download_logs():
    conversations = load_conversations()
    
    
    log_text = "Conversation Logs\n" + "="*50 + "\n"
    for conv in conversations:
        log_text += f"[{conv['timestamp']}]\n"
        log_text += f"User: {conv['user']}\n"
        log_text += f"Bot: {conv['bot']}\n"
        log_text += "-"*50 + "\n"
    
    
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".txt", mode='w', encoding='utf-8')
    temp_file.write(log_text)
    temp_file.close()
    
    return FileResponse(
        temp_file.name,
        media_type="text/plain",
        headers={"Content-Disposition": "attachment; filename=conversation_logs.txt"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)