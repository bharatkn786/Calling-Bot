import os
import threading
import time
from fastapi import FastAPI, Request, Response, WebSocket
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from stream_handler_simple import twilio_stream_websocket
from twilio.rest import Client
from dotenv import load_dotenv


import asyncio
from twilio.twiml.voice_response import VoiceResponse, Gather
from config import twilio_client, state_manager

# Preload RAG system in a separate thread to avoid blocking server startup
def preload_modules():
    start_time = time.time()
    print("🔥 Preloading RAG system to reduce cold start times...")
    # Import the modules but don't modify their behavior
    import simple_rag
    print(f"✅ Simple RAG system preloaded in {time.time() - start_time:.2f} seconds")

# Start preloading in background
threading.Thread(target=preload_modules, daemon=True).start()

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# Load Twilio credentials from .env
load_dotenv()
account_sid = os.getenv("twilio_sid")
auth_token = os.getenv("twilio_token")
from_number = os.getenv("twilio_from_number")  # set in .env


@app.get("/", response_class=HTMLResponse)
async def serve_home(request: Request):
    """Serve home page"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/start-call")
async def start_call(request: Request):
    """Handle form + trigger Twilio call in one request"""
    form = await request.form()
    name = form.get("name")
    phone = form.get("phone")
    from_number = "+18669662817"  # Must be string with +
    print("📞 Received name:", name, "Phone:", phone)

    client = Client(account_sid, auth_token)

    try:
        call = client.calls.create(
            to=phone,
            from_=from_number,
            url="https://kelly-newer-freight-simon.trycloudflare.com/twiml"
        )
        print("📞 Call initiated. SID:", call.sid)

        return templates.TemplateResponse("index.html", {
            "request": request,
            "called_name": name,
            "called_number": phone,
            "error_message": None
        })

    except Exception as e:
        print(f"❌ Error making call: {e}")
        return templates.TemplateResponse("index.html", {
            "request": request,
            "called_name": None,
            "called_number": None,
            "error_message": "❌ Failed to initiate call. Please try again."
        })


@app.post("/twiml", response_class=Response)
async def generate_twiml():
    """Generate TwiML for incoming calls"""
    stream_url = "wss://kelly-newer-freight-simon.trycloudflare.com/twilio-stream"

    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Say voice="alice">Hi! This is an AI agent from Chitkara University. How may I help you?</Say>
  <Start>
    <Stream url="{stream_url}" />
  </Start>
  <Pause length="3600"/>
</Response>"""

    return Response(content=twiml, media_type="application/xml")




@app.post("/speech-complete/{call_sid}")
async def speech_complete(call_sid: str, request: Request):
    """Webhook endpoint called by Twilio when TTS speech is complete"""
    print(f"📣 Speech complete webhook received for call {call_sid}")

    if not state_manager.is_call_active(call_sid):
        print(f"⚠️ Call {call_sid} no longer active, ignoring webhook")
        return twilio_response()

    # Small pause to ensure speech is completely finished
    await asyncio.sleep(1)
    
    # Check if the call should be ended
    should_hangup = state_manager.should_hangup_after_speech(call_sid)
    if should_hangup:
        print(f"👋 Ending call {call_sid} after speech completion")
        
        try:
            twilio_client.calls(call_sid).update(status='completed')
        except Exception as e:
            print(f"❌ Failed to end call: {e}")
        state_manager.end_call(call_sid)
    else:
        # Update state to WAITING_INPUT so that new user input can be accepted.
        state_manager.update_call_state(call_sid, 'WAITING_INPUT',
                                        input_start_time=asyncio.get_event_loop().time())
        print(f"🎤 Now WAITING_INPUT for call {call_sid} (webhook triggered)")
        return twilio_response(gather=True)
    return Response(content="Webhook processed", media_type="text/plain")

def twilio_response(gather=False):
    """Generate a TwiML response for Twilio callbacks"""
    response = VoiceResponse()
    if gather:
        gather_instance = Gather(input='speech', action='/transcribe', method='POST',
                                 speechTimeout='auto', language='en-US', enhanced=True)
        gather_instance.say("", voice="alice")
        response.append(gather_instance)
        # Fallback pause to keep call alive in case of timeout
        response.pause(length=3600)
    return Response(content=str(response), media_type="application/xml")

@app.websocket("/twilio-stream")
async def twilio_websocket(websocket: WebSocket):
    # Ensure FastAPI provides a WebSocket instance by annotating the param.
    return await twilio_stream_websocket(websocket)


if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Chitkara University AI Voice Assistant Server...")
    print("📞 Server ready to handle new calls!")
    print("⚡ RAG system will preload in the background")
    uvicorn.run(app, host="0.0.0.0", port=8000)
