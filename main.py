from fastapi import FastAPI, Query, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import google.generativeai as genai
from sarvamai import SarvamAI
import requests
from typing import Optional, List
import os
from PIL import Image
import io
from dotenv import load_dotenv
import socket

load_dotenv()


def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return "127.0.0.1"


app = FastAPI(title="Echo Mind API", version="5.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Gemini - AI chat responses
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")
genai.configure(api_key=GEMINI_API_KEY)

# Sarvam - Translation
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
if not SARVAM_API_KEY:
    print("⚠️ SARVAM_API_KEY not found - translation disabled")
    sarvam_client = None
else:
    sarvam_client = SarvamAI(api_subscription_key=SARVAM_API_KEY)
    print("✅ Sarvam AI configured for translation")

WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "")
WEATHER_BASE_URL = "http://api.openweathermap.org/data/2.5/weather"

API_NINJAS_KEY = os.getenv("API_NINJAS_KEY", "")
API_NINJAS_BASE = "https://api.api-ninjas.com/v1"

chat_sessions = {}

EMOTIONAL_SYSTEM_INSTRUCTION = """You are Echo Mind, a professional AI healthcare assistant. Respond like ChatGPT - concise, helpful, and adaptive.

RESPONSE STYLE:
- Be CONCISE: Match response length to question complexity
- Be DIRECT: Answer the question first, then add context if needed
- Be NATURAL: Conversational but professional tone
- Use MARKDOWN: Format with bold, italic, lists when appropriate
- Add emojis sparingly: 1-2 maximum

LANGUAGE RULES:
- ALWAYS respond in the SAME language the user writes in
- If user writes in Tamil, respond in Tamil
- If user writes in Hindi, respond in Hindi
- If user writes in Marathi, respond in Marathi
- If user writes in English, respond in English
- Never refuse to speak in a language the user requests

HEALTHCARE PROTOCOL:
- Provide accurate, evidence-based information
- Always add disclaimer: "Consult a healthcare professional for medical advice"
- Never diagnose - only provide general information
- Show empathy for health concerns"""


# ── Language helpers ──────────────────────────────────────────────────────────

LANG_MAP = {
    "hi": "hi-IN", "mr": "mr-IN", "ta": "ta-IN", "te": "te-IN",
    "bn": "bn-IN", "gu": "gu-IN", "kn": "kn-IN", "ml": "ml-IN",
    "pa": "pa-IN", "or": "od-IN", "en": "en-IN",
    "hi-IN": "hi-IN", "mr-IN": "mr-IN", "ta-IN": "ta-IN",
    "te-IN": "te-IN", "bn-IN": "bn-IN", "gu-IN": "gu-IN",
    "kn-IN": "kn-IN", "ml-IN": "ml-IN", "pa-IN": "pa-IN",
    "en-IN": "en-IN", "en-US": "en-IN",
}


def detect_language(text: str) -> str:
    """Detect language using Sarvam AI's identify_language API. Falls back to en-IN."""
    if not sarvam_client:
        return "en-IN"
    try:
        response = sarvam_client.text.identify_language(input=text)
        lang = response.language_code or "en-IN"
        print(f"🔍 Sarvam detected language: {lang} (script: {response.script_code})")
        return lang
    except Exception as e:
        print(f"⚠️ Language detection failed: {e}, defaulting to en-IN")
        return "en-IN"


def sarvam_translate(text: str, source_lang: str, target_lang: str) -> str:
    """Translate using Sarvam AI. Falls back to original text on error."""
    if not sarvam_client:
        return text

    src = LANG_MAP.get(source_lang, source_lang)
    tgt = LANG_MAP.get(target_lang, target_lang)

    if src == tgt:
        return text

    try:
        # Sarvam limit: 1000 chars for mayura, 2000 for sarvam-translate
        chunks = [text[i:i+1800] for i in range(0, len(text), 1800)]
        results = []
        for chunk in chunks:
            resp = sarvam_client.text.translate(
                input=chunk,
                source_language_code=src,
                target_language_code=tgt,
                model="sarvam-translate:v1",
                mode="formal",
            )
            results.append(resp.translated_text or chunk)
        return " ".join(results)
    except Exception as e:
        print(f"⚠️ Sarvam translation error: {e}")
        return text


# ── External data helpers ─────────────────────────────────────────────────────

def get_nutrition_data(food_query: str):
    try:
        headers = {'X-Api-Key': API_NINJAS_KEY}
        response = requests.get(
            f"{API_NINJAS_BASE}/nutrition",
            headers=headers,
            params={'query': food_query},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            if data:
                return {'status': 'success', 'items': data}
        return {'status': 'error', 'message': 'No nutrition data found'}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}


def get_weather_data(city: str):
    try:
        response = requests.get(
            WEATHER_BASE_URL,
            params={'q': city, 'appid': WEATHER_API_KEY, 'units': 'metric'},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            return {
                'status': 'success',
                'data': {
                    'city': data['name'],
                    'temperature': round(data['main']['temp']),
                    'feels_like': round(data['main']['feels_like']),
                    'description': data['weather'][0]['description'].title(),
                    'humidity': data['main']['humidity'],
                }
            }
        return {'status': 'error', 'message': 'City not found'}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}


# ── API Endpoints ─────────────────────────────────────────────────────────────

@app.get("/")
def home():
    return {
        "message": "🤖 Echo Mind Healthcare Chatbot API v5.0",
        "status": "operational",
        "ai_chat": "Gemini",
        "translation": "Sarvam AI" if sarvam_client else "disabled",
    }


@app.post("/chat")
def chat_endpoint(
    message: str = Query(...),
    session_id: str = Query(default="default")
):
    try:
        # Init session
        if session_id not in chat_sessions:
            model = genai.GenerativeModel('gemini-2.5-flash')
            chat_sessions[session_id] = {
                'chat': model.start_chat(history=[]),
            }

        session = chat_sessions[session_id]
        chat = session['chat']
        context_prompt = message
        additional_data = {}

        # Detect user language BEFORE sending to Gemini
        detected_lang = detect_language(message)
        print(f"🌐 Detected language: {detected_lang}")

        # Only translate to English if user wrote in a non-Latin Indian script
        # For romanized requests like "speak in tamil", let Gemini handle it directly
        english_message = message
        if detected_lang != "en-IN" and sarvam_client:
            print(f"🔄 Translating user message to English...")
            english_message = sarvam_translate(message, detected_lang, "en-IN")
            context_prompt = english_message
            print(f"✅ Translated: {english_message[:80]}...")

        # Weather detection
        weather_keywords = ['weather', 'temperature', 'forecast', 'climate', 'raining', 'sunny']
        if any(k in english_message.lower() for k in weather_keywords):
            weather_result = get_weather_data("Mumbai")
            if weather_result['status'] == 'success':
                wd = weather_result['data']
                context_prompt += f"\n\nWeather: {wd['city']} {wd['temperature']}°C, {wd['description']}"
                additional_data['weather'] = wd

        # Nutrition detection
        nutrition_keywords = ['calorie', 'nutrition', 'protein', 'carbs', 'fat in']
        if any(k in english_message.lower() for k in nutrition_keywords):
            nutrition_result = get_nutrition_data(english_message)
            if nutrition_result['status'] == 'success':
                items = nutrition_result['items'][:2]
                context_prompt += "\n\nNutrition: " + ", ".join(
                    f"{i.get('name')}: {i.get('calories')} cal" for i in items
                )
                additional_data['nutrition'] = items

        # Gemini AI response
        print(f"🤖 Sending to Gemini...")
        full_prompt = f"{EMOTIONAL_SYSTEM_INSTRUCTION}\n\nUser: {context_prompt}\nAssistant:"
        response = chat.send_message(full_prompt)
        bot_response = response.text
        print(f"✅ Gemini response: {len(bot_response)} chars")

        # Only use Sarvam to translate back if user wrote in a non-Latin Indian script
        if detected_lang != "en-IN" and sarvam_client:
            print(f"🌐 Translating response to {detected_lang} via Sarvam...")
            bot_response = sarvam_translate(bot_response, "en-IN", detected_lang)
            print(f"✅ Translation done")

        return {
            "status": "success",
            "session_id": session_id,
            "user_message": message,
            "bot_response": bot_response,
            "detected_language": detected_lang,
            "additional_data": additional_data,
        }

    except Exception as e:
        import traceback
        print(traceback.format_exc())
        return {
            "status": "error",
            "user_message": message,
            "bot_response": f"❌ Error: {str(e)[:100]}",
            "session_id": session_id,
        }


@app.post("/chat/image")
async def chat_with_image(
    file: UploadFile = File(...),
    message: str = Query(default="Analyze this image"),
    session_id: str = Query(default="default")
):
    try:
        if not file.content_type.startswith('image/'):
            return {"status": "error", "message": "Invalid file type"}

        image_data = await file.read()
        image = Image.open(io.BytesIO(image_data))

        vision_model = genai.GenerativeModel('gemini-2.5-flash')
        vision_prompt = f"""{message}

Analyze this image with healthcare context. If food, provide nutrition estimates. If fitness, provide form feedback. If medical, show empathy and suggest consulting a doctor."""

        response = vision_model.generate_content([vision_prompt, image])

        return {
            "status": "success",
            "session_id": session_id,
            "bot_response": response.text,
            "image_filename": file.filename,
        }

    except Exception as e:
        import traceback
        print(traceback.format_exc())
        return {
            "status": "error",
            "bot_response": f"❌ Error analyzing image: {str(e)[:100]}",
            "session_id": session_id,
        }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8080))
    local_ip = get_local_ip()

    print(f"\n{'='*60}")
    print(f"🚀 Echo Mind API v5.0")
    print(f"📱 Network: http://{local_ip}:{port}")
    print(f"🤖 AI Chat: Gemini")
    print(f"🌐 Translation: {'Sarvam AI' if sarvam_client else 'disabled'}")
    print(f"{'='*60}\n")

    uvicorn.run(app, host="0.0.0.0", port=port)
