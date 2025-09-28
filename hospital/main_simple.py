# # SIMPLE APPOINTMENT CONFIRMATION SYSTEM
# import base64
# import asyncio
# import json
# import websockets
# from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
# from fastapi.responses import HTMLResponse, PlainTextResponse
# from fastapi.templating import Jinja2Templates
# from dotenv import load_dotenv
# import os
# from langchain_google_genai import ChatGoogleGenerativeAI
# from twilio.rest import Client
# from twilio.twiml.voice_response import VoiceResponse

# load_dotenv()
# app = FastAPI()

# # ✅ Get API Keys
# GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
# DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
# TWILIO_ACCOUNT_SID = os.getenv("twilio_sid")
# TWILIO_AUTH_TOKEN = os.getenv("twilio_token")

# if not GOOGLE_API_KEY:
#     raise RuntimeError("❌ GOOGLE_API_KEY not found in environment variables.")

# # Initialize clients
# twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
# llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=GOOGLE_API_KEY)
# templates = Jinja2Templates(directory="templates")

# # Simple global state
# current_call_sid = None
# call_state = "waiting_confirmation"  # Only 2 states: waiting_confirmation, waiting_followup
# active_call_sids = set()  # Track active calls to prevent duplicates
# ai_is_speaking = False  # Flag to control when to listen for user input
# call_completed = False  # Flag to indicate when call should end

# # Queue for TTS messages
# tts_queue = []
# tts_processing = False

# async def speak_to_user(message: str):
#     """Queue TTS message for processing"""
#     global ai_is_speaking, tts_queue
    
#     if not current_call_sid:
#         print(f"❌ No call SID. Message: {message}")
#         return
    
#     # Set AI speaking flag
#     ai_is_speaking = True
#     print(f"🗣️ AI wants to speak: {message}")
#     print("🔇 User input disabled while AI is speaking")
    
#     # Add message to queue
#     tts_queue.append(message)
    
#     try:
#         # Create webhook URL for TTS
#         webhook_url = "https://victory-rare-routines-powered.trycloudflare.com/tts-webhook"
        
#         # Update the call to use our TTS webhook
#         result = twilio_client.calls(current_call_sid).update(
#             url=webhook_url,
#             method='POST'
#         )
        
#         print(f"✅ Queued TTS: {message}")
#         print(f"📊 Twilio result: {result.status}")
        
#         # Calculate estimated speaking time
#         word_count = len(message.split())
#         estimated_seconds = (word_count / 150) * 60 + 3  # Add 3 seconds buffer
        
#         # Schedule to enable listening after AI finishes speaking
#         async def enable_listening():
#             await asyncio.sleep(estimated_seconds)
#             global ai_is_speaking
#             ai_is_speaking = False
#             print("🎤 AI finished speaking - User input enabled")
        
#         asyncio.create_task(enable_listening())
        
#     except Exception as e:
#         ai_is_speaking = False
#         print(f"❌ Error speaking: {e}")
#         print(f"🔧 Error details: {type(e).__name__}: {str(e)}")

# async def process_user_input(user_input: str):
#     """Process user input with Gemini - let AI handle everything"""
#     global call_state, call_completed
    
#     # Create context based on current call state
#     if call_state == "waiting_confirmation":
#         context = "The user has an appointment on Friday at 4 PM with Dr. Sharma. You just asked them to confirm if they'll be able to make it."
#     elif call_state == "waiting_followup":
#         context = "The user declined their appointment. You are helping them reschedule or cancel. Keep the conversation focused and try to get a specific date/time if they want to reschedule, or confirm cancellation if they want to cancel."
#     else:
#         context = "The appointment has been processed."
    
#     # Let AI handle the conversation naturally
#     prompt = f"""
# {context}
# User said: "{user_input}"

# You are a professional appointment confirmation assistant. Respond naturally and appropriately to what the user said. 

# If they confirm the appointment, say they're confirmed and end the call.
# If they decline, ask if they want to reschedule or cancel.
# If they ask for clarification about timing, repeat the appointment details.
# If they want to reschedule, ask for their preferred time.
# If they want to cancel, confirm the cancellation.

# IMPORTANT: If this is the final response that should end the call (like when appointment is confirmed or cancelled), end your response with exactly: "[END_CALL]"

# Respond with ONLY the message you want to say to the user. Keep it professional and conversational.
# """
    
#     try:
#         response = llm.invoke(prompt).content.strip()
#         print(f"🤖 AI decided to say: {response}")
        
#         # Check if AI wants to end the call
#         should_end_call = "[END_CALL]" in response
        
#         # Remove the end call marker from the response
#         clean_response = response.replace("[END_CALL]", "").strip()
        
#         # Send the AI's response to the user
#         await speak_to_user(clean_response)
        
#         # End call only if AI explicitly requested it
#         if should_end_call:
#             call_state = "completed"
#             call_completed = True
#             print("📞 AI requested call completion - hanging up call")
            
#             # Actually hang up the Twilio call
#             try:
#                 # Calculate speaking time and add buffer
#                 word_count = len(clean_response.split())
#                 speaking_time = (word_count / 150) * 60 + 3  # Add 3 seconds buffer
#                 await asyncio.sleep(speaking_time)  # Give time for the message to be spoken
#                 twilio_client.calls(current_call_sid).update(status='completed')
#                 print("✅ Call hung up successfully")
#             except Exception as e:
#                 print(f"❌ Error hanging up call: {e}")
                
#         elif "reschedule" in response.lower() or "cancel" in response.lower():
#             call_state = "waiting_followup"
#         # If asking for clarification, stay in current state
        
#     except Exception as e:
#         print(f"❌ Error processing with AI: {e}")
#         # Fallback response
#         await speak_to_user("I'm sorry, could you please repeat that?")

# @app.get("/", response_class=HTMLResponse)
# async def serve_home(request: Request):
#     return templates.TemplateResponse("index.html", {"request": request})

# @app.post("/tts-webhook", response_class=PlainTextResponse)
# async def tts_webhook():
#     """TTS webhook that Twilio calls to speak messages"""
#     global tts_queue
    
#     response = VoiceResponse()
    
#     # Process queued messages
#     if tts_queue:
#         message = tts_queue.pop(0)
#         print(f"🎯 TTS Webhook processing: {message}")
#         response.say(message, voice='alice')
#         response.pause(length=1)
    
#     # Return to the stream after speaking
#     response.redirect("https://victory-rare-routines-powered.trycloudflare.com/continue-stream")
    
#     return str(response)

# @app.post("/continue-stream", response_class=PlainTextResponse)
# async def continue_stream():
#     """Continue stream after TTS"""
#     response = VoiceResponse()
#     start = response.start()
#     start.stream(url="wss://victory-rare-routines-powered.trycloudflare.com/twilio-stream")
#     response.pause(length=20)  # Keep the call alive
#     return str(response)

# @app.websocket("/twilio-stream")
# async def twilio_stream(websocket: WebSocket):
#     global current_call_sid, call_state, active_call_sids
#     await websocket.accept()
#     print("🔗 Connected to Twilio")
    
#     # Initialize connection variables
#     connection_call_sid = None
#     deepgram_ws = None
#     try:
#         # Connect to Deepgram with keep-alive
#         deepgram_ws = await websockets.connect(
#             "wss://api.deepgram.com/v1/listen?encoding=mulaw&sample_rate=8000&punctuate=true&interim_results=false&endpointing=300",
#             additional_headers={"Authorization": f"Token {DEEPGRAM_API_KEY}"}
#         )
#         print("🔗 Connected to Deepgram")
        
#         # Send keep-alive message to Deepgram
#         await deepgram_ws.send(json.dumps({"type": "KeepAlive"}))
        
#         # Variables for transcript processing
#         current_transcript = ""
#         last_speech_time = 0
#         silence_timer_active = False
        
#         async def handle_twilio_audio():
#             global current_call_sid, active_call_sids, ai_is_speaking, call_completed
#             nonlocal connection_call_sid
#             while not call_completed:
#                 try:
#                     data = await websocket.receive_text()
#                     json_data = json.loads(data)
                    
#                     # Get call SID and send initial greeting
#                     if json_data.get("event") == "start":
#                         call_sid = json_data.get("start", {}).get("callSid")
                        
#                         # Check for duplicate connections
#                         if call_sid in active_call_sids:
#                             print(f"🚫 Duplicate connection for Call SID: {call_sid} - closing")
#                             await websocket.close()
#                             return
                        
#                         connection_call_sid = call_sid
#                         current_call_sid = call_sid
#                         active_call_sids.add(call_sid)
#                         call_state = "waiting_confirmation"  # Reset state for this call
#                         ai_is_speaking = False  # Reset speaking flag for new call
#                         call_completed = False  # Reset completion flag for new call
#                         print(f"📞 Call SID: {current_call_sid}")
                        
#                         # Send initial greeting with delay
#                         print("🎤 Preparing to send initial greeting...")
#                         await asyncio.sleep(2.0)  # Increased delay to prevent duplicate connections
#                         initial_message = "Hi Bharat! This is a reminder about your appointment with Dr. Sharma on Friday at 4 PM. Can you please confirm if you'll be able to make it?"
#                         await speak_to_user(initial_message)
                    
#                     # Process audio
#                     if json_data.get("event") == "media":
#                         payload = json_data["media"]["payload"]
#                         audio_bytes = base64.b64decode(payload)
#                         # Send audio to Deepgram
#                         try:
#                             await deepgr am_ws.send(audio_bytes)
#                         except Exception as audio_error:
#                             print(f"❌ Error sending audio to Deepgram: {audio_error}")
                        
#                 except WebSocketDisconnect:
#                     print("❌ Twilio disconnected")
#                     break
#                 except Exception as e:
#                     print(f"❌ Twilio error: {e}")
#                     break
            
#             print("🛑 Twilio audio handler stopped - call completed")
        
#         async def handle_deepgram_transcription():
#             nonlocal current_transcript, last_speech_time, silence_timer_active
#             global ai_is_speaking, call_completed
            
#             async for message in deepgram_ws:
#                 if call_completed:
#                     print("🛑 Deepgram handler stopped - call completed")
#                     break
                    
#                 try:
#                     data = json.loads(message)
#                     if "channel" in data:
#                         alternatives = data["channel"]["alternatives"]
#                         if alternatives:
#                             transcript = alternatives[0]["transcript"]
#                             is_final = data["channel"].get("alternatives", [{}])[0].get("confidence", 0) > 0
                            
#                             if transcript and is_final:
#                                 # Only process if AI is not speaking
#                                 if not ai_is_speaking:
#                                     current_transcript = transcript
#                                     print(f"📝 Heard (FINAL): {transcript}")
                                    
#                                     # Update speech time
#                                     import time
#                                     last_speech_time = time.time()
                                    
#                                     # Cancel any existing silence timer
#                                     silence_timer_active = True
                                    
#                                     # Set 4-second timer for silence detection
#                                     async def process_after_silence():
#                                         nonlocal silence_timer_active
#                                         try:
#                                             # Capture current transcript in closure
#                                             captured_transcript = current_transcript
#                                             captured_time = last_speech_time
#                                             print(f"⏰ Starting 4-second timer for: {captured_transcript}")
                                            
#                                             await asyncio.sleep(4.0)  # Wait 4 seconds
                                            
#                                             # Check if this is still the latest speech and call not completed
#                                             if captured_time == last_speech_time and silence_timer_active and not call_completed:
#                                                 if captured_transcript and captured_transcript.strip() and call_state != "completed" and not ai_is_speaking:
#                                                     print(f"🔇 4-second silence detected - processing: {captured_transcript}")
#                                                     silence_timer_active = False
#                                                     await process_user_input(captured_transcript)
#                                                 else:
#                                                     print(f"🚫 Skipping processing - conditions not met")
#                                             else:
#                                                 print(f"🔄 Timer cancelled - new speech detected or call completed")
#                                         except Exception as e:
#                                             print(f"❌ Error processing silence: {e}")
#                                             silence_timer_active = False
                                    
#                                     # Start silence timer only if call not completed
#                                     if not call_completed:
#                                         asyncio.create_task(process_after_silence())
#                                 else:
#                                     # AI is speaking, ignore user input
#                                     print(f"🔇 Ignoring input while AI speaks: {transcript}")
#                             elif transcript:
#                                 # Interim result - just log without processing
#                                 if not ai_is_speaking:
#                                     print(f"📝 Heard (interim): {transcript}")
                                
#                 except Exception as e:
#                     print(f"❌ Deepgram error: {e}")
        
#         # Keep-alive task for Deepgram
#         async def keep_deepgram_alive():
#             global call_completed
#             while not call_completed:
#                 try:
#                     await asyncio.sleep(10)  # Send keep-alive every 10 seconds
#                     if not call_completed:
#                         await deepgram_ws.send(json.dumps({"type": "KeepAlive"}))
#                         print("💓 Sent keep-alive to Deepgram")
#                 except Exception as e:
#                     print(f"❌ Keep-alive error: {e}")
#                     break
#             print("🛑 Keep-alive stopped - call completed")
        
#         # Run all handlers concurrently
#         await asyncio.gather(
#             handle_twilio_audio(),
#             handle_deepgram_transcription(),
#             keep_deepgram_alive()
#         )
        
#     except Exception as e:
#         print(f"❌ Connection error: {e}")
#     finally:
#         # Clean up when connection closes
#         if connection_call_sid:
#             active_call_sids.discard(connection_call_sid)
#             print(f"🧹 Cleaned up Call SID: {connection_call_sid}")
#         if deepgram_ws:
#             try:
#                 await deepgram_ws.close()
#             except:
#                 pass
#         print("🔌 WebSocket closed")
