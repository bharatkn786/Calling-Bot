# main.py
import base64
import asyncio
import json
import websockets
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage
from twilio.rest import Client

load_dotenv()
app = FastAPI()

# ✅ Get API Key
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
TWILIO_ACCOUNT_SID = os.getenv("twilio_sid")
TWILIO_AUTH_TOKEN = os.getenv("twilio_token")

if not GOOGLE_API_KEY:
    raise RuntimeError("❌ GOOGLE_API_KEY not found in environment variables.")

# Initialize Twilio client for sending responses
twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

# ✅ Initialize LLM with API Key
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=GOOGLE_API_KEY
)

# ✅ Modern conversation memory (no deprecation warnings)
conversation_memory = []  # Store conversation as list of messages

templates = Jinja2Templates(directory="templates")

# Global memory for session
user_name = ""
current_call_sid = None  # Store current call SID for responses
last_response_time = 0  # Prevent rapid-fire responses
current_transcript = ""  # Accumulate transcript
transcript_timer = None  # Timer for delayed processing
processed_transcripts = {}  # Global dict to track processed transcripts with timestamps
active_connections = set()  # Track active WebSocket connections
active_call_sids = set()  # Track active call SIDs to prevent duplicates

async def send_voice_response(message: str, websocket: WebSocket):
    """Send voice response back to the user during the call"""
    global current_call_sid
    try:
        if current_call_sid:
            print(f"🗣️ Attempting to speak: {message}")
            
            # Check if call is still active before attempting to update
            try:
                call_status = twilio_client.calls(current_call_sid).fetch()
                if call_status.status not in ['in-progress', 'ringing']:
                    print(f"❌ Call not active (status: {call_status.status}). AI Response: {message}")
                    return
            except Exception as e:
                print(f"❌ Could not check call status: {e}")
                return
            
            # Method: Use Twilio's REST API to redirect the call to speak
            # This interrupts the current stream and speaks the message
            twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
            <Response>
                <Say voice="alice">{message}</Say>
                <Start>
                    <Stream url="wss://victory-rare-routines-powered.trycloudflare.com/twilio-stream" />
                </Start>
                <Pause length="20"/>
            </Response>
            """
            
            # Update the call to speak the AI response
            call = twilio_client.calls(current_call_sid).update(twiml=twiml)
            print(f"✅ AI Speaking via Twilio: {message}")
            
        else:
            print(f"❌ No call SID available. AI Response: {message}")
            
    except Exception as e:
        print(f"❌ Error sending voice response: {e}")
        print(f"🗣️ AI Response (logged only): {message}")

async def process_appointment_response(user_input: str):
    """Process user response using Gemini AI with modern conversation memory"""
    global conversation_memory
    
    # Add user input to conversation memory
    conversation_memory.append(HumanMessage(content=user_input))
    
    prompt = f"""
You are an AI assistant handling appointment confirmations. A user has an appointment with Dr. Sharma on Friday at 4 PM.

The user said: "{user_input}"

Please respond naturally and appropriately. Your response should:
1. Address what the user said
2. Be conversational and helpful
3. Keep the appointment context in mind
4. Be brief (1-2 sentences max)

Generate a natural response that you would say back to the user via voice call.

If they're confirming: acknowledge and confirm the appointment
If they're declining: be understanding and polite
If they need repetition: repeat the appointment details
If they need clarification: provide clear information
If they're asking questions: answer helpfully

Respond only with the exact text you want to say to the user:
"""
    
    try:
        # Use modern LangChain approach with message history
        messages = conversation_memory[-4:] + [HumanMessage(content=prompt)]  # Keep last 4 messages for context
        response = llm.invoke(messages).content
        
        # Clean up the response - remove any extra formatting
        ai_response = response.strip().replace('"', '').replace("'", "")
        
        # Add AI response to conversation memory
        conversation_memory.append(AIMessage(content=ai_response))
        
        return ai_response
    except Exception as e:
        print(f"❌ Error processing with Gemini: {e}")
        return "I'm sorry, I didn't catch that. Could you please repeat?"

@app.get("/", response_class=HTMLResponse)
async def serve_home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/continue-stream")
async def continue_stream():
    """Webhook to continue the stream after AI response"""
    twiml_response = """<?xml version="1.0" encoding="UTF-8"?>
    <Response>
        <Start>
            <Stream url="wss://victory-rare-routines-powered.trycloudflare.com/twilio-stream" />
        </Start>
        <Pause length="20"/>
    </Response>
    """
    return PlainTextResponse(content=twiml_response, media_type="application/xml")

@app.websocket("/twilio-stream")
async def twilio_stream(websocket: WebSocket):
    global current_call_sid, processed_transcripts, active_connections, active_call_sids, conversation_memory
    await websocket.accept()
    
    # Add this connection to active connections
    connection_id = id(websocket)
    active_connections.add(connection_id)
    print(f"🔗 Twilio connected (Connection #{len(active_connections)})")
    
    # Initialize for this connection
    connection_call_sid = None
    is_primary_connection = False
    
    # Clear processed transcripts only for brand new calls (when no call SID exists)
    if current_call_sid is None:
        processed_transcripts.clear()
        conversation_memory.clear()
        active_call_sids.clear()
        is_primary_connection = True
        print("🧹 Cleared processed transcripts for new call")

    try:
        # Connect to Deepgram WebSocket (only for primary connection)
        deepgram_ws = None
        if is_primary_connection:
            deepgram_ws = await websockets.connect(
                "wss://api.deepgram.com/v1/listen?encoding=mulaw&sample_rate=8000&punctuate=true&interim_results=false&endpointing=300",
                additional_headers={"Authorization": f"Token {DEEPGRAM_API_KEY}"}
            )
            print("🔗 Connected to Deepgram (primary connection)")
        else:
            print("� Secondary connection - no Deepgram processing")

        async def receive_from_twilio():
            global current_call_sid
            nonlocal connection_call_sid
            try:
                while True:
                    data = await websocket.receive_text()
                    json_data = json.loads(data)
                    
                    # Extract call SID from Twilio data
                    if json_data.get("event") == "start":
                        connection_call_sid = json_data.get("start", {}).get("callSid")
                        print(f"📞 Call SID: {connection_call_sid}")
                        
                        # Prevent duplicate processing for same call SID
                        if connection_call_sid in active_call_sids:
                            print(f"🚫 Duplicate connection for Call SID {connection_call_sid} - will not process audio")
                            return
                        else:
                            current_call_sid = connection_call_sid
                            active_call_sids.add(connection_call_sid)

                    # Only process 'media' events and only from primary connection
                    if json_data.get("event") != "media" or not is_primary_connection:
                        continue

                    # Decode base64 audio
                    payload = json_data["media"]["payload"]
                    audio_bytes = base64.b64decode(payload)

                    # Send raw bytes to Deepgram (only from primary connection)
                    if deepgram_ws:
                        try:
                            await deepgram_ws.send(audio_bytes)
                        except Exception as e:
                            print("❌ Error sending to Deepgram:", e)
                            break

            except WebSocketDisconnect:
                print("❌ Twilio disconnected")
            except Exception as e:
                print("❌ Error from Twilio:", e)

        async def receive_from_deepgram():
            # Only process audio in the primary connection to prevent duplicates
            if not is_primary_connection or not deepgram_ws:
                print("🔇 Secondary connection - skipping Deepgram processing")
                return
                
            # Initialize local variables for this function
            current_transcript = ""
            transcript_timer = None
            last_processed_transcript = ""  # Track what we already processed
            last_speech_time = 0  # Track when we last received speech
            
            async def process_complete_transcript():
                """Process the complete transcript after user finishes speaking"""
                nonlocal current_transcript, last_processed_transcript
                global processed_transcripts
                
                # Create a hash of the transcript to avoid duplicates
                transcript_hash = hash(current_transcript.strip().lower())
                
                # Check for recent duplicates (within last 10 seconds) to allow conversation flow
                import time
                current_time = time.time()
                
                # Clean old processed transcripts (older than 10 seconds)
                processed_transcripts = {
                    h: timestamp for h, timestamp in processed_transcripts.items() 
                    if current_time - timestamp < 10
                }
                
                if (current_transcript.strip() and 
                    current_transcript != last_processed_transcript and
                    transcript_hash not in processed_transcripts):
                    
                    print(f"📝 Complete Transcript: {current_transcript}")
                    
                    # Add to processed dict with timestamp for time-limited deduplication
                    processed_transcripts[transcript_hash] = current_time
                    
                    # Get AI-generated response based on user input
                    ai_response = await process_appointment_response(current_transcript)
                    print(f"🤖 AI Response: {ai_response}")
                    
                    # Send the AI-generated response to the user
                    await send_voice_response(ai_response, websocket)
                    
                    # Remember what we processed to avoid duplicates
                    last_processed_transcript = current_transcript
                    # Clear the transcript for next input
                    current_transcript = ""
                else:
                    print(f"🔄 Skipping duplicate transcript: {current_transcript}")
            
            try:
                async for msg in deepgram_ws:
                    msg_data = json.loads(msg)
                    if "channel" in msg_data:
                        alternatives = msg_data["channel"]["alternatives"]
                        if alternatives:
                            transcript = alternatives[0]["transcript"]
                            is_final = msg_data["channel"].get("alternatives", [{}])[0].get("confidence", 0) > 0
                            
                            if transcript and is_final:
                                # Update the current transcript (use final results)
                                current_transcript = transcript
                                print(f"📝 Final: {transcript}")
                                
                                # Update last speech time
                                import time
                                last_speech_time = time.time()
                                
                                # Cancel previous timer if it exists
                                if transcript_timer:
                                    transcript_timer.cancel()
                                
                                # Set a new 4-second silence timer
                                async def delayed_process():
                                    await asyncio.sleep(4.0)
                                    # Check if we're still the latest speech (no new speech in 4 seconds)
                                    if time.time() - last_speech_time >= 3.8:  # Small buffer for timing
                                        print(f"🔇 4-second silence detected - processing: {current_transcript}")
                                        await process_complete_transcript()
                                
                                # Create the timer task but don't await it here
                                transcript_timer = asyncio.create_task(delayed_process())
                            elif transcript:
                                # Interim results - just show progress
                                print(f"📝 Interim: {transcript}")
                                
            except websockets.exceptions.ConnectionClosedError as e:
                print("🔗 Deepgram connection closed:", e)
            except Exception as e:
                print("❌ Error from Deepgram:", e)

        # Run both coroutines concurrently
        try:
            await asyncio.gather(                       # Runs both functions simultaneously
                receive_from_twilio(),
                receive_from_deepgram()
            )
        except Exception as e:
            print("❌ Error in concurrent tasks:", e)
        finally:
            # Clean up Deepgram connection
            try:
                await deepgram_ws.close()
            except:
                pass

    except Exception as e:
        print("❌ Could not connect to Deepgram:", e)
    finally:
        # Remove this connection from active connections
        active_connections.discard(connection_id)
        print(f"🔌 Connection closed (Remaining: {len(active_connections)})")
        
        # Ensure WebSocket is closed properly
        try:
            if not websocket.client_state.DISCONNECTED:
                await websocket.close()
        except:
            pass