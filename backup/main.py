#  working finee

# import os
# import json
# import base64
# import asyncio
# import websockets
# import sys
# from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
# from fastapi.responses import HTMLResponse, Response
# from fastapi.templating import Jinja2Templates
# from dotenv import load_dotenv
# from twilio.rest import Client
# from langchain_google_genai import ChatGoogleGenerativeAI

# load_dotenv()

# app = FastAPI()
# templates = Jinja2Templates(directory="templates")

# # Environment Variables
# DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
# GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
# TWILIO_ACCOUNT_SID = os.getenv("twilio_sid")
# TWILIO_AUTH_TOKEN = os.getenv("twilio_token")

# # Initialize clients
# twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
# llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=GOOGLE_API_KEY)

# # Deepgram WebSocket URL with proper parameters
# DEEPGRAM_URL = "wss://api.deepgram.com/v1/listen?encoding=mulaw&sample_rate=8000&channels=1&model=nova-2&punctuate=true&interim_results=false&keepalive=true"

# # Global state management
# call_states = {}  # Track call states (SPEAKING/LISTENING/WAITING_INPUT)
# conversation_states = {}  # Track conversation flow
# conversation_history = {}  # Track conversation history for context
# active_websockets = {}  # Track active WebSocket connections per call
# cleanup_in_progress = False  # Prevent multiple cleanups

# def clean_all_state():
#     """Clean up all global state"""
#     global call_states, conversation_states, conversation_history, active_websockets, cleanup_in_progress
    
#     if cleanup_in_progress:
#         return  # Prevent multiple cleanups
    
#     cleanup_in_progress = True
#     call_states.clear()
#     conversation_states.clear()
#     conversation_history.clear()
#     active_websockets.clear()
#     print("=" * 60)
#     print("🧹 CALL ENDED - ALL STATE CLEANED UP")
#     print("🔄 SERVER RESET COMPLETE")
#     print("📞 READY FOR NEW CALLS!")
#     print("=" * 60)
#     cleanup_in_progress = False

# async def cleanup_after_delay():
#     """Wait a moment then clean up all state"""
#     await asyncio.sleep(3)  # Wait 3 seconds for cleanup
#     clean_all_state()

# def estimate_speech_duration(text: str, wpm=150) -> float:
#     """Estimate how long it takes to speak the text"""
#     word_count = len(text.split())
#     # Reduced buffer for faster response time
#     return (word_count / wpm) * 60 + 1.0  # Reduced from 3 to 1 second buffer

# async def extend_call_duration(call_sid: str):
#     """Extend call duration by updating TwiML with a longer pause"""
#     try:
#         # Update the call with extended TwiML to keep it alive
#         call = twilio_client.calls(call_sid).update(
#             twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Start>
#     <Stream url="wss://emerald-ship-overcome-scored.trycloudflare.com/twilio-stream" />
#   </Start>
#   <Pause length="300"/>
# </Response>"""
#         )
#         print(f"🔄 Extended call duration for {call_sid}")
#     except Exception as e:
#         print(f"❌ Failed to extend call: {e}")

# async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
#     """Speak text via Twilio and manage state transitions"""
#     print(f"🔊 AI Speaking to {call_sid}: {text}")
    
#     # Check if call is still active
#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} no longer active, skipping speech")
#         return
    
#     # Set state to SPEAKING to prevent input processing
#     call_states[call_sid] = {'status': 'SPEAKING'}
    
#     # Check if call is still active on Twilio's side before updating
#     try:
#         # First check call status
#         call_info = twilio_client.calls(call_sid).fetch()
#         if call_info.status not in ['in-progress', 'ringing']:
#             print(f"⚠️ Call {call_sid} not in-progress (status: {call_info.status}), skipping TwiML update")
#             # Clean up our state since call ended
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#     except Exception as e:
#         print(f"❌ Failed to check call status: {e}")
#         return
    
#     # Use Twilio's Say verb to actually speak the text
#     try:
#         call = twilio_client.calls(call_sid).update(
#             twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice">{text}</Say>
#   <Start>
#     <Stream url="wss://emerald-ship-overcome-scored.trycloudflare.com/twilio-stream" />
#   </Start>
#   <Pause length="3600"/>
# </Response>"""
#         )
#         print(f"🗣️ Speaking via TwiML: {text}")
#     except Exception as e:
#         print(f"❌ TwiML update failed: {e}")
#         # If TwiML update fails, call might have ended - clean up state
#         if "not in-progress" in str(e) or "Cannot redirect" in str(e):
#             print(f"🧹 Call {call_sid} ended, cleaning up state")
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#         print(f"🗣️ Fallback - Would speak: {text}")
    
#     # Wait for speech to complete
#     duration = estimate_speech_duration(text)
#     print(f"⏱️ Estimated speech duration: {duration:.1f} seconds")
#     await asyncio.sleep(duration)
    
#     if hangup:
#         print(f"👋 Call ending: {text}")
#         # End the call properly
#         try:
#             twilio_client.calls(call_sid).update(status='completed')
#         except Exception as e:
#             print(f"❌ Failed to end call: {e}")
#         # Clean up call state
#         if call_sid in call_states:
#             del call_states[call_sid]
#         if call_sid in conversation_states:
#             del conversation_states[call_sid]
#         if call_sid in active_websockets:
#             del active_websockets[call_sid]
        
#         # Schedule cleanup after call ends
#         asyncio.create_task(cleanup_after_delay())
#         return
    
#     # Check if call is still active after speech
#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} ended during speech")
#         return
    
#     # Transition to WAITING_INPUT to start listening for user response
#     call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#     print(f"🎤 Now WAITING_INPUT for call {call_sid}")

# async def process_university_query(call_sid: str, user_input: str):
#     """Process user query with Gemini for Chitkara University information"""
#     print(f"🤖 Processing query for call {call_sid}: {user_input}")
    
#     # Check if user wants to end conversation (only exact matches or clear endings)
#     user_lower = user_input.lower().strip()
    
#     # Remove punctuation for better matching
#     user_clean = user_lower.rstrip('.,!?')
    
#     end_phrases = ["no", "no thank you", "nothing", "that's it", "nah", "bye", "goodbye", "no more questions", "no thanks", "nothing else", "that's all", "i'm done", "finished", "end call"]
    
#     # Only end if the user input is clearly a goodbye (not just contains these words)
#     is_goodbye = (user_clean in end_phrases or 
#                   user_lower.startswith("no,") or 
#                   user_lower.startswith("no thank you") or
#                   user_lower.startswith("bye") or
#                   user_lower.startswith("goodbye") or
#                   user_lower.startswith("that's") or
#                   user_lower.startswith("nothing") or
#                   user_lower.startswith("i don't") or
#                   user_lower.startswith("i'm good") or
#                   "no more" in user_lower or
#                   "don't need" in user_lower)
    
#     if is_goodbye:
#         await speak_and_wait(call_sid, "Thank you for calling Chitkara University. Have a great day!", hangup=True)
#         return
    
#     # Initialize conversation history if not exists
#     if call_sid not in conversation_history:
#         conversation_history[call_sid] = []
    
#     # Build conversation context from history
#     conversation_context = ""
#     if conversation_history[call_sid]:
#         recent_history = conversation_history[call_sid][-6:]  # Last 3 Q&A pairs (6 items)
#         conversation_context = "\n\nPrevious conversation context:\n"
#         for i in range(0, len(recent_history), 2):
#             if i + 1 < len(recent_history):
#                 conversation_context += f"User previously asked: {recent_history[i]}\n"
#                 conversation_context += f"You responded: {recent_history[i+1]}\n"
    
#     # Create university-specific prompt with conversation context
#     university_prompt = f"""
#     You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{user_input}"
#     {conversation_context}
    
#     Provide a helpful, accurate, and concise response about Chitkara University. Use the conversation context to understand references like "it", "that course", "those documents", etc.
    
#     IMPORTANT: Keep your response very short - maximum 2 sentences only. Be direct and to the point.
#     """
    
#     try:
#         # Get response from Gemini
#         response = llm.invoke(university_prompt).content
#         print(f"🤖 Gemini response: {response}")
        
#         # Store in conversation history
#         conversation_history[call_sid].append(user_input)
#         conversation_history[call_sid].append(response)
        
#         # Keep only last 10 items (5 Q&A pairs) to prevent memory bloat
#         if len(conversation_history[call_sid]) > 10:
#             conversation_history[call_sid] = conversation_history[call_sid][-10:]
        
#         # Speak the response
#         await speak_and_wait(call_sid, response)
        
#         # Reset silence count when user asks a question
#         if call_sid in conversation_states:
#             conversation_states[call_sid]['silence_count'] = 0
        
#         # After answering, ask if they want to know more with faster transition
#         follow_up = "Is there anything else you would like to know about Chitkara University?"
#         await speak_and_wait(call_sid, follow_up)
        
#         # Quick transition to listening (reduce wait time for follow-up)
#         if call_sid in call_states:
#             await asyncio.sleep(0.5)  # Brief pause to ensure TwiML is set
#             call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#             print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")
        
#         # Increment conversation count to track engagement
#         if call_sid in conversation_states:
#             conversation_states[call_sid]['conversation_count'] += 1
#             print(f"� User has asked {conversation_states[call_sid]['conversation_count']} questions - unlimited conversation!")
#             # No automatic ending based on question count - user can ask as many questions as they want!
        
#     except Exception as e:
#         print(f"❌ Gemini Error: {e}")
#         await speak_and_wait(call_sid, "I'm having a little trouble right now. Could you please repeat your question?")

# @app.get("/", response_class=HTMLResponse)
# async def serve_home(request: Request):
#     """Serve home page"""
#     return templates.TemplateResponse("index.html", {"request": request})

# @app.post("/twiml", response_class=Response)
# async def generate_twiml():
#     """Generate TwiML for incoming calls"""
#     stream_url = "wss://emerald-ship-overcome-scored.trycloudflare.com/twilio-stream"
    
#     twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice">Hi! This is an AI agent from Chitkara University. How may I help you?</Say>
#   <Start>
#     <Stream url="{stream_url}" />
#   </Start>
#   <Pause length="3600"/>
# </Response>"""
    
#     return Response(content=twiml, media_type="application/xml")

# @app.websocket("/twilio-stream")
# async def twilio_websocket(websocket: WebSocket):
#     """Main WebSocket handler for Twilio audio streaming"""
#     await websocket.accept()
#     call_sid = None
#     deepgram_ws = None
#     cleanup_done = False
    
#     try:
#         # Connect to Deepgram
#         print(f"🔗 Connecting to Deepgram: {DEEPGRAM_URL}")
#         deepgram_ws = await websockets.connect(
#             DEEPGRAM_URL,
#             additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
#         )
#         print("✅ Connected to Deepgram successfully")
        
#         async def forward_audio_to_deepgram():
#             """Forward Twilio audio to Deepgram"""
#             nonlocal call_sid
#             while True:
#                 data = await websocket.receive_text()
#                 message = json.loads(data)
                
#                 if message["event"] == "start":
#                     call_sid = message["start"]["callSid"]
                    
#                     # If this call already has an active WebSocket, immediately close this duplicate
#                     if call_sid in active_websockets:
#                         print(f"❌ Duplicate connection for {call_sid} - closing immediately")
#                         return
                    
#                     # Register this WebSocket as the active one for this call
#                     active_websockets[call_sid] = websocket
#                     call_states[call_sid] = {'status': 'SPEAKING'}
#                     conversation_states[call_sid] = {'conversation_count': 0, 'silence_count': 0}
#                     conversation_history[call_sid] = []  # Initialize conversation memory
#                     print("=" * 50)
#                     print(f"📞 NEW CALL CONNECTED: {call_sid}")
#                     print("🎯 Server successfully handling new request!")
#                     print("=" * 50)
                    
#                     # Wait for initial greeting to finish, then transition to listening
#                     await asyncio.sleep(8.0)
#                     if call_sid in call_states:
#                         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#                         print(f"🎤 Ready for user input after greeting")
                
#                 elif message["event"] == "media":
#                     # Always forward audio to prevent Deepgram timeout
#                     payload = base64.b64decode(message["media"]["payload"])
#                     await deepgram_ws.send(payload)
                
#                 elif message["event"] == "stop":
#                     print(f"🛑 Call stopped: {call_sid}")
#                     cleanup_done = True
#                     # Quick cleanup and restart server
#                     if call_sid:
#                         call_states.pop(call_sid, None)
#                         conversation_states.pop(call_sid, None)
#                         active_websockets.pop(call_sid, None)
                    
#                     # Schedule cleanup after call stop
#                     asyncio.create_task(cleanup_after_delay())
#                     return
        
#         async def process_deepgram_transcripts():
#             """Process transcripts from Deepgram with timeout management"""
#             current_transcript = ""
#             input_timer = None
            
#             async def process_user_input():
#                 """Process accumulated transcript after timeout"""
#                 nonlocal current_transcript
#                 if call_sid and current_transcript.strip() and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                     print(f"💬 Processing user input: '{current_transcript}'")
                    
#                     # Set state to processing to prevent duplicate processing
#                     call_states[call_sid] = {'status': 'PROCESSING'}
                    
#                     # Process with Gemini
#                     await process_university_query(call_sid, current_transcript)
                    
#                     # Clear transcript for next input
#                     current_transcript = ""
#                 elif call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                     # User didn't say anything - check silence count before ending call
#                     silence_count = conversation_states.get(call_sid, {}).get('silence_count', 0)
                    
#                     if silence_count < 2:  # Ask again up to 2 times
#                         print(f"🤐 No user input detected (attempt {silence_count + 1}/3) - asking again")
#                         call_states[call_sid] = {'status': 'PROCESSING'}
#                         conversation_states[call_sid]['silence_count'] = silence_count + 1
#                         await speak_and_wait(call_sid, "Is there anything else you would like to know about Chitkara University?")
#                     else:
#                         # After 3 attempts, end the call politely
#                         print("🤐 No user input after 3 attempts - ending call politely")
#                         call_states[call_sid] = {'status': 'PROCESSING'}
#                         await speak_and_wait(call_sid, "It seems you don't have any more questions. Thank you for calling Chitkara University. Have a great day!", hangup=True)
#                 else:
#                     print(f"🔇 Ignoring transcript (wrong state or empty): '{current_transcript}' - State: {call_states.get(call_sid, {}).get('status')}")
            
#             async def start_input_timeout():
#                 """Start 20-second input timeout - if no response, end call politely"""
#                 try:
#                     await asyncio.sleep(20.0)  # 20-second timeout for user to respond
#                     if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                         print("⏰ 20-second timeout - user likely doesn't want to ask more questions")
#                         await process_user_input()
#                 except asyncio.CancelledError:
#                     pass
            
#             async def start_silence_timeout():
#                 """Start 6-second silence timeout (slightly longer for natural conversation)"""
#                 try:
#                     await asyncio.sleep(4.0)  # 6-second silence timeout
#                     if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT' and current_transcript.strip():
#                         print("🔇 4-second silence detected - processing current input")
#                         await process_user_input()
#                 except asyncio.CancelledError:
#                     pass
            
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     message_str = await deepgram_ws.recv()
#                     message = json.loads(message_str)
                    
#                     if message.get("is_final", False):
#                         transcript = message.get("channel", {}).get("alternatives", [{}])[0].get("transcript", "").strip()
                        
#                         if transcript and call_sid and call_sid in call_states:
#                             state = call_states.get(call_sid, {})
                            
#                             if state.get('status') == 'WAITING_INPUT':
#                                 if current_transcript:
#                                     current_transcript += " " + transcript
#                                 else:
#                                     current_transcript = transcript
#                                 print(f"📝 User said: '{transcript}' (Full: '{current_transcript}')")
                                
#                                 if input_timer:
#                                     input_timer.cancel()
                                
#                                 input_timer = asyncio.create_task(start_input_timeout())
#                                 silence_timer = asyncio.create_task(start_silence_timeout())
#                             else:
#                                 print(f"🔇 Ignoring transcript (AI busy - {state.get('status')}): '{transcript}'")
                
#                 except:
#                     break
        
#         async def keep_deepgram_alive():
#             """Send keep-alive messages to prevent Deepgram timeout"""
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     await asyncio.sleep(10)
#                     if cleanup_done or call_sid not in call_states:
#                         break
                    
#                     keep_alive_msg = json.dumps({"type": "KeepAlive"})
#                     await deepgram_ws.send(keep_alive_msg)
#                     print("💓 Keep-alive sent to Deepgram")
#                 except:
#                     break
        
#         # Run all tasks concurrently
#         tasks = [
#             asyncio.create_task(forward_audio_to_deepgram()),
#             asyncio.create_task(process_deepgram_transcripts()),
#             asyncio.create_task(keep_deepgram_alive())
#         ]
        
#         # Run tasks but exit immediately if cleanup_done
#         try:
#             if not cleanup_done:
#                 await asyncio.gather(*tasks, return_exceptions=True)
#         except:
#             pass
        
#         # Simple cleanup - only if not already done
#         if not cleanup_done and call_sid:
#             call_states.pop(call_sid, None)
#             conversation_states.pop(call_sid, None) 
#             active_websockets.pop(call_sid, None)
#             print(f"🧹 Cleaned up call {call_sid}")
    
#     except:
#         pass
    
#     finally:
#         # Minimal cleanup
#         if deepgram_ws:
#             try:
#                 await deepgram_ws.close()
#             except:
#                 pass

# if __name__ == "__main__":
#     import uvicorn
#     print("🚀 Starting Chitkara University AI Voice Assistant Server...")
#     print("📞 Server ready to handle new calls!")
#     uvicorn.run(app, host="0.0.0.0", port=8000)


# also working fine and added some error handling 
# someitmes gets stuck
# import os
# import json
# import base64
# import asyncio
# import websockets
# import sys
# from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
# from fastapi.responses import HTMLResponse, Response
# from fastapi.templating import Jinja2Templates
# from dotenv import load_dotenv
# from twilio.rest import Client
# from langchain_google_genai import ChatGoogleGenerativeAI

# load_dotenv()

# app = FastAPI()
# templates = Jinja2Templates(directory="templates")

# # Environment Variables
# DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
# GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
# TWILIO_ACCOUNT_SID = os.getenv("twilio_sid")
# TWILIO_AUTH_TOKEN = os.getenv("twilio_token")

# # Initialize clients
# twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
# llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=GOOGLE_API_KEY)

# # Deepgram WebSocket URL with proper parameters
# DEEPGRAM_URL = "wss://api.deepgram.com/v1/listen?encoding=mulaw&sample_rate=8000&channels=1&model=nova-2&punctuate=true&interim_results=false&keepalive=true"

# # Global state management
# call_states = {}  # Track call states (SPEAKING/LISTENING/WAITING_INPUT)
# conversation_states = {}  # Track conversation flow
# conversation_history = {}  # Track conversation history for context
# active_websockets = {}  # Track active WebSocket connections per call
# cleanup_in_progress = False  # Prevent multiple cleanups

# def clean_all_state():
#     """Clean up all global state"""
#     global call_states, conversation_states, conversation_history, active_websockets, cleanup_in_progress
    
#     if cleanup_in_progress:
#         return  # Prevent multiple cleanups
    
#     cleanup_in_progress = True
#     call_states.clear()
#     conversation_states.clear()
#     conversation_history.clear()
#     active_websockets.clear()
#     print("=" * 60)
#     print("🧹 CALL ENDED - ALL STATE CLEANED UP")
#     print("🔄 SERVER RESET COMPLETE")
#     print("📞 READY FOR NEW CALLS!")
#     print("=" * 60)
#     cleanup_in_progress = False

# async def cleanup_after_delay():
#     """Wait a moment then clean up all state - but only if not already in progress"""
#     global cleanup_in_progress
#     if cleanup_in_progress:
#         return  # Prevent multiple simultaneous cleanups
    
#     await asyncio.sleep(3)  # Wait 3 seconds for cleanup
#     clean_all_state()

# def estimate_speech_duration(text: str, wpm=150) -> float:
#     """Estimate how long it takes to speak the text"""
#     word_count = len(text.split())
#     # Reduced buffer for faster response time
#     return (word_count / wpm) * 60 + 1.0  # Reduced from 3 to 1 second buffer

# async def extend_call_duration(call_sid: str):
#     """Extend call duration by updating TwiML with a longer pause"""
#     try:
#         # Update the call with extended TwiML to keep it alive
#         call = twilio_client.calls(call_sid).update(
#             twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Start>
#     <Stream url="wss://jean-know-acceptance-outputs.trycloudflare.com/twilio-stream" />
#   </Start>
#   <Pause length="300"/>
# </Response>"""
#         )
#         print(f"🔄 Extended call duration for {call_sid}")
#     except Exception as e:
#         print(f"❌ Failed to extend call: {e}")

# async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
#     """Speak text via Twilio and manage state transitions"""
#     print(f"🔊 AI Speaking to {call_sid}: {text}")
    
#     # Check if call is still active
#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} no longer active, skipping speech")
#         return
    
#     # Set state to SPEAKING to prevent input processing
#     call_states[call_sid] = {'status': 'SPEAKING'}
    
#     # Check if call is still active on Twilio's side before updating
#     try:
#         # First check call status
#         call_info = twilio_client.calls(call_sid).fetch()
#         if call_info.status not in ['in-progress', 'ringing']:
#             print(f"⚠️ Call {call_sid} not in-progress (status: {call_info.status}), skipping TwiML update")
#             # Clean up our state since call ended
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#     except Exception as e:
#         print(f"❌ Failed to check call status: {e}")
#         return
    
#     # Use Twilio's Say verb to actually speak the text
#     try:
#         call = twilio_client.calls(call_sid).update(
#             twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice">{text}</Say>
#   <Start>
#     <Stream url="wss://jean-know-acceptance-outputs.trycloudflare.com/twilio-stream" />
#   </Start>
#   <Pause length="3600"/>
# </Response>"""
#         )
#         print(f"🗣️ Speaking via TwiML: {text}")
#     except Exception as e:
#         print(f"❌ TwiML update failed: {e}")
#         # If TwiML update fails, call might have ended - clean up state
#         if "not in-progress" in str(e) or "Cannot redirect" in str(e):
#             print(f"🧹 Call {call_sid} ended, cleaning up state")
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#         print(f"🗣️ Fallback - Would speak: {text}")
    
#     # Wait for speech to complete
#     duration = estimate_speech_duration(text)
#     print(f"⏱️ Estimated speech duration: {duration:.1f} seconds")
#     await asyncio.sleep(duration)
    
#     if hangup:
#         print(f"👋 Call ending: {text}")
#         # End the call properly
#         try:
#             twilio_client.calls(call_sid).update(status='completed')
#         except Exception as e:
#             print(f"❌ Failed to end call: {e}")
#         # Clean up call state
#         if call_sid in call_states:
#             del call_states[call_sid]
#         if call_sid in conversation_states:
#             del conversation_states[call_sid]
#         if call_sid in active_websockets:
#             del active_websockets[call_sid]
        
#         # Schedule cleanup after call ends
#         asyncio.create_task(cleanup_after_delay())
#         return
    
#     # Check if call is still active after speech
#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} ended during speech")
#         return
    
#     # Transition to WAITING_INPUT to start listening for user response
#     call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#     print(f"🎤 Now WAITING_INPUT for call {call_sid}")

# async def process_university_query(call_sid: str, user_input: str):
#     """Process user query with Gemini for Chitkara University information"""
#     print(f"🤖 Processing query for call {call_sid}: {user_input}")
    
#     # Check if user wants to end conversation (only exact matches or clear endings)
#     user_lower = user_input.lower().strip()
    
#     # Remove punctuation for better matching
#     user_clean = user_lower.rstrip('.,!?')
    
#     end_phrases = ["no", "no thank you", "nothing", "that's it", "nah", "bye", "goodbye", "no more questions", "no thanks", "nothing else", "that's all", "i'm done", "finished", "end call"]
    
#     # Only end if the user input is clearly a goodbye (not just contains these words)
#     is_goodbye = (user_clean in end_phrases or 
#                   user_lower.startswith("no,") or 
#                   user_lower.startswith("no thank you") or
#                   user_lower.startswith("bye") or
#                   user_lower.startswith("goodbye") or
#                   user_lower.startswith("that's") or
#                   user_lower.startswith("nothing") or
#                   user_lower.startswith("i don't") or
#                   user_lower.startswith("i'm good") or
#                   "no more" in user_lower or
#                   "don't need" in user_lower)
    
#     if is_goodbye:
#         await speak_and_wait(call_sid, "Thank you for calling Chitkara University. Have a great day!", hangup=True)
#         return
    
#     # Initialize conversation history if not exists
#     if call_sid not in conversation_history:
#         conversation_history[call_sid] = []
    
#     # Build conversation context from history
#     conversation_context = ""
#     if conversation_history[call_sid]:
#         recent_history = conversation_history[call_sid][-6:]  # Last 3 Q&A pairs (6 items)
#         conversation_context = "\n\nPrevious conversation context:\n"
#         for i in range(0, len(recent_history), 2):
#             if i + 1 < len(recent_history):
#                 conversation_context += f"User previously asked: {recent_history[i]}\n"
#                 conversation_context += f"You responded: {recent_history[i+1]}\n"
    
#     # Create university-specific prompt with conversation context
#     university_prompt = f"""
#     You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{user_input}"
#     {conversation_context}
    
#     Provide a helpful, accurate, and concise response about Chitkara University. Use the conversation context to understand references like "it", "that course", "those documents", etc.
    
#     IMPORTANT: Keep your response very short - maximum 2 sentences only. Be direct and to the point.
#     """
    
#     try:
#         # Get response from Gemini
#         response = llm.invoke(university_prompt).content
#         print(f"🤖 Gemini response: {response}")
        
#         # Store in conversation history
#         conversation_history[call_sid].append(user_input)
#         conversation_history[call_sid].append(response)
        
#         # Keep only last 10 items (5 Q&A pairs) to prevent memory bloat
#         if len(conversation_history[call_sid]) > 10:
#             conversation_history[call_sid] = conversation_history[call_sid][-10:]
        
#         # Speak the response
#         await speak_and_wait(call_sid, response)
        
#         # Reset silence count when user asks a question
#         if call_sid in conversation_states:
#             conversation_states[call_sid]['silence_count'] = 0
        
#         # After answering, ask if they want to know more with faster transition
#         follow_up = "Is there anything else you would like to know about Chitkara University?"
#         await speak_and_wait(call_sid, follow_up)
        
#         # Quick transition to listening (reduce wait time for follow-up)
#         if call_sid in call_states:
#             await asyncio.sleep(0.5)  # Brief pause to ensure TwiML is set
#             call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#             print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")
        
#         # Increment conversation count to track engagement
#         if call_sid in conversation_states:
#             conversation_states[call_sid]['conversation_count'] += 1
#             print(f"� User has asked {conversation_states[call_sid]['conversation_count']} questions - unlimited conversation!")
#             # No automatic ending based on question count - user can ask as many questions as they want!
        
#     except Exception as e:
#         print(f"❌ Gemini Error: {e}")
#         await speak_and_wait(call_sid, "I'm having a little trouble right now. Could you please repeat your question?")

# @app.get("/", response_class=HTMLResponse)
# async def serve_home(request: Request):
#     """Serve home page"""
#     return templates.TemplateResponse("index.html", {"request": request})

# @app.post("/twiml", response_class=Response)
# async def generate_twiml():
#     """Generate TwiML for incoming calls"""
#     stream_url = "wss://jean-know-acceptance-outputs.trycloudflare.com/twilio-stream"
    
#     twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice">Hi! This is an AI agent from Chitkara University. How may I help you?</Say>
#   <Start>
#     <Stream url="{stream_url}" />
#   </Start>
#   <Pause length="3600"/>
# </Response>"""
    
#     return Response(content=twiml, media_type="application/xml")

# @app.websocket("/twilio-stream")
# async def twilio_websocket(websocket: WebSocket):
#     """Main WebSocket handler for Twilio audio streaming"""
#     await websocket.accept()
#     call_sid = None
#     deepgram_ws = None
#     cleanup_done = False
    
#     try:
#         # Connect to Deepgram
#         print(f"🔗 Connecting to Deepgram: {DEEPGRAM_URL}")
#         deepgram_ws = await websockets.connect(
#             DEEPGRAM_URL,
#             additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
#         )
#         print("✅ Connected to Deepgram successfully")
        
#         async def forward_audio_to_deepgram():
#             """Forward Twilio audio to Deepgram"""
#             nonlocal call_sid
#             while True:
#                 data = await websocket.receive_text()
#                 message = json.loads(data)
                
#                 if message["event"] == "start":
#                     call_sid = message["start"]["callSid"]
                    
#                     # If this call already has an active WebSocket, immediately close this duplicate
#                     if call_sid in active_websockets:
#                         print(f"❌ Duplicate connection for {call_sid} - closing immediately")
#                         await websocket.close()
#                         return
                    
#                     # Register this WebSocket as the active one for this call
#                     active_websockets[call_sid] = websocket
                    
#                     # Initialize call state only if not already exists
#                     if call_sid not in call_states:
#                         call_states[call_sid] = {'status': 'SPEAKING'}
#                         conversation_states[call_sid] = {'conversation_count': 0, 'silence_count': 0}
#                         conversation_history[call_sid] = []  # Initialize conversation memory
#                         print("=" * 50)
#                         print(f"📞 NEW CALL CONNECTED: {call_sid}")
#                         print("🎯 Server successfully handling new request!")
#                         print("=" * 50)
                        
#                         # Wait for initial greeting to finish, then transition to listening
#                         await asyncio.sleep(8.0)
#                         if call_sid in call_states:
#                             call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#                             print(f"🎤 Ready for user input after greeting")
#                     else:
#                         print(f"🔄 Reconnection for existing call {call_sid}")
                
#                 elif message["event"] == "media":
#                     # Always forward audio to prevent Deepgram timeout
#                     payload = base64.b64decode(message["media"]["payload"])
#                     await deepgram_ws.send(payload)
                
#                 elif message["event"] == "stop":
#                     print(f"🛑 Call stopped: {call_sid}")
#                     cleanup_done = True
#                     # Quick cleanup - only if this websocket is the active one
#                     if call_sid and active_websockets.get(call_sid) == websocket:
#                         call_states.pop(call_sid, None)
#                         conversation_states.pop(call_sid, None)
#                         active_websockets.pop(call_sid, None)
#                         print(f"🧹 Cleaned up call {call_sid}")
                        
#                         # Schedule global cleanup after call stop (only once per call)
#                         asyncio.create_task(cleanup_after_delay())
#                     return
        
#         async def process_deepgram_transcripts():
#             """Process transcripts from Deepgram with timeout management"""
#             current_transcript = ""
#             input_timer = None
            
#             async def process_user_input():
#                 """Process accumulated transcript after timeout"""
#                 nonlocal current_transcript
#                 if call_sid and current_transcript.strip() and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                     print(f"💬 Processing user input: '{current_transcript}'")
                    
#                     # Set state to processing to prevent duplicate processing
#                     call_states[call_sid] = {'status': 'PROCESSING'}
                    
#                     # Process with Gemini
#                     await process_university_query(call_sid, current_transcript)
                    
#                     # Clear transcript for next input
#                     current_transcript = ""
#                 elif call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                     # User didn't say anything - check silence count before ending call
#                     silence_count = conversation_states.get(call_sid, {}).get('silence_count', 0)
                    
#                     if silence_count < 2:  # Ask again up to 2 times
#                         print(f"🤐 No user input detected (attempt {silence_count + 1}/3) - asking again")
#                         call_states[call_sid] = {'status': 'PROCESSING'}
#                         conversation_states[call_sid]['silence_count'] = silence_count + 1
#                         await speak_and_wait(call_sid, "Is there anything else you would like to know about Chitkara University?")
#                     else:
#                         # After 3 attempts, end the call politely
#                         print("🤐 No user input after 3 attempts - ending call politely")
#                         call_states[call_sid] = {'status': 'PROCESSING'}
#                         await speak_and_wait(call_sid, "It seems you don't have any more questions. Thank you for calling Chitkara University. Have a great day!", hangup=True)
#                 else:
#                     print(f"🔇 Ignoring transcript (wrong state or empty): '{current_transcript}' - State: {call_states.get(call_sid, {}).get('status')}")
            
#             async def start_input_timeout():
#                 """Start 20-second input timeout - if no response, end call politely"""
#                 try:
#                     await asyncio.sleep(20.0)  # 20-second timeout for user to respond
#                     if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                         print("⏰ 20-second timeout - user likely doesn't want to ask more questions")
#                         await process_user_input()
#                 except asyncio.CancelledError:
#                     pass
            
#             async def start_silence_timeout():
#                 """Start 6-second silence timeout (slightly longer for natural conversation)"""
#                 try:
#                     await asyncio.sleep(4.0)  # 6-second silence timeout
#                     if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT' and current_transcript.strip():
#                         print("🔇 4-second silence detected - processing current input")
#                         await process_user_input()
#                 except asyncio.CancelledError:
#                     pass
            
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     message_str = await deepgram_ws.recv()
#                     message = json.loads(message_str)
                    
#                     if message.get("is_final", False):
#                         transcript = message.get("channel", {}).get("alternatives", [{}])[0].get("transcript", "").strip()
                        
#                         if transcript and call_sid and call_sid in call_states:
#                             state = call_states.get(call_sid, {})
                            
#                             if state.get('status') == 'WAITING_INPUT':
#                                 if current_transcript:
#                                     current_transcript += " " + transcript
#                                 else:
#                                     current_transcript = transcript
#                                 print(f"📝 User said: '{transcript}' (Full: '{current_transcript}')")
                                
#                                 if input_timer:
#                                     input_timer.cancel()
                                
#                                 input_timer = asyncio.create_task(start_input_timeout())
#                                 silence_timer = asyncio.create_task(start_silence_timeout())
#                             else:
#                                 print(f"🔇 Ignoring transcript (AI busy - {state.get('status')}): '{transcript}'")
                
#                 except:
#                     break
        
#         async def keep_deepgram_alive():
#             """Send keep-alive messages to prevent Deepgram timeout"""
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     await asyncio.sleep(10)
#                     if cleanup_done or call_sid not in call_states:
#                         break
                    
#                     keep_alive_msg = json.dumps({"type": "KeepAlive"})
#                     await deepgram_ws.send(keep_alive_msg)
#                     print("💓 Keep-alive sent to Deepgram")
#                 except:
#                     break
        
#         # Run all tasks concurrently
#         tasks = [
#             asyncio.create_task(forward_audio_to_deepgram()),
#             asyncio.create_task(process_deepgram_transcripts()),
#             asyncio.create_task(keep_deepgram_alive())
#         ]
        
#         # Run tasks but exit immediately if cleanup_done
#         try:
#             if not cleanup_done:
#                 await asyncio.gather(*tasks, return_exceptions=True)
#         except:
#             pass
        
#         # Simple cleanup - only if not already done and this is the active websocket
#         if not cleanup_done and call_sid and active_websockets.get(call_sid) == websocket:
#             call_states.pop(call_sid, None)
#             conversation_states.pop(call_sid, None) 
#             active_websockets.pop(call_sid, None)
#             print(f"🧹 Final cleanup for call {call_sid}")
    
#     except Exception as e:
#         print(f"❌ WebSocket error: {e}")
    
#     finally:
#         # Minimal cleanup
#         if deepgram_ws:
#             try:
#                 await deepgram_ws.close()
#             except:
#                 pass

# if __name__ == "__main__":
#     import uvicorn
#     print("🚀 Starting Chitkara University AI Voice Assistant Server...")
#     print("📞 Server ready to handle new calls!")
#     uvicorn.run(app, host="0.0.0.0", port=8000)








# working fine last time

# import os
# import json
# import base64
# import asyncio
# import websockets
# import sys
# from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
# from fastapi.responses import HTMLResponse, Response
# from fastapi.templating import Jinja2Templates
# from dotenv import load_dotenv
# from twilio.rest import Client
# from langchain_google_genai import ChatGoogleGenerativeAI

# load_dotenv()

# app = FastAPI()
# templates = Jinja2Templates(directory="templates")

# # Environment Variables
# DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
# GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
# TWILIO_ACCOUNT_SID = os.getenv("twilio_sid")
# TWILIO_AUTH_TOKEN = os.getenv("twilio_token")

# # Initialize clients
# twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
# llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=GOOGLE_API_KEY)

# # Deepgram WebSocket URL with proper parameters
# DEEPGRAM_URL = "wss://api.deepgram.com/v1/listen?encoding=mulaw&sample_rate=8000&channels=1&model=nova-2&punctuate=true&interim_results=false&keepalive=true"

# # Global state management
# call_states = {}  # Track call states (SPEAKING/LISTENING/WAITING_INPUT)
# conversation_states = {}  # Track conversation flow
# conversation_history = {}  # Track conversation history for context
# active_websockets = {}  # Track active WebSocket connections per call
# cleanup_in_progress = False  # Prevent multiple cleanups

# def clean_all_state():
#     """Clean up all global state"""
#     global call_states, conversation_states, conversation_history, active_websockets, cleanup_in_progress
    
#     if cleanup_in_progress:
#         return  # Prevent multiple cleanups
    
#     cleanup_in_progress = True
#     call_states.clear()
#     conversation_states.clear()
#     conversation_history.clear()
#     active_websockets.clear()
#     print("=" * 60)
#     print("🧹 CALL ENDED - ALL STATE CLEANED UP")
#     print("🔄 SERVER RESET COMPLETE")
#     print("📞 READY FOR NEW CALLS!")
#     print("=" * 60)
#     cleanup_in_progress = False

# async def cleanup_after_delay():
#     """Wait a moment then clean up all state"""
#     await asyncio.sleep(3)  # Wait 3 seconds for cleanup
#     clean_all_state()

# def estimate_speech_duration(text: str, wpm=150) -> float:
#     """Estimate how long it takes to speak the text"""
#     word_count = len(text.split())
#     # Reduced buffer for faster response time
#     return (word_count / wpm) * 60 + 1.0  # Reduced from 3 to 1 second buffer

# async def extend_call_duration(call_sid: str):
#     """Extend call duration by updating TwiML with a longer pause"""
#     try:
#         # Update the call with extended TwiML to keep it alive
#         call = twilio_client.calls(call_sid).update(
#             twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Start>
#     <Stream url="wss://jean-know-acceptance-outputs.trycloudflare.com/twilio-stream" />
#   </Start>
#   <Pause length="300"/>
# </Response>"""
#         )
#         print(f"🔄 Extended call duration for {call_sid}")
#     except Exception as e:
#         print(f"❌ Failed to extend call: {e}")

# async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
#     """Speak text via Twilio and manage state transitions"""
#     print(f"🔊 AI Speaking to {call_sid}: {text}")
    
#     # Check if call is still active
#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} no longer active, skipping speech")
#         return
    
#     # Set state to SPEAKING to prevent input processing
#     call_states[call_sid] = {'status': 'SPEAKING'}
    
#     # Check if call is still active on Twilio's side before updating
#     try:
#         # First check call status
#         call_info = twilio_client.calls(call_sid).fetch()
#         if call_info.status not in ['in-progress', 'ringing']:
#             print(f"⚠️ Call {call_sid} not in-progress (status: {call_info.status}), skipping TwiML update")
#             # Clean up our state since call ended
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#     except Exception as e:
#         print(f"❌ Failed to check call status: {e}")
#         return
    
#     # Use Twilio's Say verb to actually speak the text
#     try:
#         call = twilio_client.calls(call_sid).update(
#             twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice">{text}</Say>
#   <Start>
#     <Stream url="wss://jean-know-acceptance-outputs.trycloudflare.com/twilio-stream" />
#   </Start>
#   <Pause length="3600"/>
# </Response>"""
#         )
#         print(f"🗣️ Speaking via TwiML: {text}")
#     except Exception as e:
#         print(f"❌ TwiML update failed: {e}")
#         # If TwiML update fails, call might have ended - clean up state
#         if "not in-progress" in str(e) or "Cannot redirect" in str(e):
#             print(f"🧹 Call {call_sid} ended, cleaning up state")
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#         print(f"🗣️ Fallback - Would speak: {text}")
    
#     # Wait for speech to complete
#     duration = estimate_speech_duration(text)
#     print(f"⏱️ Estimated speech duration: {duration:.1f} seconds")
#     await asyncio.sleep(duration)
    
#     if hangup:
#         print(f"👋 Call ending: {text}")
#         # End the call properly
#         try:
#             twilio_client.calls(call_sid).update(status='completed')
#         except Exception as e:
#             print(f"❌ Failed to end call: {e}")
#         # Clean up call state
#         if call_sid in call_states:
#             del call_states[call_sid]
#         if call_sid in conversation_states:
#             del conversation_states[call_sid]
#         if call_sid in active_websockets:
#             del active_websockets[call_sid]
        
#         # Schedule cleanup after call ends
#         asyncio.create_task(cleanup_after_delay())
#         return
    
#     # Check if call is still active after speech
#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} ended during speech")
#         return
    
#     # Transition to WAITING_INPUT to start listening for user response
#     call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#     print(f"🎤 Now WAITING_INPUT for call {call_sid}")

# async def process_university_query(call_sid: str, user_input: str):
#     """Process user query with Gemini for Chitkara University information"""
#     print(f"🤖 Processing query for call {call_sid}: {user_input}")
    
#     # Check if user wants to end conversation (only exact matches or clear endings)
#     user_lower = user_input.lower().strip()
    
#     # Remove punctuation for better matching
#     user_clean = user_lower.rstrip('.,!?')
    
#     end_phrases = ["no", "no thank you", "nothing", "that's it", "nah", "bye", "goodbye", "no more questions", "no thanks", "nothing else", "that's all", "i'm done", "finished", "end call"]
    
#     # Only end if the user input is clearly a goodbye (not just contains these words)
#     is_goodbye = (user_clean in end_phrases or 
#                   user_lower.startswith("no,") or 
#                   user_lower.startswith("no thank you") or
#                   user_lower.startswith("bye") or
#                   user_lower.startswith("goodbye") or
#                   user_lower.startswith("that's") or
#                   user_lower.startswith("nothing") or
#                   user_lower.startswith("i don't") or
#                   user_lower.startswith("i'm good") or
#                   "no more" in user_lower or
#                   "don't need" in user_lower)
    
#     if is_goodbye:
#         await speak_and_wait(call_sid, "Thank you for calling Chitkara University. Have a great day!", hangup=True)
#         return
    
#     # Initialize conversation history if not exists
#     if call_sid not in conversation_history:
#         conversation_history[call_sid] = []
    
#     # Build conversation context from history
#     conversation_context = ""
#     if conversation_history[call_sid]:
#         recent_history = conversation_history[call_sid][-6:]  # Last 3 Q&A pairs (6 items)
#         conversation_context = "\n\nPrevious conversation context:\n"
#         for i in range(0, len(recent_history), 2):
#             if i + 1 < len(recent_history):
#                 conversation_context += f"User previously asked: {recent_history[i]}\n"
#                 conversation_context += f"You responded: {recent_history[i+1]}\n"
    
#     # Create university-specific prompt with conversation context
#     university_prompt = f"""
#     You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{user_input}"
#     {conversation_context}
    
#     Provide a helpful, accurate, and concise response about Chitkara University. Use the conversation context to understand references like "it", "that course", "those documents", etc.
    
#     IMPORTANT: Keep your response very short - maximum 2 sentences only. Be direct and to the point.
#     """
    
#     try:
#         # Get response from Gemini with timeout
#         print(f"🔄 Calling Gemini API...")
#         response = await asyncio.wait_for(
#             asyncio.to_thread(lambda: llm.invoke(university_prompt).content),
#             timeout=15.0  # 15-second timeout
#         )
#         print(f"🤖 Gemini response: {response}")
        
#     except asyncio.TimeoutError:
#         print(f"⏰ Gemini API timeout after 15 seconds")
#         response = "I'm having trouble processing your request right now. Could you please repeat your question?"
#     except Exception as e:
#         print(f"❌ Gemini Error: {e}")
#         response = "I'm having a little trouble right now. Could you please repeat your question?"
    
#     # Store in conversation history (this runs for both success and error cases)
#     conversation_history[call_sid].append(user_input)
#     conversation_history[call_sid].append(response)
    
#     # Keep only last 10 items (5 Q&A pairs) to prevent memory bloat
#     if len(conversation_history[call_sid]) > 10:
#         conversation_history[call_sid] = conversation_history[call_sid][-10:]
    
#     # Speak the response
#     await speak_and_wait(call_sid, response)
    
#     # Reset silence count when user asks a question
#     if call_sid in conversation_states:
#         conversation_states[call_sid]['silence_count'] = 0
    
#     # After answering, ask if they want to know more with faster transition
#     follow_up = "Is there anything else you would like to know about Chitkara University?"
#     await speak_and_wait(call_sid, follow_up)
    
#     # Quick transition to listening (reduce wait time for follow-up)
#     if call_sid in call_states:
#         await asyncio.sleep(0.5)  # Brief pause to ensure TwiML is set
#         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#         print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")
    
#     # Increment conversation count to track engagement
#     if call_sid in conversation_states:
#         conversation_states[call_sid]['conversation_count'] += 1
#         print(f"🔢 User has asked {conversation_states[call_sid]['conversation_count']} questions - unlimited conversation!")

# @app.get("/", response_class=HTMLResponse)
# async def serve_home(request: Request):
#     """Serve home page"""
#     return templates.TemplateResponse("index.html", {"request": request})

# @app.post("/twiml", response_class=Response)
# async def generate_twiml():
#     """Generate TwiML for incoming calls"""
#     stream_url = "wss://jean-know-acceptance-outputs.trycloudflare.com/twilio-stream"
    
#     twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice">Hi! This is an AI agent from Chitkara University. How may I help you?</Say>
#   <Start>
#     <Stream url="{stream_url}" />
#   </Start>
#   <Pause length="3600"/>
# </Response>"""
    
#     return Response(content=twiml, media_type="application/xml")

# @app.websocket("/twilio-stream")
# async def twilio_websocket(websocket: WebSocket):
#     """Main WebSocket handler for Twilio audio streaming"""
#     await websocket.accept()
#     call_sid = None
#     deepgram_ws = None
#     cleanup_done = False
    
#     try:
#         # Connect to Deepgram
#         print(f"🔗 Connecting to Deepgram: {DEEPGRAM_URL}")
#         deepgram_ws = await websockets.connect(
#             DEEPGRAM_URL,
#             additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
#         )
#         print("✅ Connected to Deepgram successfully")
        
#         async def forward_audio_to_deepgram():
#             """Forward Twilio audio to Deepgram"""
#             nonlocal call_sid
#             while True:
#                 data = await websocket.receive_text()
#                 message = json.loads(data)
                
#                 if message["event"] == "start":
#                     call_sid = message["start"]["callSid"]
                    
#                     # If this call already has an active WebSocket, immediately close this duplicate
#                     if call_sid in active_websockets:
#                         print(f"❌ Duplicate connection for {call_sid} - closing immediately")
#                         return
                    
#                     # Register this WebSocket as the active one for this call
#                     active_websockets[call_sid] = websocket
#                     call_states[call_sid] = {'status': 'SPEAKING'}
#                     conversation_states[call_sid] = {'conversation_count': 0, 'silence_count': 0}
#                     conversation_history[call_sid] = []  # Initialize conversation memory
#                     print("=" * 50)
#                     print(f"📞 NEW CALL CONNECTED: {call_sid}")
#                     print("🎯 Server successfully handling new request!")
#                     print("=" * 50)
                    
#                     # Wait for initial greeting to finish, then transition to listening
#                     await asyncio.sleep(8.0)
#                     if call_sid in call_states:
#                         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#                         print(f"🎤 Ready for user input after greeting")
                
#                 elif message["event"] == "media":
#                     # Always forward audio to prevent Deepgram timeout
#                     payload = base64.b64decode(message["media"]["payload"])
#                     await deepgram_ws.send(payload)
                
#                 elif message["event"] == "stop":
#                     print(f"🛑 Call stopped: {call_sid}")
#                     cleanup_done = True
#                     # Quick cleanup and restart server
#                     if call_sid:
#                         call_states.pop(call_sid, None)
#                         conversation_states.pop(call_sid, None)
#                         active_websockets.pop(call_sid, None)
                    
#                     # Schedule cleanup after call stop
#                     asyncio.create_task(cleanup_after_delay())
#                     return
        
#         async def process_deepgram_transcripts():
#             """Process transcripts from Deepgram with timeout management"""
#             current_transcript = ""
#             input_timer = None
            
#             async def process_user_input():
#                 """Process accumulated transcript after timeout"""
#                 nonlocal current_transcript
#                 if call_sid and current_transcript.strip() and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                     print(f"💬 Processing user input: '{current_transcript}'")
                    
#                     # Set state to processing to prevent duplicate processing
#                     call_states[call_sid] = {'status': 'PROCESSING'}
                    
#                     # Process with Gemini
#                     await process_university_query(call_sid, current_transcript)
                    
#                     # Clear transcript for next input
#                     current_transcript = ""
#                 elif call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                     # User didn't say anything - check silence count before ending call
#                     silence_count = conversation_states.get(call_sid, {}).get('silence_count', 0)
                    
#                     if silence_count < 2:  # Ask again up to 2 times
#                         print(f"🤐 No user input detected (attempt {silence_count + 1}/3) - asking again")
#                         call_states[call_sid] = {'status': 'PROCESSING'}
#                         conversation_states[call_sid]['silence_count'] = silence_count + 1
#                         await speak_and_wait(call_sid, "Is there anything else you would like to know about Chitkara University?")
#                     else:
#                         # After 3 attempts, end the call politely
#                         print("🤐 No user input after 3 attempts - ending call politely")
#                         call_states[call_sid] = {'status': 'PROCESSING'}
#                         await speak_and_wait(call_sid, "It seems you don't have any more questions. Thank you for calling Chitkara University. Have a great day!", hangup=True)
#                 else:
#                     print(f"🔇 Ignoring transcript (wrong state or empty): '{current_transcript}' - State: {call_states.get(call_sid, {}).get('status')}")
            
#             async def start_input_timeout():
#                 """Start 20-second input timeout - if no response, end call politely"""
#                 try:
#                     await asyncio.sleep(20.0)  # 20-second timeout for user to respond
#                     if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                         print("⏰ 20-second timeout - user likely doesn't want to ask more questions")
#                         await process_user_input()
#                 except asyncio.CancelledError:
#                     pass
            
#             async def start_silence_timeout():
#                 """Start 6-second silence timeout (slightly longer for natural conversation)"""
#                 try:
#                     await asyncio.sleep(4.0)  # 6-second silence timeout
#                     if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT' and current_transcript.strip():
#                         print("🔇 4-second silence detected - processing current input")
#                         await process_user_input()
#                 except asyncio.CancelledError:
#                     pass
            
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     message_str = await deepgram_ws.recv()
#                     message = json.loads(message_str)
                    
#                     if message.get("is_final", False):
#                         transcript = message.get("channel", {}).get("alternatives", [{}])[0].get("transcript", "").strip()
                        
#                         if transcript and call_sid and call_sid in call_states:
#                             state = call_states.get(call_sid, {})
                            
#                             if state.get('status') == 'WAITING_INPUT':
#                                 if current_transcript:
#                                     current_transcript += " " + transcript
#                                 else:
#                                     current_transcript = transcript
#                                 print(f"📝 User said: '{transcript}' (Full: '{current_transcript}')")
                                
#                                 if input_timer:
#                                     input_timer.cancel()
                                
#                                 input_timer = asyncio.create_task(start_input_timeout())
#                                 silence_timer = asyncio.create_task(start_silence_timeout())
#                             else:
#                                 print(f"🔇 Ignoring transcript (AI busy - {state.get('status')}): '{transcript}'")
                
#                 except:
#                     break
        
#         async def keep_deepgram_alive():
#             """Send keep-alive messages to prevent Deepgram timeout"""
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     await asyncio.sleep(10)
#                     if cleanup_done or call_sid not in call_states:
#                         break
                    
#                     keep_alive_msg = json.dumps({"type": "KeepAlive"})
#                     await deepgram_ws.send(keep_alive_msg)
#                     print("💓 Keep-alive sent to Deepgram")
#                 except:
#                     break
        
#         # Run all tasks concurrently
#         tasks = [
#             asyncio.create_task(forward_audio_to_deepgram()),
#             asyncio.create_task(process_deepgram_transcripts()),
#             asyncio.create_task(keep_deepgram_alive())
#         ]
        
#         # Run tasks but exit immediately if cleanup_done
#         try:
#             if not cleanup_done:
#                 await asyncio.gather(*tasks, return_exceptions=True)
#         except:
#             pass
        
#         # Simple cleanup - only if not already done
#         if not cleanup_done and call_sid:
#             call_states.pop(call_sid, None)
#             conversation_states.pop(call_sid, None) 
#             active_websockets.pop(call_sid, None)
#             print(f"🧹 Cleaned up call {call_sid}")
    
#     except:
#         pass
    
#     finally:
#         # Minimal cleanup
#         if deepgram_ws:
#             try:
#                 await deepgram_ws.close()
#             except:
#                 pass

# if __name__ == "__main__":
#     import uvicorn
#     print("🚀 Starting Chitkara University AI Voice Assistant Server...")
#     print("📞 Server ready to handle new calls!")
#     uvicorn.run(app, host="0.0.0.0", port=8000)





#working fine 6-8-25

# import os
# import json
# import base64
# import asyncio
# import websockets
# import sys
# from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
# from fastapi.responses import HTMLResponse, Response
# from fastapi.templating import Jinja2Templates
# from dotenv import load_dotenv
# from twilio.rest import Client
# from langchain_google_genai import ChatGoogleGenerativeAI

# load_dotenv()

# app = FastAPI()
# templates = Jinja2Templates(directory="templates")

# # Environment Variables
# DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
# GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
# TWILIO_ACCOUNT_SID = os.getenv("twilio_sid")
# TWILIO_AUTH_TOKEN = os.getenv("twilio_token")

# # Initialize clients
# twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
# llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=GOOGLE_API_KEY)

# # Deepgram WebSocket URL with proper parameters
# DEEPGRAM_URL = "wss://api.deepgram.com/v1/listen?encoding=mulaw&sample_rate=8000&channels=1&model=nova-2&punctuate=true&interim_results=false&keepalive=true"

# # Global state management
# call_states = {}  # Track call states (SPEAKING/LISTENING/WAITING_INPUT)
# conversation_states = {}  # Track conversation flow
# conversation_history = {}  # Track conversation history for context
# active_websockets = {}  # Track active WebSocket connections per call
# cleanup_in_progress = False  # Prevent multiple cleanups

# def clean_all_state():
#     """Clean up all global state"""
#     global call_states, conversation_states, conversation_history, active_websockets, cleanup_in_progress
    
#     if cleanup_in_progress:
#         return  # Prevent multiple cleanups
    
#     cleanup_in_progress = True
#     call_states.clear()
#     conversation_states.clear()
#     conversation_history.clear()
#     active_websockets.clear()
#     print("=" * 60)
#     print("🧹 CALL ENDED - ALL STATE CLEANED UP")
#     print("🔄 SERVER RESET COMPLETE")
#     print("📞 READY FOR NEW CALLS!")
#     print("=" * 60)
#     cleanup_in_progress = False

# async def cleanup_after_delay():
#     """Wait a moment then clean up all state"""
#     await asyncio.sleep(3)  # Wait 3 seconds for cleanup
#     clean_all_state()

# def estimate_speech_duration(text: str, wpm=150) -> float:
#     """Estimate how long it takes to speak the text"""
#     word_count = len(text.split())
#     # Reduced buffer for faster response time
#     return (word_count / wpm) * 60 + 1.0  # Reduced from 3 to 1 second buffer

# async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
#     """Speak text via Twilio and manage state transitions"""
#     print(f"🔊 AI Speaking to {call_sid}: {text}")
    
#     # Check if call is still active
#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} no longer active, skipping speech")
#         return
    
#     # Set state to SPEAKING to prevent input processing
#     call_states[call_sid] = {'status': 'SPEAKING'}
    
#     # Check if call is still active on Twilio's side before updating
#     try:
#         # First check call status
#         call_info = twilio_client.calls(call_sid).fetch()
#         if call_info.status not in ['in-progress', 'ringing']:
#             print(f"⚠️ Call {call_sid} not in-progress (status: {call_info.status}), skipping TwiML update")
#             # Clean up our state since call ended
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#     except Exception as e:
#         print(f"❌ Failed to check call status: {e}")
#         return
    
#     # Use Twilio's Say verb to actually speak the text
#     try:
#         call = twilio_client.calls(call_sid).update(
#             twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice">{text}</Say>
#   <Pause length="3600"/>
# </Response>"""
#         )
#         print(f"🗣️ Speaking via TwiML: {text}")
#     except Exception as e:
#         print(f"❌ TwiML update failed: {e}")
#         # If TwiML update fails, call might have ended - clean up state
#         if "not in-progress" in str(e) or "Cannot redirect" in str(e):
#             print(f"🧹 Call {call_sid} ended, cleaning up state")
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#         print(f"🗣️ Fallback - Would speak: {text}")
    
#     # Wait for speech to complete
#     duration = estimate_speech_duration(text)
#     print(f"⏱️ Estimated speech duration: {duration:.1f} seconds")
#     await asyncio.sleep(duration)
    
#     if hangup:
#         print(f"👋 Call ending: {text}")
#         # End the call properly
#         try:
#             twilio_client.calls(call_sid).update(status='completed')
#         except Exception as e:
#             print(f"❌ Failed to end call: {e}")
#         # Clean up call state
#         if call_sid in call_states:
#             del call_states[call_sid]
#         if call_sid in conversation_states:
#             del conversation_states[call_sid]
#         if call_sid in active_websockets:
#             del active_websockets[call_sid]
        
#         # Schedule cleanup after call ends
#         asyncio.create_task(cleanup_after_delay())
#         return
    
#     # Check if call is still active after speech
#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} ended during speech")
#         return
    
#     # Transition to WAITING_INPUT to start listening for user response
#     call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#     print(f"🎤 Now WAITING_INPUT for call {call_sid}")

# async def process_university_query(call_sid: str, user_input: str):
#     """Process user query with Gemini for Chitkara University information"""
#     print(f"🤖 Processing query for call {call_sid}: {user_input}")
    
#     # Check if user wants to end conversation (only exact matches or clear endings)
#     user_lower = user_input.lower().strip()
    
#     # Remove punctuation for better matching
#     user_clean = user_lower.rstrip('.,!?')
    
#     end_phrases = ["no", "no thank you", "nothing", "that's it", "nah", "bye", "goodbye", "no more questions", "no thanks", "nothing else", "that's all", "i'm done", "finished", "end call"]
    
#     # Only end if the user input is clearly a goodbye (not just contains these words)
#     is_goodbye = (user_clean in end_phrases or 
#                   user_lower.startswith("no,") or 
#                   user_lower.startswith("no thank you") or
#                   user_lower.startswith("bye") or
#                   user_lower.startswith("goodbye") or
#                   user_lower.startswith("that's") or
#                   user_lower.startswith("nothing") or
#                   user_lower.startswith("i don't") or
#                   user_lower.startswith("i'm good") or
#                   "no more" in user_lower or
#                   "don't need" in user_lower)
    
#     if is_goodbye:
#         await speak_and_wait(call_sid, "Thank you for calling Chitkara University. Have a great day!", hangup=True)
#         return
    
#     # Initialize conversation history if not exists
#     if call_sid not in conversation_history:
#         conversation_history[call_sid] = []
    
#     # Build conversation context from history
#     conversation_context = ""
#     if conversation_history[call_sid]:
#         recent_history = conversation_history[call_sid][-6:]  # Last 3 Q&A pairs (6 items)
#         conversation_context = "\n\nPrevious conversation context:\n"
#         for i in range(0, len(recent_history), 2):
#             if i + 1 < len(recent_history):
#                 conversation_context += f"User previously asked: {recent_history[i]}\n"
#                 conversation_context += f"You responded: {recent_history[i+1]}\n"
    
#     # Create university-specific prompt with conversation context
#     university_prompt = f"""
#     You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{user_input}"
#     {conversation_context}
    
#     Provide a helpful, accurate, and concise response about Chitkara University. Use the conversation context to understand references like "it", "that course", "those documents", etc.
    
#     IMPORTANT: Keep your response very short - maximum 2 sentences only. Be direct and to the point.
#     """
    
#     try:
#         # Get response from Gemini with timeout
#         print(f"🔄 Calling Gemini API...")
#         response = await asyncio.wait_for(
#             asyncio.to_thread(lambda: llm.invoke(university_prompt).content),
#             timeout=15.0  # 15-second timeout
#         )
#         print(f"🤖 Gemini response: {response}")
        
#     except asyncio.TimeoutError:
#         print(f"⏰ Gemini API timeout after 15 seconds")
#         response = "I'm having trouble processing your request right now. Could you please repeat your question?"
#     except Exception as e:
#         print(f"❌ Gemini Error: {e}")
#         response = "I'm having a little trouble right now. Could you please repeat your question?"
    
#     # Store in conversation history (this runs for both success and error cases)
#     conversation_history[call_sid].append(user_input)
#     conversation_history[call_sid].append(response)
    
#     # Keep only last 10 items (5 Q&A pairs) to prevent memory bloat
#     if len(conversation_history[call_sid]) > 10:
#         conversation_history[call_sid] = conversation_history[call_sid][-10:]
    
#     # Speak the response
#     await speak_and_wait(call_sid, response)
    
#     # Reset silence count when user asks a question
#     if call_sid in conversation_states:
#         conversation_states[call_sid]['silence_count'] = 0
    
#     # After answering, ask if they want to know more with faster transition
#     follow_up = "Is there anything else you would like to know about Chitkara University?"
#     await speak_and_wait(call_sid, follow_up)
    
#     # Quick transition to listening (reduce wait time for follow-up)
#     if call_sid in call_states:
#         await asyncio.sleep(0.5)  # Brief pause to ensure TwiML is set
#         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#         print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")
    
#     # Increment conversation count to track engagement
#     if call_sid in conversation_states:
#         conversation_states[call_sid]['conversation_count'] += 1
#         print(f"🔢 User has asked {conversation_states[call_sid]['conversation_count']} questions - unlimited conversation!")

# @app.get("/", response_class=HTMLResponse)
# async def serve_home(request: Request):
#     """Serve home page"""
#     return templates.TemplateResponse("index.html", {"request": request})

# @app.post("/twiml", response_class=Response)
# async def generate_twiml():
#     """Generate TwiML for incoming calls"""
#     stream_url = "wss://dennis-computer-arizona-columbus.trycloudflare.com/twilio-stream"
    
#     twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice">Hi! This is an AI agent from Chitkara University. How may I help you?</Say>
#   <Start>
#     <Stream url="{stream_url}" />
#   </Start>
#   <Pause length="3600"/>
# </Response>"""
    
#     return Response(content=twiml, media_type="application/xml")

# @app.websocket("/twilio-stream")
# async def twilio_websocket(websocket: WebSocket):
#     """Main WebSocket handler for Twilio audio streaming"""
#     await websocket.accept()
#     call_sid = None
#     deepgram_ws = None
#     cleanup_done = False
    
#     try:
#         # Connect to Deepgram
#         print(f"🔗 Connecting to Deepgram: {DEEPGRAM_URL}")
#         deepgram_ws = await websockets.connect(
#             DEEPGRAM_URL,
#             additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
#         )
#         print("✅ Connected to Deepgram successfully")
        
#         async def forward_audio_to_deepgram():
#             """Forward Twilio audio to Deepgram"""
#             nonlocal call_sid
#             while True:
#                 data = await websocket.receive_text()
#                 message = json.loads(data)
                
#                 if message["event"] == "start":
#                     call_sid = message["start"]["callSid"]
                    
#                     # If this call already has an active WebSocket, immediately close this duplicate
#                     if call_sid in active_websockets:
#                         print(f"❌ Duplicate connection for {call_sid} - closing immediately")
#                         return
                    
#                     # Register this WebSocket as the active one for this call
#                     active_websockets[call_sid] = websocket
#                     call_states[call_sid] = {'status': 'SPEAKING'}
#                     conversation_states[call_sid] = {'conversation_count': 0, 'silence_count': 0}
#                     conversation_history[call_sid] = []  # Initialize conversation memory
#                     print("=" * 50)
#                     print(f"📞 NEW CALL CONNECTED: {call_sid}")
#                     print("🎯 Server successfully handling new request!")
#                     print("=" * 50)
                    
#                     # Wait for initial greeting to finish, then transition to listening
#                     await asyncio.sleep(8.0)
#                     if call_sid in call_states:
#                         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#                         print(f"🎤 Ready for user input after greeting")
                
#                 elif message["event"] == "media":
#                     # Always forward audio to prevent Deepgram timeout
#                     payload = base64.b64decode(message["media"]["payload"])
#                     await deepgram_ws.send(payload)
                
#                 elif message["event"] == "stop":
#                     print(f"🛑 Call stopped: {call_sid}")
#                     cleanup_done = True
#                     # Quick cleanup and restart server
#                     if call_sid:
#                         call_states.pop(call_sid, None)
#                         conversation_states.pop(call_sid, None)
#                         active_websockets.pop(call_sid, None)
                    
#                     # Schedule cleanup after call stop
#                     asyncio.create_task(cleanup_after_delay())
#                     return
        
#         async def process_deepgram_transcripts():
#             """Process transcripts from Deepgram with timeout management"""
#             current_transcript = ""
#             input_timer = None
            
#             async def process_user_input():
#                 """Process accumulated transcript after timeout"""
#                 nonlocal current_transcript
#                 if call_sid and current_transcript.strip() and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                     print(f"💬 Processing user input: '{current_transcript}'")
                    
#                     # Set state to processing to prevent duplicate processing
#                     call_states[call_sid] = {'status': 'PROCESSING'}
                    
#                     # Process with Gemini
#                     await process_university_query(call_sid, current_transcript)
                    
#                     # Clear transcript for next input
#                     current_transcript = ""
#                 elif call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                     # User didn't say anything - check silence count before ending call
#                     silence_count = conversation_states.get(call_sid, {}).get('silence_count', 0)
                    
#                     if silence_count < 2:  # Ask again up to 2 times
#                         print(f"🤐 No user input detected (attempt {silence_count + 1}/3) - asking again")
#                         call_states[call_sid] = {'status': 'PROCESSING'}
#                         conversation_states[call_sid]['silence_count'] = silence_count + 1
#                         await speak_and_wait(call_sid, "Is there anything else you would like to know about Chitkara University?")
#                     else:
#                         # After 2 attempts with no input, end the call
#                         print("🤐 No response detected after 2 attempts - ending call")
#                         call_states[call_sid] = {'status': 'PROCESSING'}
#                         await speak_and_wait(call_sid, "No response detected. Goodbye.", hangup=True)
#                 else:
#                     print(f"🔇 Ignoring transcript (wrong state or empty): '{current_transcript}' - State: {call_states.get(call_sid, {}).get('status')}")
            
#             async def start_input_timeout():
#                 """Start 20-second input timeout - if no response, end call politely"""
#                 try:
#                     await asyncio.sleep(20.0)  # 20-second timeout for user to respond
#                     if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                         print("⏰ 20-second timeout - user likely doesn't want to ask more questions")
#                         await process_user_input()
#                 except asyncio.CancelledError:
#                     pass
            
#             async def start_silence_timeout():
#                 """Start 6-second silence timeout (slightly longer for natural conversation)"""
#                 try:
#                     await asyncio.sleep(4.0)  # 6-second silence timeout
#                     if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT' and current_transcript.strip():
#                         print("🔇 4-second silence detected - processing current input")
#                         await process_user_input()
#                 except asyncio.CancelledError:
#                     pass
            
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     message_str = await deepgram_ws.recv()
#                     message = json.loads(message_str)
                    
#                     if message.get("is_final", False):
#                         transcript = message.get("channel", {}).get("alternatives", [{}])[0].get("transcript", "").strip()
                        
#                         if transcript and call_sid and call_sid in call_states:
#                             state = call_states.get(call_sid, {})
                            
#                             if state.get('status') == 'WAITING_INPUT':
#                                 if current_transcript:
#                                     current_transcript += " " + transcript
#                                 else:
#                                     current_transcript = transcript
#                                 print(f"📝 User said: '{transcript}' (Full: '{current_transcript}')")
                                
#                                 if input_timer:
#                                     input_timer.cancel()
                                
#                                 input_timer = asyncio.create_task(start_input_timeout())
#                                 silence_timer = asyncio.create_task(start_silence_timeout())
#                             else:
#                                 print(f"🔇 Ignoring transcript (AI busy - {state.get('status')}): '{transcript}'")
                
#                 except:
#                     break
        
#         async def keep_deepgram_alive():
#             """Send keep-alive messages to prevent Deepgram timeout"""
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     await asyncio.sleep(10)
#                     if cleanup_done or call_sid not in call_states:
#                         break
                    
#                     keep_alive_msg = json.dumps({"type": "KeepAlive"})
#                     await deepgram_ws.send(keep_alive_msg)
#                     print("💓 Keep-alive sent to Deepgram")
#                 except:
#                     break
        
#         # Run all tasks concurrently
#         tasks = [
#             asyncio.create_task(forward_audio_to_deepgram()),
#             asyncio.create_task(process_deepgram_transcripts()),
#             asyncio.create_task(keep_deepgram_alive())
#         ]
        
#         # Run tasks but exit immediately if cleanup_done
#         try:
#             if not cleanup_done:
#                 await asyncio.gather(*tasks, return_exceptions=True)
#         except:
#             pass
        
#         # Simple cleanup - only if not already done
#         if not cleanup_done and call_sid:
#             call_states.pop(call_sid, None)
#             conversation_states.pop(call_sid, None) 
#             active_websockets.pop(call_sid, None)
#             print(f"🧹 Cleaned up call {call_sid}")
    
#     except:
#         pass
    
#     finally:
#         # Minimal cleanup
#         if deepgram_ws:
#             try:
#                 await deepgram_ws.close()
#             except:
#                 pass

# if __name__ == "__main__":
#     import uvicorn
#     print("🚀 Starting Chitkara University AI Voice Assistant Server...")
#     print("📞 Server ready to handle new calls!")
#     uvicorn.run(app, host="0.0.0.0", port=8000)





# // before dividing but there silence detection is not working properly
# import os
# import json
# import base64
# import asyncio
# import websockets
# import sys
# from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
# from fastapi.responses import HTMLResponse, Response
# from fastapi.templating import Jinja2Templates
# from dotenv import load_dotenv
# from twilio.rest import Client
# from langchain_google_genai import ChatGoogleGenerativeAI

# load_dotenv()

# app = FastAPI()
# templates = Jinja2Templates(directory="templates")

# # Environment Variables
# DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
# GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
# TWILIO_ACCOUNT_SID = os.getenv("twilio_sid")
# TWILIO_AUTH_TOKEN = os.getenv("twilio_token")

# # Initialize clients
# twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
# llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=GOOGLE_API_KEY)

# # Deepgram WebSocket URL with proper parameters
# DEEPGRAM_URL = "wss://api.deepgram.com/v1/listen?encoding=mulaw&sample_rate=8000&channels=1&model=nova-2&punctuate=true&interim_results=false&keepalive=true"

# # Global state management
# call_states = {}  # Track call states (SPEAKING/LISTENING/WAITING_INPUT)
# conversation_states = {}  # Track conversation flow
# conversation_history = {}  # Track conversation history for context
# active_websockets = {}  # Track active WebSocket connections per call
# cleanup_in_progress = False  # Prevent multiple cleanups

# def clean_all_state():
#     """Clean up all global state"""
#     global call_states, conversation_states, conversation_history, active_websockets, cleanup_in_progress
    
#     if cleanup_in_progress:
#         return  # Prevent multiple cleanups
    
#     cleanup_in_progress = True
#     call_states.clear()
#     conversation_states.clear()
#     conversation_history.clear()
#     active_websockets.clear()
#     print("=" * 60)
#     print("🧹 CALL ENDED - ALL STATE CLEANED UP")
#     print("🔄 SERVER RESET COMPLETE")
#     print("📞 READY FOR NEW CALLS!")
#     print("=" * 60)
#     cleanup_in_progress = False

# async def cleanup_after_delay():
#     """Wait a moment then clean up all state"""
#     await asyncio.sleep(3)  # Wait 3 seconds for cleanup
#     clean_all_state()

# def estimate_speech_duration(text: str, wpm=150) -> float:
#     """Estimate how long it takes to speak the text"""
#     word_count = len(text.split())
#     # Reduced buffer for faster response time
#     return (word_count / wpm) * 60 + 1.0  # Reduced from 3 to 1 second buffer

# async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
#     """Speak text via Twilio and manage state transitions"""
#     print(f"🔊 AI Speaking to {call_sid}: {text}")
    
#     # Check if call is still active
#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} no longer active, skipping speech")
#         return
    
#     # Set state to SPEAKING to prevent input processing
#     call_states[call_sid] = {'status': 'SPEAKING'}
    
#     # Check if call is still active on Twilio's side before updating
#     try:
#         # First check call status
#         call_info = twilio_client.calls(call_sid).fetch()
#         if call_info.status not in ['in-progress', 'ringing']:
#             print(f"⚠️ Call {call_sid} not in-progress (status: {call_info.status}), skipping TwiML update")
#             # Clean up our state since call ended
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#     except Exception as e:
#         print(f"❌ Failed to check call status: {e}")
#         return
    
#     # Use Twilio's Say verb to actually speak the text
#     try:
#         call = twilio_client.calls(call_sid).update(
#             twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice">{text}</Say>
#   <Pause length="3600"/>
# </Response>"""
#         )
#         print(f"🗣️ Speaking via TwiML: {text}")
#     except Exception as e:
#         print(f"❌ TwiML update failed: {e}")
#         # If TwiML update fails, call might have ended - clean up state
#         if "not in-progress" in str(e) or "Cannot redirect" in str(e):
#             print(f"🧹 Call {call_sid} ended, cleaning up state")
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#         print(f"🗣️ Fallback - Would speak: {text}")
    
#     # Wait for speech to complete
#     duration = estimate_speech_duration(text)
#     print(f"⏱️ Estimated speech duration: {duration:.1f} seconds")
#     await asyncio.sleep(duration)
    
#     if hangup:
#         print(f"👋 Call ending: {text}")
#         # End the call properly
#         try:
#             twilio_client.calls(call_sid).update(status='completed')
#         except Exception as e:
#             print(f"❌ Failed to end call: {e}")
#         # Clean up call state
#         if call_sid in call_states:
#             del call_states[call_sid]
#         if call_sid in conversation_states:
#             del conversation_states[call_sid]
#         if call_sid in active_websockets:
#             del active_websockets[call_sid]
        
#         # Schedule cleanup after call ends
#         asyncio.create_task(cleanup_after_delay())
#         return
    
#     # Check if call is still active after speech
#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} ended during speech")
#         return
    
#     # Transition to WAITING_INPUT to start listening for user response
#     call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#     print(f"🎤 Now WAITING_INPUT for call {call_sid}")

# async def process_university_query(call_sid: str, user_input: str):
#     """Process user query with Gemini for Chitkara University information"""
#     print(f"🤖 Processing query for call {call_sid}: {user_input}")
    
#     # Check if user wants to end conversation (only exact matches or clear endings)
#     user_lower = user_input.lower().strip()
    
#     # Remove punctuation for better matching
#     user_clean = user_lower.rstrip('.,!?')
    
#     end_phrases = ["no", "no thank you", "nothing", "that's it", "nah", "bye", "goodbye", "no more questions", "no thanks", "nothing else", "that's all", "i'm done", "finished", "end call"]
    
#     # Only end if the user input is clearly a goodbye (not just contains these words)
#     is_goodbye = (user_clean in end_phrases or 
#                   user_lower.startswith("no,") or 
#                   user_lower.startswith("no thank you") or
#                   user_lower.startswith("bye") or
#                   user_lower.startswith("goodbye") or
#                   user_lower.startswith("that's") or
#                   user_lower.startswith("nothing") or
#                   user_lower.startswith("i don't") or
#                   user_lower.startswith("i'm good") or
#                   "no more" in user_lower or
#                   "don't need" in user_lower)
    
#     if is_goodbye:
#         await speak_and_wait(call_sid, "Thank you for calling Chitkara University. Have a great day!", hangup=True)
#         return
    
#     # Initialize conversation history if not exists
#     if call_sid not in conversation_history:
#         conversation_history[call_sid] = []
    
#     # Build conversation context from history
#     conversation_context = ""
#     if conversation_history[call_sid]:
#         recent_history = conversation_history[call_sid][-6:]  # Last 3 Q&A pairs (6 items)
#         conversation_context = "\n\nPrevious conversation context:\n"
#         for i in range(0, len(recent_history), 2):
#             if i + 1 < len(recent_history):
#                 conversation_context += f"User previously asked: {recent_history[i]}\n"
#                 conversation_context += f"You responded: {recent_history[i+1]}\n"
    
#     # Create university-specific prompt with conversation context
#     university_prompt = f"""
#     You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{user_input}"
#     {conversation_context}
    
#     Provide a helpful, accurate, and concise response about Chitkara University. Use the conversation context to understand references like "it", "that course", "those documents", etc.
    
#     IMPORTANT: Keep your response very short - maximum 2 sentences only. Be direct and to the point.
#     """
    
#     try:
#         # Get response from Gemini with timeout
#         print(f"🔄 Calling Gemini API...")
#         response = await asyncio.wait_for(
#             asyncio.to_thread(lambda: llm.invoke(university_prompt).content),
#             timeout=15.0  # 15-second timeout
#         )
#         print(f"🤖 Gemini response: {response}")
        
#     except asyncio.TimeoutError:
#         print(f"⏰ Gemini API timeout after 15 seconds")
#         response = "I'm having trouble processing your request right now. Could you please repeat your question?"
#     except Exception as e:
#         print(f"❌ Gemini Error: {e}")
#         response = "I'm having a little trouble right now. Could you please repeat your question?"
    
#     # Store in conversation history (this runs for both success and error cases)
#     conversation_history[call_sid].append(user_input)
#     conversation_history[call_sid].append(response)
    
#     # Keep only last 10 items (5 Q&A pairs) to prevent memory bloat
#     if len(conversation_history[call_sid]) > 10:
#         conversation_history[call_sid] = conversation_history[call_sid][-10:]
    
#     # Speak the response
#     await speak_and_wait(call_sid, response)
    
#     # Reset silence count when user asks a question
#     if call_sid in conversation_states:
#         conversation_states[call_sid]['silence_count'] = 0
    
#     # After answering, ask if they want to know more with faster transition
#     follow_up = "Is there anything else you would like to know about Chitkara University?"
#     await speak_and_wait(call_sid, follow_up)
    
#     # Quick transition to listening (reduce wait time for follow-up)
#     if call_sid in call_states:
#         await asyncio.sleep(0.5)  # Brief pause to ensure TwiML is set
#         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#         print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")
    
#     # Increment conversation count to track engagement
#     if call_sid in conversation_states:
#         conversation_states[call_sid]['conversation_count'] += 1
#         print(f"🔢 User has asked {conversation_states[call_sid]['conversation_count']} questions - unlimited conversation!")

# @app.get("/", response_class=HTMLResponse)
# async def serve_home(request: Request):
#     """Serve home page"""
#     return templates.TemplateResponse("index.html", {"request": request})

# @app.post("/twiml", response_class=Response)
# async def generate_twiml():
#     """Generate TwiML for incoming calls"""
#     stream_url = "wss://concern-babe-oct-logo.trycloudflare.com/twilio-stream"
    
#     twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice">Hi! This is an AI agent from Chitkara University. How may I help you?</Say>
#   <Start>
#     <Stream url="{stream_url}" />
#   </Start>
#   <Pause length="3600"/>
# </Response>"""
    
#     return Response(content=twiml, media_type="application/xml")

# @app.websocket("/twilio-stream")
# async def twilio_websocket(websocket: WebSocket):
#     """Main WebSocket handler for Twilio audio streaming"""
#     await websocket.accept()
#     call_sid = None
#     deepgram_ws = None
#     cleanup_done = False
    
#     try:
#         # Connect to Deepgram
#         print(f"🔗 Connecting to Deepgram: {DEEPGRAM_URL}")
#         deepgram_ws = await websockets.connect(
#             DEEPGRAM_URL,
#             additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
#         )
#         print("✅ Connected to Deepgram successfully")
        
#         async def forward_audio_to_deepgram():
#             """Forward Twilio audio to Deepgram"""
#             nonlocal call_sid
#             while True:
#                 data = await websocket.receive_text()
#                 message = json.loads(data)
                
#                 if message["event"] == "start":
#                     call_sid = message["start"]["callSid"]
                    
#                     # If this call already has an active WebSocket, immediately close this duplicate
#                     if call_sid in active_websockets:
#                         print(f"❌ Duplicate connection for {call_sid} - closing immediately")
#                         return
                    
#                     # Register this WebSocket as the active one for this call
#                     active_websockets[call_sid] = websocket
#                     call_states[call_sid] = {'status': 'SPEAKING'}
#                     conversation_states[call_sid] = {'conversation_count': 0, 'silence_count': 0}
#                     conversation_history[call_sid] = []  # Initialize conversation memory
#                     print("=" * 50)
#                     print(f"📞 NEW CALL CONNECTED: {call_sid}")
#                     print("🎯 Server successfully handling new request!")
#                     print("=" * 50)
                    
#                     # Wait for initial greeting to finish, then transition to listening
#                     await asyncio.sleep(8.0)
#                     if call_sid in call_states:
#                         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#                         print(f"🎤 Ready for user input after greeting")
                
#                 elif message["event"] == "media":
#                     # Always forward audio to prevent Deepgram timeout
#                     payload = base64.b64decode(message["media"]["payload"])
#                     await deepgram_ws.send(payload)
                
#                 elif message["event"] == "stop":
#                     print(f"🛑 Call stopped: {call_sid}")
#                     cleanup_done = True
#                     # Quick cleanup and restart server
#                     if call_sid:
#                         call_states.pop(call_sid, None)
#                         conversation_states.pop(call_sid, None)
#                         active_websockets.pop(call_sid, None)
                    
#                     # Schedule cleanup after call stop
#                     asyncio.create_task(cleanup_after_delay())
#                     return
        
#         async def process_deepgram_transcripts():
#             """Process transcripts from Deepgram with timeout management"""
#             current_transcript = ""
#             input_timer = None
            
#             async def process_user_input():
#                 """Process accumulated transcript after timeout"""
#                 nonlocal current_transcript
#                 if call_sid and current_transcript.strip() and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                     print(f"💬 Processing user input: '{current_transcript}'")
                    
#                     # Set state to processing to prevent duplicate processing
#                     call_states[call_sid] = {'status': 'PROCESSING'}
                    
#                     # Process with Gemini
#                     await process_university_query(call_sid, current_transcript)
                    
#                     # Clear transcript for next input
#                     current_transcript = ""
#                 elif call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                     # User didn't say anything - check silence count before ending call
#                     silence_count = conversation_states.get(call_sid, {}).get('silence_count', 0)
                    
#                     if silence_count < 2:  # Ask again up to 2 times
#                         print(f"🤐 No user input detected (attempt {silence_count + 1}/3) - asking again")
#                         call_states[call_sid] = {'status': 'PROCESSING'}
#                         conversation_states[call_sid]['silence_count'] = silence_count + 1
#                         await speak_and_wait(call_sid, "Is there anything else you would like to know about Chitkara University?")
#                     else:
#                         # After 2 attempts with no input, end the call
#                         print("🤐 No response detected after 2 attempts - ending call")
#                         call_states[call_sid] = {'status': 'PROCESSING'}
#                         await speak_and_wait(call_sid, "No response detected. Goodbye.", hangup=True)
#                 else:
#                     print(f"🔇 Ignoring transcript (wrong state or empty): '{current_transcript}' - State: {call_states.get(call_sid, {}).get('status')}")
            
#             async def start_input_timeout():
#                 """Start 20-second input timeout - if no response, end call politely"""
#                 try:
#                     await asyncio.sleep(20.0)  # 20-second timeout for user to respond
#                     if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                         print("⏰ 20-second timeout - user likely doesn't want to ask more questions")
#                         await process_user_input()
#                 except asyncio.CancelledError:
#                     pass
            
#             async def start_silence_timeout():
#                 """Start 6-second silence timeout (slightly longer for natural conversation)"""
#                 try:
#                     await asyncio.sleep(4.0)  # 6-second silence timeout
#                     if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT' and current_transcript.strip():
#                         print("🔇 4-second silence detected - processing current input")
#                         await process_user_input()
#                 except asyncio.CancelledError:
#                     pass
            
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     message_str = await deepgram_ws.recv()
#                     message = json.loads(message_str)
                    
#                     if message.get("is_final", False):
#                         transcript = message.get("channel", {}).get("alternatives", [{}])[0].get("transcript", "").strip()
                        
#                         if transcript and call_sid and call_sid in call_states:
#                             state = call_states.get(call_sid, {})
                            
#                             if state.get('status') == 'WAITING_INPUT':
#                                 if current_transcript:
#                                     current_transcript += " " + transcript
#                                 else:
#                                     current_transcript = transcript
#                                 print(f"📝 User said: '{transcript}' (Full: '{current_transcript}')")
                                
#                                 if input_timer:
#                                     input_timer.cancel()
                                
#                                 input_timer = asyncio.create_task(start_input_timeout())
#                                 silence_timer = asyncio.create_task(start_silence_timeout())
#                             else:
#                                 print(f"🔇 Ignoring transcript (AI busy - {state.get('status')}): '{transcript}'")
                
#                 except:
#                     break
        
#         async def keep_deepgram_alive():
#             """Send keep-alive messages to prevent Deepgram timeout"""
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     await asyncio.sleep(10)
#                     if cleanup_done or call_sid not in call_states:
#                         break
                    
#                     keep_alive_msg = json.dumps({"type": "KeepAlive"})
#                     await deepgram_ws.send(keep_alive_msg)
#                     print("💓 Keep-alive sent to Deepgram")
#                 except:
#                     break
        
#         # Run all tasks concurrently
#         tasks = [
#             asyncio.create_task(forward_audio_to_deepgram()),
#             asyncio.create_task(process_deepgram_transcripts()),
#             asyncio.create_task(keep_deepgram_alive())
#         ]
        
#         # Run tasks but exit immediately if cleanup_done
#         try:
#             if not cleanup_done:
#                 await asyncio.gather(*tasks, return_exceptions=True)
#         except:
#             pass
        
#         # Simple cleanup - only if not already done
#         if not cleanup_done and call_sid:
#             call_states.pop(call_sid, None)
#             conversation_states.pop(call_sid, None) 
#             active_websockets.pop(call_sid, None)
#             print(f"🧹 Cleaned up call {call_sid}")
    
#     except:
#         pass
    
#     finally:
#         # Minimal cleanup
#         if deepgram_ws:
#             try:
#                 await deepgram_ws.close()
#             except:
#                 pass

# if __name__ == "__main__":
#     import uvicorn
#     print("🚀 Starting Chitkara University AI Voice Assistant Server...")
#     print("📞 Server ready to handle new calls!")
#     uvicorn.run(app, host="0.0.0.0", port=8000)





# if hello.py does not work try this

# import os
# import json
# import base64
# import asyncio
# import websockets
# import sys
# from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
# from fastapi.responses import HTMLResponse, Response
# from fastapi.templating import Jinja2Templates
# from dotenv import load_dotenv
# from twilio.rest import Client
# from langchain_google_genai import ChatGoogleGenerativeAI

# load_dotenv()

# app = FastAPI()
# templates = Jinja2Templates(directory="templates")

# # Environment Variables
# DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
# GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
# TWILIO_ACCOUNT_SID = os.getenv("twilio_sid")
# TWILIO_AUTH_TOKEN = os.getenv("twilio_token")

# # Initialize clients
# twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
# llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=GOOGLE_API_KEY)

# # Deepgram WebSocket URL with proper parameters
# DEEPGRAM_URL = "wss://api.deepgram.com/v1/listen?encoding=mulaw&sample_rate=8000&channels=1&model=nova-2&punctuate=true&interim_results=false&keepalive=true"

# # Global state management
# call_states = {}  # Track call states (SPEAKING/LISTENING/WAITING_INPUT)
# conversation_states = {}  # Track conversation flow
# conversation_history = {}  # Track conversation history for context
# active_websockets = {}  # Track active WebSocket connections per call
# cleanup_in_progress = False  # Prevent multiple cleanups

# def clean_all_state():
#     """Clean up all global state"""
#     global call_states, conversation_states, conversation_history, active_websockets, cleanup_in_progress
    
#     if cleanup_in_progress:
#         return  # Prevent multiple cleanups
    
#     cleanup_in_progress = True
#     call_states.clear()
#     conversation_states.clear()
#     conversation_history.clear()
#     active_websockets.clear()
#     print("=" * 60)
#     print("🧹 CALL ENDED - ALL STATE CLEANED UP")
#     print("🔄 SERVER RESET COMPLETE")
#     print("📞 READY FOR NEW CALLS!")
#     print("=" * 60)
#     cleanup_in_progress = False

# async def cleanup_after_delay():
#     """Wait a moment then clean up all state"""
#     await asyncio.sleep(3)  # Wait 3 seconds for cleanup
#     clean_all_state()

# def estimate_speech_duration(text: str, wpm=150) -> float:
#     """Estimate how long it takes to speak the text"""
#     word_count = len(text.split())
#     # Reduced buffer for faster response time
#     return (word_count / wpm) * 60 + 1.0  # Reduced from 3 to 1 second buffer

# async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
#     """Speak text via Twilio and manage state transitions"""
#     print(f"🔊 AI Speaking to {call_sid}: {text}")
    
#     # Check if call is still active
#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} no longer active, skipping speech")
#         return
    
#     # Set state to SPEAKING to prevent input processing
#     call_states[call_sid] = {'status': 'SPEAKING'}
    
#     # Check if call is still active on Twilio's side before updating
#     try:
#         # First check call status
#         call_info = twilio_client.calls(call_sid).fetch()
#         if call_info.status not in ['in-progress', 'ringing']:
#             print(f"⚠️ Call {call_sid} not in-progress (status: {call_info.status}), skipping TwiML update")
#             # Clean up our state since call ended
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#     except Exception as e:
#         print(f"❌ Failed to check call status: {e}")
#         return
    
#     # Use Twilio's Say verb to actually speak the text
#     try:
#         call = twilio_client.calls(call_sid).update(
#             twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice">{text}</Say>
#   <Pause length="3600"/>
# </Response>"""
#         )
#         print(f"🗣️ Speaking via TwiML: {text}")
#     except Exception as e:
#         print(f"❌ TwiML update failed: {e}")
#         # If TwiML update fails, call might have ended - clean up state
#         if "not in-progress" in str(e) or "Cannot redirect" in str(e):
#             print(f"🧹 Call {call_sid} ended, cleaning up state")
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#         print(f"🗣️ Fallback - Would speak: {text}")
    
#     # Wait for speech to complete
#     duration = estimate_speech_duration(text)
#     print(f"⏱️ Estimated speech duration: {duration:.1f} seconds")
#     await asyncio.sleep(duration)
    
#     if hangup:
#         print(f"👋 Call ending: {text}")
#         # End the call properly
#         try:
#             twilio_client.calls(call_sid).update(status='completed')
#         except Exception as e:
#             print(f"❌ Failed to end call: {e}")
#         # Clean up call state
#         if call_sid in call_states:
#             del call_states[call_sid]
#         if call_sid in conversation_states:
#             del conversation_states[call_sid]
#         if call_sid in active_websockets:
#             del active_websockets[call_sid]
        
#         # Schedule cleanup after call ends
#         asyncio.create_task(cleanup_after_delay())
#         return
    
#     # Check if call is still active after speech
#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} ended during speech")
#         return
    
#     # Transition to WAITING_INPUT to start listening for user response
#     call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#     print(f"🎤 Now WAITING_INPUT for call {call_sid}")

# async def process_university_query(call_sid: str, user_input: str):
#     """Process user query with Gemini for Chitkara University information"""
#     print(f"🤖 Processing query for call {call_sid}: {user_input}")
    
#     # Check if user wants to end conversation (only exact matches or clear endings)
#     user_lower = user_input.lower().strip()
    
#     # Remove punctuation for better matching
#     user_clean = user_lower.rstrip('.,!?')
    
#     end_phrases = ["no", "no thank you", "nothing", "that's it", "nah", "bye", "goodbye", "no more questions", "no thanks", "nothing else", "that's all", "i'm done", "finished", "end call"]
    
#     # Only end if the user input is clearly a goodbye (not just contains these words)
#     is_goodbye = (user_clean in end_phrases or 
#                   user_lower.startswith("no,") or 
#                   user_lower.startswith("no thank you") or
#                   user_lower.startswith("bye") or
#                   user_lower.startswith("goodbye") or
#                   user_lower.startswith("that's") or
#                   user_lower.startswith("nothing") or
#                   user_lower.startswith("i don't") or
#                   user_lower.startswith("i'm good") or
#                   "no more" in user_lower or
#                   "don't need" in user_lower)
    
#     if is_goodbye:
#         await speak_and_wait(call_sid, "Thank you for calling Chitkara University. Have a great day!", hangup=True)
#         return
    
#     # Initialize conversation history if not exists
#     if call_sid not in conversation_history:
#         conversation_history[call_sid] = []
    
#     # Build conversation context from history
#     conversation_context = ""
#     if conversation_history[call_sid]:
#         recent_history = conversation_history[call_sid][-6:]  # Last 3 Q&A pairs (6 items)
#         conversation_context = "\n\nPrevious conversation context:\n"
#         for i in range(0, len(recent_history), 2):
#             if i + 1 < len(recent_history):
#                 conversation_context += f"User previously asked: {recent_history[i]}\n"
#                 conversation_context += f"You responded: {recent_history[i+1]}\n"
    
#     # Create university-specific prompt with conversation context
#     university_prompt = f"""
#     You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{user_input}"
#     {conversation_context}
    
#     Provide a helpful, accurate, and concise response about Chitkara University. Use the conversation context to understand references like "it", "that course", "those documents", etc.
    
#     IMPORTANT: Keep your response very short - maximum 2 sentences only. Be direct and to the point.
#     """
    
#     try:
#         # Get response from Gemini with timeout
#         print(f"🔄 Calling Gemini API...")
#         response = await asyncio.wait_for(
#             asyncio.to_thread(lambda: llm.invoke(university_prompt).content),
#             timeout=15.0  # 15-second timeout
#         )
#         print(f"🤖 Gemini response: {response}")
        
#     except asyncio.TimeoutError:
#         print(f"⏰ Gemini API timeout after 15 seconds")
#         response = "I'm having trouble processing your request right now. Could you please repeat your question?"
#     except Exception as e:
#         print(f"❌ Gemini Error: {e}")
#         response = "I'm having a little trouble right now. Could you please repeat your question?"
    
#     # Store in conversation history (this runs for both success and error cases)
#     conversation_history[call_sid].append(user_input)
#     conversation_history[call_sid].append(response)
    
#     # Keep only last 10 items (5 Q&A pairs) to prevent memory bloat
#     if len(conversation_history[call_sid]) > 10:
#         conversation_history[call_sid] = conversation_history[call_sid][-10:]
    
#     # Speak the response
#     await speak_and_wait(call_sid, response)
    
#     # Reset silence count when user asks a question
#     if call_sid in conversation_states:
#         conversation_states[call_sid]['silence_count'] = 0
    
#     # After answering, ask if they want to know more with faster transition
#     follow_up = "Is there anything else you would like to know about Chitkara University?"
#     await speak_and_wait(call_sid, follow_up)
    
#     # Quick transition to listening (reduce wait time for follow-up)
#     if call_sid in call_states:
#         await asyncio.sleep(0.5)  # Brief pause to ensure TwiML is set
#         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#         print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")
    
#     # Increment conversation count to track engagement
#     if call_sid in conversation_states:
#         conversation_states[call_sid]['conversation_count'] += 1
#         print(f"🔢 User has asked {conversation_states[call_sid]['conversation_count']} questions - unlimited conversation!")

# @app.get("/", response_class=HTMLResponse)
# async def serve_home(request: Request):
#     """Serve home page"""
#     return templates.TemplateResponse("index.html", {"request": request})

# @app.post("/twiml", response_class=Response)
# async def generate_twiml():
#     """Generate TwiML for incoming calls"""
#     stream_url = "wss://concern-babe-oct-logo.trycloudflare.com/twilio-stream"
    
#     twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice">Hi! This is an AI agent from Chitkara University. How may I help you?</Say>
#   <Start>
#     <Stream url="{stream_url}" />
#   </Start>
#   <Pause length="3600"/>
# </Response>"""
    
#     return Response(content=twiml, media_type="application/xml")

# @app.websocket("/twilio-stream")
# async def twilio_websocket(websocket: WebSocket):
#     """Main WebSocket handler for Twilio audio streaming"""
#     await websocket.accept()
#     call_sid = None
#     deepgram_ws = None
#     cleanup_done = False
    
#     try:
#         # Connect to Deepgram
#         print(f"🔗 Connecting to Deepgram: {DEEPGRAM_URL}")
#         deepgram_ws = await websockets.connect(
#             DEEPGRAM_URL,
#             additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
#         )
#         print("✅ Connected to Deepgram successfully")
        
#         async def forward_audio_to_deepgram():
#             """Forward Twilio audio to Deepgram"""
#             nonlocal call_sid
#             while True:
#                 data = await websocket.receive_text()
#                 message = json.loads(data)
                
#                 if message["event"] == "start":
#                     call_sid = message["start"]["callSid"]
                    
#                     # If this call already has an active WebSocket, immediately close this duplicate
#                     if call_sid in active_websockets:
#                         print(f"❌ Duplicate connection for {call_sid} - closing immediately")
#                         return
                    
#                     # Register this WebSocket as the active one for this call
#                     active_websockets[call_sid] = websocket
#                     call_states[call_sid] = {'status': 'SPEAKING'}
#                     conversation_states[call_sid] = {'conversation_count': 0, 'silence_count': 0}
#                     conversation_history[call_sid] = []  # Initialize conversation memory
#                     print("=" * 50)
#                     print(f"📞 NEW CALL CONNECTED: {call_sid}")
#                     print("🎯 Server successfully handling new request!")
#                     print("=" * 50)
                    
#                     # Wait for initial greeting to finish, then transition to listening
#                     await asyncio.sleep(8.0)
#                     if call_sid in call_states:
#                         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#                         print(f"🎤 Ready for user input after greeting")
                
#                 elif message["event"] == "media":
#                     # Always forward audio to prevent Deepgram timeout
#                     payload = base64.b64decode(message["media"]["payload"])
#                     await deepgram_ws.send(payload)
                
#                 elif message["event"] == "stop":
#                     print(f"🛑 Call stopped: {call_sid}")
#                     cleanup_done = True
#                     # Quick cleanup and restart server
#                     if call_sid:
#                         call_states.pop(call_sid, None)
#                         conversation_states.pop(call_sid, None)
#                         active_websockets.pop(call_sid, None)
                    
#                     # Schedule cleanup after call stop
#                     asyncio.create_task(cleanup_after_delay())
#                     return
        
#         async def process_deepgram_transcripts():
#             """Process transcripts from Deepgram with timeout management"""
#             current_transcript = ""
#             input_timer = None
            
#             async def process_user_input():
#                 """Process accumulated transcript after timeout"""
#                 nonlocal current_transcript
#                 if call_sid and current_transcript.strip() and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                     print(f"💬 Processing user input: '{current_transcript}'")
                    
#                     # Set state to processing to prevent duplicate processing
#                     call_states[call_sid] = {'status': 'PROCESSING'}
                    
#                     # Process with Gemini
#                     await process_university_query(call_sid, current_transcript)
                    
#                     # Clear transcript for next input
#                     current_transcript = ""
#                 elif call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                     # User didn't say anything - check silence count before ending call
#                     silence_count = conversation_states.get(call_sid, {}).get('silence_count', 0)
                    
#                     if silence_count < 2:  # Ask again up to 2 times
#                         print(f"🤐 No user input detected (attempt {silence_count + 1}/3) - asking again")
#                         call_states[call_sid] = {'status': 'PROCESSING'}
#                         conversation_states[call_sid]['silence_count'] = silence_count + 1
#                         await speak_and_wait(call_sid, "Is there anything else you would like to know about Chitkara University?")
#                     else:
#                         # After 2 attempts with no input, end the call
#                         print("🤐 No response detected after 2 attempts - ending call")
#                         call_states[call_sid] = {'status': 'PROCESSING'}
#                         await speak_and_wait(call_sid, "No response detected. Goodbye.", hangup=True)
#                 else:
#                     print(f"🔇 Ignoring transcript (wrong state or empty): '{current_transcript}' - State: {call_states.get(call_sid, {}).get('status')}")
            
#             async def start_input_timeout():
#                 """Start 7-second input timeout - process whatever input was received"""
#                 try:
#                     await asyncio.sleep(7.0)  # 7-second timeout for user input
#                     if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                         print("⏰ 7-second timeout - processing input")
#                         await process_user_input()
#                 except asyncio.CancelledError:
#                     pass
            
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     message_str = await deepgram_ws.recv()
#                     message = json.loads(message_str)
                    
#                     if message.get("is_final", False):
#                         transcript = message.get("channel", {}).get("alternatives", [{}])[0].get("transcript", "").strip()
                        
#                         if transcript and call_sid and call_sid in call_states:
#                             state = call_states.get(call_sid, {})
                            
#                             if state.get('status') == 'WAITING_INPUT':
#                                 if current_transcript:
#                                     current_transcript += " " + transcript
#                                 else:
#                                     current_transcript = transcript
#                                 print(f"📝 User said: '{transcript}' (Full: '{current_transcript}')")
                                
#                                 if input_timer:
#                                     input_timer.cancel()
                                
#                                 input_timer = asyncio.create_task(start_input_timeout())
#                             else:
#                                 print(f"🔇 Ignoring transcript (AI busy - {state.get('status')}): '{transcript}'")
                
#                 except:
#                     break
        
#         async def keep_deepgram_alive():
#             """Send keep-alive messages to prevent Deepgram timeout"""
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     await asyncio.sleep(10)
#                     if cleanup_done or call_sid not in call_states:
#                         break
                    
#                     keep_alive_msg = json.dumps({"type": "KeepAlive"})
#                     await deepgram_ws.send(keep_alive_msg)
#                     print("💓 Keep-alive sent to Deepgram")
#                 except:
#                     break
        
#         # Run all tasks concurrently
#         tasks = [
#             asyncio.create_task(forward_audio_to_deepgram()),
#             asyncio.create_task(process_deepgram_transcripts()),
#             asyncio.create_task(keep_deepgram_alive())
#         ]
        
#         # Run tasks but exit immediately if cleanup_done
#         try:
#             if not cleanup_done:
#                 await asyncio.gather(*tasks, return_exceptions=True)
#         except:
#             pass
        
#         # Simple cleanup - only if not already done
#         if not cleanup_done and call_sid:
#             call_states.pop(call_sid, None)
#             conversation_states.pop(call_sid, None) 
#             active_websockets.pop(call_sid, None)
#             print(f"🧹 Cleaned up call {call_sid}")
    
#     except:
#         pass
    
#     finally:
#         # Minimal cleanup
#         if deepgram_ws:
#             try:
#                 await deepgram_ws.close()
#             except:
#                 pass

# if __name__ == "__main__":
#     import uvicorn
#     print("🚀 Starting Chitkara University AI Voice Assistant Server...")
#     print("📞 Server ready to handle new calls!")
#     uvicorn.run(app, host="0.0.0.0", port=8000)

# from fastapi import FastAPI, Request, Response
# from fastapi.responses import HTMLResponse
# from fastapi.templating import Jinja2Templates
# from stream_handler import twilio_stream_websocket

# app = FastAPI()
# templates = Jinja2Templates(directory="templates")


# @app.get("/", response_class=HTMLResponse)
# async def serve_home(request: Request):
#     """Serve home page"""
#     return templates.TemplateResponse("index.html", {"request": request})


# @app.post("/twiml", response_class=Response)
# async def generate_twiml():
#     """Generate TwiML for incoming calls"""
#     stream_url = "wss://transparent-joshua-debut-reef.trycloudflare.com/twilio-stream"
    
#     twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice">Hi! This is an AI agent from Chitkara University. How may I help you?</Say>
#   <Start>
#     <Stream url="{stream_url}" />
#   </Start>
#   <Pause length="3600"/>
# </Response>"""
    
#     return Response(content=twiml, media_type="application/xml")


# @app.websocket("/twilio-stream")
# async def twilio_websocket(websocket):
#     return await twilio_stream_websocket(websocket)


# if __name__ == "__main__":
#     import uvicorn
#     print("🚀 Starting Chitkara University AI Voice Assistant Server...")
#     print("📞 Server ready to handle new calls!")
#     uvicorn.run(app, host="0.0.0.0", port=8000)




# # // without silence detection logic with gemini debug logic


# # import os
# # import json
# # import base64
# # import asyncio
# # import websockets
# # import sys
# # from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
# # from fastapi.responses import HTMLResponse, Response
# # from fastapi.templating import Jinja2Templates
# # from dotenv import load_dotenv
# # from twilio.rest import Client
# # from langchain_google_genai import ChatGoogleGenerativeAI

# # load_dotenv()

# # app = FastAPI()
# # templates = Jinja2Templates(directory="templates")

# # # Environment Variables
# # DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
# # GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
# # TWILIO_ACCOUNT_SID = os.getenv("twilio_sid")
# # TWILIO_AUTH_TOKEN = os.getenv("twilio_token")

# # # Initialize clients
# # twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
# # llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=GOOGLE_API_KEY)

# # # Deepgram WebSocket URL with proper parameters
# # DEEPGRAM_URL = "wss://api.deepgram.com/v1/listen?encoding=mulaw&sample_rate=8000&channels=1&model=nova-2&punctuate=true&interim_results=false&keepalive=true"

# # # Global state management
# # call_states = {}  # Track call states (SPEAKING/LISTENING/WAITING_INPUT)
# # conversation_states = {}  # Track conversation flow
# # conversation_history = {}  # Track conversation history for context
# # active_websockets = {}  # Track active WebSocket connections per call
# # cleanup_in_progress = False  # Prevent multiple cleanups

# # def clean_all_state():
# #     """Clean up all global state"""
# #     global call_states, conversation_states, conversation_history, active_websockets, cleanup_in_progress
    
# #     if cleanup_in_progress:
# #         return  # Prevent multiple cleanups
    
# #     cleanup_in_progress = True
# #     call_states.clear()
# #     conversation_states.clear()
# #     conversation_history.clear()
# #     active_websockets.clear()
# #     print("=" * 60)
# #     print("🧹 CALL ENDED - ALL STATE CLEANED UP")
# #     print("🔄 SERVER RESET COMPLETE")
# #     print("📞 READY FOR NEW CALLS!")
# #     print("=" * 60)
# #     cleanup_in_progress = False

# # async def cleanup_after_delay():
# #     """Wait a moment then clean up all state"""
# #     await asyncio.sleep(3)  # Wait 3 seconds for cleanup
# #     clean_all_state()

# # def estimate_speech_duration(text: str, wpm=150) -> float:
# #     """Estimate how long it takes to speak the text"""
# #     word_count = len(text.split())
# #     # Reduced buffer for faster response time
# #     return (word_count / wpm) * 60 + 1.0  # Reduced from 3 to 1 second buffer

# # async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
# #     """Speak text via Twilio and manage state transitions"""
# #     print(f"🔊 AI Speaking to {call_sid}: {text}")
    
# #     # Check if call is still active
# #     if call_sid not in call_states:
# #         print(f"⚠️ Call {call_sid} no longer active, skipping speech")
# #         return
    
# #     # Set state to SPEAKING to prevent input processing
# #     call_states[call_sid] = {'status': 'SPEAKING'}
    
# #     # Check if call is still active on Twilio's side before updating
# #     try:
# #         # First check call status
# #         call_info = twilio_client.calls(call_sid).fetch()
# #         if call_info.status not in ['in-progress', 'ringing']:
# #             print(f"⚠️ Call {call_sid} not in-progress (status: {call_info.status}), skipping TwiML update")
# #             # Clean up our state since call ended
# #             if call_sid in call_states:
# #                 del call_states[call_sid]
# #             if call_sid in conversation_states:
# #                 del conversation_states[call_sid]
# #             return
# #     except Exception as e:
# #         print(f"❌ Failed to check call status: {e}")
# #         return
    
# #     # Use Twilio's Say verb to actually speak the text
# #     try:
# #         call = twilio_client.calls(call_sid).update(
# #             twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# # <Response>
# #   <Say voice="alice">{text}</Say>
# #   <Pause length="3600"/>
# # </Response>"""
# #         )
# #         print(f"🗣️ Speaking via TwiML: {text}")
# #     except Exception as e:
# #         print(f"❌ TwiML update failed: {e}")
# #         # If TwiML update fails, call might have ended - clean up state
# #         if "not in-progress" in str(e) or "Cannot redirect" in str(e):
# #             print(f"🧹 Call {call_sid} ended, cleaning up state")
# #             if call_sid in call_states:
# #                 del call_states[call_sid]
# #             if call_sid in conversation_states:
# #                 del conversation_states[call_sid]
# #             return
# #         print(f"🗣️ Fallback - Would speak: {text}")
    
# #     # Wait for speech to complete
# #     duration = estimate_speech_duration(text)
# #     print(f"⏱️ Estimated speech duration: {duration:.1f} seconds")
# #     await asyncio.sleep(duration)
    
# #     if hangup:
# #         print(f"👋 Call ending: {text}")
# #         # End the call properly
# #         try:
# #             twilio_client.calls(call_sid).update(status='completed')
# #         except Exception as e:
# #             print(f"❌ Failed to end call: {e}")
# #         # Clean up call state
# #         if call_sid in call_states:
# #             del call_states[call_sid]
# #         if call_sid in conversation_states:
# #             del conversation_states[call_sid]
# #         if call_sid in active_websockets:
# #             del active_websockets[call_sid]
        
# #         # Schedule cleanup after call ends
# #         asyncio.create_task(cleanup_after_delay())
# #         return
    
# #     # Check if call is still active after speech
# #     if call_sid not in call_states:
# #         print(f"⚠️ Call {call_sid} ended during speech")
# #         return
    
# #     # Transition to WAITING_INPUT to start listening for user response
# #     call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
# #     print(f"🎤 Now WAITING_INPUT for call {call_sid}")

# # async def process_university_query(call_sid: str, user_input: str):
# #     """Process user query with Gemini for Chitkara University information"""
# #     print(f"🤖 Processing query for call {call_sid}: {user_input}")
# #     print(f"[DEBUG] Gemini API Key: {GOOGLE_API_KEY}")
    
# #     # Check if user wants to end conversation (only exact matches or clear endings)
# #     user_lower = user_input.lower().strip()
    
# #     # Remove punctuation for better matching
# #     user_clean = user_lower.rstrip('.,!?')
    
# #     end_phrases = ["no", "no thank you", "nothing", "that's it", "nah", "bye", "goodbye", "no more questions", "no thanks", "nothing else", "that's all", "i'm done", "finished", "end call"]
    
# #     # Only end if the user input is clearly a goodbye (not just contains these words)
# #     is_goodbye = (user_clean in end_phrases or 
# #                   user_lower.startswith("no,") or 
# #                   user_lower.startswith("no thank you") or
# #                   user_lower.startswith("bye") or
# #                   user_lower.startswith("goodbye") or
# #                   user_lower.startswith("that's") or
# #                   user_lower.startswith("nothing") or
# #                   user_lower.startswith("i don't") or
# #                   user_lower.startswith("i'm good") or
# #                   "no more" in user_lower or
# #                   "don't need" in user_lower)
    
# #     if is_goodbye:
# #         await speak_and_wait(call_sid, "Thank you for calling Chitkara University. Have a great day!", hangup=True)
# #         return
    
# #     # Initialize conversation history if not exists
# #     if call_sid not in conversation_history:
# #         conversation_history[call_sid] = []
    
# #     # Build conversation context from history
# #     conversation_context = ""
# #     if conversation_history[call_sid]:
# #         recent_history = conversation_history[call_sid][-6:]  # Last 3 Q&A pairs (6 items)
# #         conversation_context = "\n\nPrevious conversation context:\n"
# #         for i in range(0, len(recent_history), 2):
# #             if i + 1 < len(recent_history):
# #                 conversation_context += f"User previously asked: {recent_history[i]}\n"
# #                 conversation_context += f"You responded: {recent_history[i+1]}\n"
    
# #     # Create university-specific prompt with conversation context
# #     university_prompt = f"""
# #     You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{user_input}"
# #     {conversation_context}
# #     Provide a helpful, accurate, and concise response about Chitkara University. Use the conversation context to understand references like "it", "that course", "those documents", etc.
# #     IMPORTANT: Keep your response very short - maximum 2 sentences only. Be direct and to the point.
# #     """
# #     print(f"[DEBUG] Gemini prompt: {university_prompt}")
# #     try:
# #         # Get response from Gemini with timeout
# #         print(f"🔄 Calling Gemini API...")
# #         response = await asyncio.wait_for(
# #             asyncio.to_thread(lambda: llm.invoke(university_prompt).content),
# #             timeout=15.0  # 15-second timeout
# #         )
# #         print(f"🤖 Gemini response: {response}")
        
# #     except asyncio.TimeoutError:
# #         print(f"⏰ Gemini API timeout after 15 seconds")
# #         response = "I'm having trouble processing your request right now. Could you please repeat your question?"
# #     except Exception as e:
# #         print(f"❌ Gemini Error: {e}")
# #         import traceback
# #         traceback.print_exc()
# #         response = "I'm having a little trouble right now. Could you please repeat your question?"
    
# #     # Store in conversation history (this runs for both success and error cases)
# #     conversation_history[call_sid].append(user_input)
# #     conversation_history[call_sid].append(response)
    
# #     # Keep only last 10 items (5 Q&A pairs) to prevent memory bloat
# #     if len(conversation_history[call_sid]) > 10:
# #         conversation_history[call_sid] = conversation_history[call_sid][-10:]
    
# #     # Speak the response
# #     await speak_and_wait(call_sid, response)
    
# #     # Reset silence count when user asks a question
# #     # if call_sid in conversation_states:
# #     #     conversation_states[call_sid]['silence_count'] = 0
    
# #     # After answering, ask if they want to know more with faster transition
# #     follow_up = "Is there anything else you would like to know about Chitkara University?"
# #     await speak_and_wait(call_sid, follow_up)
    
# #     # Quick transition to listening (reduce wait time for follow-up)
# #     if call_sid in call_states:
# #         await asyncio.sleep(0.5)  # Brief pause to ensure TwiML is set
# #         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
# #         print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")
    
# #     # Increment conversation count to track engagement
# #     if call_sid in conversation_states:
# #         conversation_states[call_sid]['conversation_count'] += 1
# #         print(f"🔢 User has asked {conversation_states[call_sid]['conversation_count']} questions - unlimited conversation!")

# # @app.get("/", response_class=HTMLResponse)
# # async def serve_home(request: Request):
# #     """Serve home page"""
# #     return templates.TemplateResponse("index.html", {"request": request})

# @app.post("/twiml", response_class=Response)
# async def generate_twiml():
#     """Generate TwiML for incoming calls"""
#     stream_url = "wss://transparent-joshua-debut-reef.trycloudflare.com/twilio-stream"
    
#     twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice">Hi! This is an AI agent from Chitkara University. How may I help you?</Say>
#   <Start>
#     <Stream url="{stream_url}" />
#   </Start>
#   <Pause length="3600"/>
# </Response>"""
    
#     return Response(content=twiml, media_type="application/xml")

# @app.websocket("/twilio-stream")
# async def twilio_websocket(websocket: WebSocket):
#     """Main WebSocket handler for Twilio audio streaming"""
#     await websocket.accept()
#     call_sid = None
#     deepgram_ws = None
#     cleanup_done = False
    
#     try:
#         # Connect to Deepgram
#         print(f"🔗 Connecting to Deepgram: {DEEPGRAM_URL}")
#         deepgram_ws = await websockets.connect(
#             DEEPGRAM_URL,
#             additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
#         )
#         print("✅ Connected to Deepgram successfully")
        
#         async def forward_audio_to_deepgram():
#             """Forward Twilio audio to Deepgram"""
#             nonlocal call_sid
#             while True:
#                 data = await websocket.receive_text()
#                 message = json.loads(data)
                
#                 if message["event"] == "start":
#                     call_sid = message["start"]["callSid"]
                    
#                     # If this call already has an active WebSocket, immediately close this duplicate
#                     if call_sid in active_websockets:
#                         print(f"❌ Duplicate connection for {call_sid} - closing immediately")
#                         return
                    
#                     # Register this WebSocket as the active one for this call
#                     active_websockets[call_sid] = websocket
#                     call_states[call_sid] = {'status': 'SPEAKING'}
#                     conversation_states[call_sid] = {'conversation_count': 0}
#                     conversation_history[call_sid] = []  # Initialize conversation memory
#                     print("=" * 50)
#                     print(f"📞 NEW CALL CONNECTED: {call_sid}")
#                     print("🎯 Server successfully handling new request!")
#                     print("=" * 50)
                    
#                     # Wait for initial greeting to finish, then transition to listening
#                     await asyncio.sleep(8.0)
#                     if call_sid in call_states:
#                         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#                         print(f"🎤 Ready for user input after greeting")
                
#                 elif message["event"] == "media":
#                     # Always forward audio to prevent Deepgram timeout
#                     payload = base64.b64decode(message["media"]["payload"])
#                     await deepgram_ws.send(payload)
                
#                 elif message["event"] == "stop":
#                     print(f"🛑 Call stopped: {call_sid}")
#                     cleanup_done = True
#                     # Quick cleanup and restart server
#                     if call_sid:
#                         call_states.pop(call_sid, None)
#                         conversation_states.pop(call_sid, None)
#                         active_websockets.pop(call_sid, None)
                    
#                     # Schedule cleanup after call stop
#                     asyncio.create_task(cleanup_after_delay())
#                     return
        
#         async def process_deepgram_transcripts():
#             """Process transcripts from Deepgram with timeout management"""
#             current_transcript = ""
#             input_timer = None
            
#             async def process_user_input():
#                 """Process accumulated transcript after timeout"""
#                 nonlocal current_transcript
#                 if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                     print(f"💬 Processing user input: '{current_transcript}'")
#                     print(f"[DEBUG] Transcript to Gemini: '{current_transcript}'")
#                     call_states[call_sid] = {'status': 'PROCESSING'}
#                     await process_university_query(call_sid, current_transcript)
#                     current_transcript = ""
#                 else:
#                     print(f"🔇 Ignoring transcript (wrong state or empty): '{current_transcript}' - State: {call_states.get(call_sid, {}).get('status')}")
            
#             async def start_input_timeout():
#                 """Start 7-second input timeout - process whatever input was received"""
#                 try:
#                     await asyncio.sleep(7.0)  # 7-second timeout for user input
#                     if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                         print("⏰ 7-second timeout - processing input")
#                         await process_user_input()
#                 except asyncio.CancelledError:
#                     pass
            
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     message_str = await deepgram_ws.recv()
#                     message = json.loads(message_str)
                    
#                     if message.get("is_final", False):
#                         transcript = message.get("channel", {}).get("alternatives", [{}])[0].get("transcript", "").strip()
                        
#                         if transcript and call_sid and call_sid in call_states:
#                             state = call_states.get(call_sid, {})
                            
#                             if state.get('status') == 'WAITING_INPUT':
#                                 if current_transcript:
#                                     current_transcript += " " + transcript
#                                 else:
#                                     current_transcript = transcript
#                                 print(f"📝 User said: '{transcript}' (Full: '{current_transcript}')")
                                
#                                 if input_timer:
#                                     input_timer.cancel()
                                
#                                 input_timer = asyncio.create_task(start_input_timeout())
#                             else:
#                                 print(f"🔇 Ignoring transcript (AI busy - {state.get('status')}): '{transcript}'")
                
#                 except:
#                     break
        
#         async def keep_deepgram_alive():
#             """Send keep-alive messages to prevent Deepgram timeout"""
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     await asyncio.sleep(10)
#                     if cleanup_done or call_sid not in call_states:
#                         break
                    
#                     keep_alive_msg = json.dumps({"type": "KeepAlive"})
#                     await deepgram_ws.send(keep_alive_msg)
#                     print("💓 Keep-alive sent to Deepgram")
#                 except:
#                     break
        
#         # Run all tasks concurrently
#         tasks = [
#             asyncio.create_task(forward_audio_to_deepgram()),
#             asyncio.create_task(process_deepgram_transcripts()),
#             asyncio.create_task(keep_deepgram_alive())
#         ]
        
#         # Run tasks but exit immediately if cleanup_done
#         try:
#             if not cleanup_done:
#                 await asyncio.gather(*tasks, return_exceptions=True)
#         except:
#             pass
        
#         # Simple cleanup - only if not already done
#         if not cleanup_done and call_sid:
#             call_states.pop(call_sid, None)
#             conversation_states.pop(call_sid, None) 
#             active_websockets.pop(call_sid, None)
#             print(f"🧹 Cleaned up call {call_sid}")
    
#     except:
#         pass
    
#     finally:
#         # Minimal cleanup
#         if deepgram_ws:
#             try:
#                 await deepgram_ws.close()
#             except:
#                 pass

# if __name__ == "__main__":
#     import uvicorn
#     print("🚀 Starting Chitkara University AI Voice Assistant Server...")
#     print("📞 Server ready to handle new calls!")
#     uvicorn.run(app, host="0.0.0.0", port=8000)






