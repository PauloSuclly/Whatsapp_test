import os
import requests
from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from dotenv import load_dotenv

from google.adk.sessions import DatabaseSessionService
from google.adk.runners import Runner
from google.genai.types import Content, Part

from agent import agent

load_dotenv()

app = FastAPI()

WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
DATABASE_URL = os.getenv("DATABASE_URL")

# 🔥 Session persistente en Neon
session_service = DatabaseSessionService(
    db_url=DATABASE_URL
)

# 🔥 Runner SIN memory
runner = Runner(
    agent=agent,
    app_name="whatsapp_bot",
    session_service=session_service
)

# 🔁 Verificación webhook
@app.get("/webhook")
async def verify(request: Request):
    params = request.query_params

    if params.get("hub.verify_token") == VERIFY_TOKEN:
        challenge = params.get("hub.challenge")
        return PlainTextResponse(content=challenge, status_code=200)

    return PlainTextResponse(content="Error", status_code=403)

# 📩 Recibir mensajes
@app.post("/webhook")
async def receive_message(request: Request):
    data = await request.json()

    try:
        value = data["entry"][0]["changes"][0]["value"]

        # 🔥 SOLO procesar si hay mensajes
        if "messages" not in value:
            return {"status": "ignore"}

        message = value["messages"][0]
        phone = message["from"]
        text = message["text"]["body"]

        print(f"{phone}: {text}")

        # 🔥 IMPORTANTE
        user_id = phone
        session_id = phone  # ← clave de todo

        response_text = ""

        session = await session_service.get_session(
            app_name="whatsapp_bot",
            user_id=user_id,
            session_id=session_id
        )

        if session is None:
            session = await session_service.create_session(
                app_name="whatsapp_bot",
                user_id=user_id,
                session_id=session_id
            )

        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message = Content(
                role="user",
                parts=[Part(text=text)]
            )
        ):
            if event.is_final_response():
                response_text = event.content.parts[0].text

        send_message(phone, response_text)

    except Exception as e:
        print("Error:", e)

    return {"status": "ok"}

# 📤 Enviar mensaje
def send_message(to, text):
    url = f"https://graph.facebook.com/v19.0/{PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }

    data = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text}
    }

    response = requests.post(url, headers=headers, json=data)

    print("STATUS:", response.status_code)
    print("RESPONSE:", response.text)