# # main.py
# import base64
# import asyncio
# import json
# import websockets
# from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
# from fastapi.responses import HTMLResponse, PlainTextResponse
# from fastapi.templating import Jinja2Templates
# from dotenv import load_dotenv
# import os
# from langchain.memory import ConversationBufferMemory
# from langchain.chains import ConversationChain
# from langchain_google_genai import ChatGoogleGenerativeAI
# from twilio.rest import Client

# load_dotenv()
# app = FastAPI()

# # ✅ Get API Key
# GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
# DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
# TWILIO_ACCOUNT_SID = os.getenv("twilio_sid")
# TWILIO_AUTH_TOKEN = os.getenv("twilio_token")

# if not GOOGLE_API_KEY:
#     raise RuntimeError("❌ GOOGLE_API_KEY not found in environment variables.")

# # Initialize Twilio client for sending responses
# twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

# # ✅ Initialize LLM with API Key
# llm = ChatGoogleGenerativeAI(
#     model="gemini-1.5-flash",
#     google_api_key=GOOGLE_API_KEY
# )

# # ✅ Setup memory + conversation chain
# memory = ConversationBufferMemory(return_messages=True)
# conversation_chain = ConversationChain(llm=llm, memory=memory)

# templates = Jinja2Templates(directory="templates")

# # Global memory for session
# user_name = ""
# current_call_sid = None  # Store current call SID for responses
# last_response_time = 0  # Prevent rapid-fire responses
# current_transcript = ""  # Accumulate transcript
# transcript_timer = None  # Timer for delayed processing
# processed_transcripts = {}  # Global dict to track processed transcripts with timestamps
# active_connections = set()  # Track active WebSocket connections

# async def send_voice_response(message: str, websocket: WebSocket):
#     """Send voice response back to the user during the call"""
#     global current_call_sid
#     try:
#         if current_call_sid:
#             print(f"🗣️ Attempting to speak: {message}")
            
#             # Check if call is still active before attempting to update
#             try:
#                 call_status = twilio_client.calls(current_call_sid).fetch()
#                 if call_status.status not in ['in-progress', 'ringing']:
#                     print(f"❌ Call not active (status: {call_status.status}). AI Response: {message}")
#                     return
#             except Exception as e:
#                 print(f"❌ Could not check call status: {e}")
#                 return
            
#             # Method: Use Twilio's REST API to redirect the call to speak
#             # This interrupts the current stream and speaks the message
#             twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
#             <Response>
#                 <Say voice="alice">{message}</Say>
#                 <Start>
#                     <Stream url="wss://victory-rare-routines-powered.trycloudflare.com/twilio-stream" />
#                 </Start>
#                 <Pause length="20"/>
#             </Response>
#             """
            
#             # Update the call to speak the AI response
#             call = twilio_client.calls(current_call_sid).update(twiml=twiml)
#             print(f"✅ AI Speaking via Twilio: {message}")
            
#         else:
#             print(f"❌ No call SID available. AI Response: {message}")
            
#     except Exception as e:
#         print(f"❌ Error sending voice response: {e}")
#         print(f"🗣️ AI Response (logged only): {message}")

# async def process_appointment_response(user_input: str):
#     """Process user response using Gemini AI and generate dynamic response"""
#     prompt = f"""
# You are an AI assistant handling appointment confirmations. A user has an appointment with Dr. Sharma on Friday at 4 PM.

# The user said: "{user_input}"

# Please respond naturally and appropriately. Your response should:
# 1. Address what the user said
# 2. Be conversational and helpful
# 3. Keep the appointment context in mind
# 4. Be brief (1-2 sentences max)

# Generate a natural response that you would say back to the user via voice call.

# If they're confirming: acknowledge and confirm the appointment
# If they're declining: be understanding and polite
# If they need repetition: repeat the appointment details
# If they need clarification: provide clear information
# If they're asking questions: answer helpfully

# Respond only with the exact text you want to say to the user:
# """
    
#     try:
#         response = conversation_chain.predict(input=prompt)
#         # Clean up the response - remove any extra formatting
#         ai_response = response.strip().replace('"', '').replace("'", "")
#         return ai_response
#     except Exception as e:
#         print(f"❌ Error processing with Gemini: {e}")
#         return "I'm sorry, I didn't catch that. Could you please repeat?"

# @app.get("/", response_class=HTMLResponse)
# async def serve_home(request: Request):
#     return templates.TemplateResponse("index.html", {"request": request})

# @app.post("/continue-stream")
# async def continue_stream():
#     """Webhook to continue the stream after AI response"""
#     twiml_response = """<?xml version="1.0" encoding="UTF-8"?>
#     <Response>
#         <Start>
#             <Stream url="wss://victory-rare-routines-powered.trycloudflare.com/twilio-stream" />
#         </Start>
#         <Pause length="20"/>
#     </Response>
#     """
#     return PlainTextResponse(content=twiml_response, media_type="application/xml")

# @app.websocket("/twilio-stream")
# async def twilio_stream(websocket: WebSocket):
#     global current_call_sid, processed_transcripts, active_connections
#     await websocket.accept()
    
#     # Add this connection to active connections
#     connection_id = id(websocket)
#     active_connections.add(connection_id)
#     print(f"🔗 Twilio connected (Connection #{len(active_connections)})")
    
#     # Clear processed transcripts only for brand new calls (when no call SID exists)
#     # This allows multiple interactions within the same call
#     if current_call_sid is None:
#         processed_transcripts.clear()
#         print("🧹 Cleared processed transcripts for new call")
    
#     # Extract call SID from the connection (you might need to modify this based on how Twilio sends it)
#     # For now, we'll set it manually - in production, extract from Twilio's WebSocket data

#     try:
#         # Connect to Deepgram WebSocket
#         deepgram_ws = await websockets.connect(
#             "wss://api.deepgram.com/v1/listen?encoding=mulaw&sample_rate=8000",    #wss...listen--> deepgram realtime transcription endpoint
#               #encoding...8000--> audio format
#             additional_headers={"Authorization": f"Token {DEEPGRAM_API_KEY}"}               # authentication header
#         )
#         print("🔗 Connected to Deepgram")

#         async def receive_from_twilio():
#             global current_call_sid
#             try:
#                 while True:
#                     data = await websocket.receive_text()           #Waits for data from Twilio
#                     json_data = json.loads(data)
                    
#                     # Extract call SID from Twilio data
#                     if json_data.get("event") == "start":
#                         current_call_sid = json_data.get("start", {}).get("callSid")
#                         print(f"📞 Call SID: {current_call_sid}")

#                     # Only process 'media' events
#                     if json_data.get("event") != "media":           #Filters for audio data only
#                         continue

#                     # Decode base64 audio
#                     payload = json_data["media"]["payload"]     #Extracts base64-encoded audio

#                     audio_bytes = base64.b64decode(payload)         #Converts base64 to raw audio bytes

#                     # Send raw bytes to Deepgram
#                     try:
#                         await deepgram_ws.send(audio_bytes)         #Sends audio to Deepgram for transcription
#                     except Exception as e:
#                         print("❌ Error sending to Deepgram:", e)
#                         break

#             except WebSocketDisconnect:
#                 print("❌ Twilio disconnected")
#             except Exception as e:
#                 print("❌ Error from Twilio:", e)

#         async def receive_from_deepgram():
#             # Initialize local variables for this function
#             current_transcript = ""
#             transcript_timer = None
#             last_processed_transcript = ""  # Track what we already processed
#             last_speech_time = 0  # Track when we last received speech
            
#             async def process_complete_transcript():
#                 """Process the complete transcript after user finishes speaking"""
#                 nonlocal current_transcript, last_processed_transcript
#                 global processed_transcripts
                
#                 # Create a hash of the transcript to avoid duplicates
#                 transcript_hash = hash(current_transcript.strip().lower())
                
#                 # Check for recent duplicates (within last 10 seconds) to allow conversation flow
#                 import time
#                 current_time = time.time()
                
#                 # Clean old processed transcripts (older than 10 seconds)
#                 processed_transcripts = {
#                     h: timestamp for h, timestamp in processed_transcripts.items() 
#                     if current_time - timestamp < 10
#                 }
                
#                 if (current_transcript.strip() and 
#                     current_transcript != last_processed_transcript and
#                     transcript_hash not in processed_transcripts):
                    
#                     print(f"📝 Complete Transcript: {current_transcript}")
                    
#                     # Add to processed dict with timestamp for time-limited deduplication
#                     processed_transcripts[transcript_hash] = current_time
                    
#                     # Get AI-generated response based on user input
#                     ai_response = await process_appointment_response(current_transcript)
#                     print(f"🤖 AI Response: {ai_response}")
                    
#                     # Send the AI-generated response to the user
#                     await send_voice_response(ai_response, websocket)
                    
#                     # Remember what we processed to avoid duplicates
#                     last_processed_transcript = current_transcript
#                     # Clear the transcript for next input
#                     current_transcript = ""
#                 else:
#                     print(f"🔄 Skipping duplicate transcript: {current_transcript}")
            
#             try:
#                 async for msg in deepgram_ws:
#                     msg_data = json.loads(msg)
#                     if "channel" in msg_data:
#                         transcript = msg_data["channel"]["alternatives"][0]["transcript"]
                        
#                         if transcript:
#                             # Update the current transcript (accumulate all parts)
#                             current_transcript = transcript
#                             print(f"📝 Listening: {transcript}")
                            
#                             # Update last speech time
#                             import time
#                             last_speech_time = time.time()
                            
#                             # Cancel previous timer if it exists
#                             if transcript_timer:
#                                 transcript_timer.cancel()
                            
#                             # Set a new 3-second silence timer
#                             async def delayed_process():
#                                 await asyncio.sleep(3.0)
#                                 # Check if we're still the latest speech (no new speech in 3 seconds)
#                                 if time.time() - last_speech_time >= 2.9:  # Small buffer for timing
#                                     print(f"🔇 3-second silence detected - processing: {current_transcript}")
#                                     await process_complete_transcript()
                            
#                             # Create the timer task but don't await it here
#                             transcript_timer = asyncio.create_task(delayed_process())
                                
#             except websockets.exceptions.ConnectionClosedError as e:
#                 print("🔗 Deepgram connection closed:", e)
#             except Exception as e:
#                 print("❌ Error from Deepgram:", e)

#         # Run both coroutines concurrently
#         try:
#             await asyncio.gather(                       # Runs both functions simultaneously
#                 receive_from_twilio(),
#                 receive_from_deepgram()
#             )
#         except Exception as e:
#             print("❌ Error in concurrent tasks:", e)
#         finally:
#             # Clean up Deepgram connection
#             try:
#                 await deepgram_ws.close()
#             except:
#                 pass

#     except Exception as e:
#         print("❌ Could not connect to Deepgram:", e)
#     finally:
#         # Remove this connection from active connections
#         active_connections.discard(connection_id)
#         print(f"🔌 Connection closed (Remaining: {len(active_connections)})")
        
#         # Ensure WebSocket is closed properly
#         try:
#             if not websocket.client_state.DISCONNECTED:
#                 await websocket.close()
#         except:
#             pass


# /// complex now working properly

# main.py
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
# from langchain_core.messages import HumanMessage, AIMessage
# from twilio.rest import Client

# load_dotenv()
# app = FastAPI()

# # ✅ Get API Key
# GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
# DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
# TWILIO_ACCOUNT_SID = os.getenv("twilio_sid")
# TWILIO_AUTH_TOKEN = os.getenv("twilio_token")

# if not GOOGLE_API_KEY:
#     raise RuntimeError("❌ GOOGLE_API_KEY not found in environment variables.")

# # Initialize Twilio client for sending responses
# twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

# # ✅ Initialize LLM with API Key
# llm = ChatGoogleGenerativeAI(
#     model="gemini-1.5-flash",
#     google_api_key=GOOGLE_API_KEY
# )

# # ✅ Setup conversation with memory (modern approach)
# conversation_memory = []  # Store conversation history as list of messages

# templates = Jinja2Templates(directory="templates")

# # Global memory for session
# user_name = ""
# current_call_sid = None  # Store current call SID for responses
# last_response_time = 0  # Prevent rapid-fire responses
# current_transcript = ""  # Accumulate transcript
# transcript_timer = None  # Timer for delayed processing
# processed_transcripts = {}  # Global dict to track processed transcripts with timestamps
# active_connections = set()  # Track active WebSocket connections
# active_call_sids = set()  # Track active call SIDs to prevent duplicates

# # Call state management for structured conversation flow
# call_state = "initial"  # States: "initial", "awaiting_confirmation", "awaiting_followup"
# pending_action = None  # Store what action is needed next
# ai_is_speaking = False  # Track if AI is currently speaking to prevent user input processing

# # Original appointment details (reset for each new call)
# def get_fresh_appointment_details():
#     return {
#         "name":"Bharat",
#         "doctor": "Dr. Sharma",
#         "day": "Friday", 
#         "time": "4 PM"
#     }

# appointment_details = get_fresh_appointment_details()

# async def send_voice_response(message: str, websocket: WebSocket):
#     """Send voice response back to the user during the call"""
#     global current_call_sid, ai_is_speaking
#     try:
#         if current_call_sid:
#             print(f"🗣️ Attempting to speak: {message}")
            
#             # Set AI speaking flag to block user input processing
#             ai_is_speaking = True
            
#             # Check if call is still active before attempting to update
#             try:
#                 call_status = twilio_client.calls(current_call_sid).fetch()
#                 if call_status.status not in ['in-progress', 'ringing']:
#                     print(f"❌ Call not active (status: {call_status.status}). AI Response: {message}")
#                     ai_is_speaking = False
#                     return
#             except Exception as e:
#                 print(f"❌ Could not check call status: {e}")
#                 ai_is_speaking = False
#                 return
            
#             # Method: Use Twilio's REST API to redirect the call to speak
#             # This interrupts the current stream and speaks the message
#             twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
#             <Response>
#                 <Say voice="alice">{message}</Say>
#                 <Start>
#                     <Stream url="wss://desirable-ee-ordinary-plugins.trycloudflare.com/twilio-stream" />
#                 </Start>
#                 <Pause length="20"/>
#             </Response>
#             """
            
#             # Update the call to speak the AI response
#             call = twilio_client.calls(current_call_sid).update(twiml=twiml)
#             print(f"✅ AI Speaking via Twilio: {message}")
            
#             # Estimate speaking time and clear flag after speaking
#             # Rough estimate: 3 words per second, plus 2 seconds buffer
#             words = len(message.split())
#             speaking_time = max(4, (words / 3) + 2)  # Minimum 4 seconds
            
#             # Clear speaking flag after estimated speaking time
#             async def clear_speaking_flag():
#                 await asyncio.sleep(speaking_time)
#                 global ai_is_speaking
#                 ai_is_speaking = False
#                 print(f"🔇 AI finished speaking (estimated {speaking_time:.1f}s)")
            
#             # Start the timer to clear speaking flag
#             asyncio.create_task(clear_speaking_flag())
            
#         else:
#             print(f"❌ No call SID available. AI Response: {message}")
#             ai_is_speaking = False
            
#     except Exception as e:
#         print(f"❌ Error sending voice response: {e}")
#         print(f"🗣️ AI Response (logged only): {message}")
#         ai_is_speaking = False

# async def parse_structured_response(response_text: str):
#     """Parse Gemini's response and extract JSON structure"""
#     try:
#         # Try to find JSON in the response
#         if "{" in response_text and "}" in response_text:
#             start = response_text.find("{")
#             end = response_text.rfind("}") + 1
#             json_str = response_text[start:end]
#             return json.loads(json_str)
#         else:
#             # Fallback if no JSON found
#             return {
#                 "confirmation": None,
#                 "intent": "unclear",
#                 "response_text": response_text.strip()
#             }
#     except Exception as e:
#         print(f"❌ Error parsing JSON response: {e}")
#         return {
#             "confirmation": None,
#             "intent": "unclear", 
#             "response_text": response_text.strip()
#         }

# async def handle_conversation_flow(structured_response: dict, websocket: WebSocket):
#     """Handle conversation flow based on structured response"""
#     global call_state, pending_action
    
#     confirmation = structured_response.get("confirmation")
#     intent = structured_response.get("intent")
#     response_text = structured_response.get("response_text", "I didn't understand that.")
    
#     print(f"🔄 Current State: {call_state}, Intent: {intent}, Confirmation: {confirmation}")
    
#     # Send the response to user
#     await send_voice_response(response_text, websocket)
    
#     # Handle state transitions based on current state and response
#     if call_state == "initial":
#         if intent == "asking_confirmation":
#             call_state = "awaiting_confirmation"
#             print("🔄 State changed to: awaiting_confirmation")
    
#     elif call_state == "awaiting_confirmation":
#         if confirmation == True and intent == "confirm":
#             # ✅ Confirmed - End call after confirmation
#             print("✅ Appointment confirmed - call will end")
#             call_state = "completed"
#             # Note: Call will naturally end, or you can implement call termination here
            
#         elif confirmation == False and intent == "decline":
#             # 🤔 Declined - Ask for next step
#             call_state = "awaiting_followup"
#             print("🔄 State changed to: awaiting_followup")
            
#         elif intent == "unclear":
#             # Stay in same state and ask again
#             print("🔄 Staying in: awaiting_confirmation (unclear response)")
    
#     elif call_state == "awaiting_followup":
#         if intent == "reschedule":
#             # Handle reschedule request
#             print("📅 User wants to reschedule")
#             # You can extend this to collect new date/time
#             # For now, stay in followup state for more details
            
#         elif intent == "cancel":
#             # Handle cancellation
#             print("❌ User wants to cancel appointment")
#             call_state = "completed"
#             # Note: Call will naturally end, or implement call termination
            
#         elif intent == "unclear":
#             # Ask for clarification
#             print("🔄 Staying in: awaiting_followup (unclear response)")
    
#     print(f"🔄 New State: {call_state}")

# async def process_appointment_response(user_input: str):
#     """Process user response using Gemini AI with structured state management and conversation memory"""
#     global call_state, pending_action, appointment_details, conversation_memory
    
#     # Create different prompts based on current call state
#     if call_state == "initial":
#         prompt = f"""
# You are an AI assistant handling appointment confirmations. A user has an appointment with {appointment_details['doctor']} on {appointment_details['day']} at {appointment_details['time']}.

# The user said: "{user_input}"

# You need to ask them to confirm their appointment. Respond with a JSON object containing:
# 1. "confirmation": null (since we're asking for confirmation)
# 2. "intent": "asking_confirmation" 
# 3. "response_text": A natural message asking them to confirm the appointment

# Example response:
# {{
#   "confirmation": null,
#   "intent": "asking_confirmation",
#   "response_text": "Hi! This is a reminder about your appointment with Dr. Sharma on Friday at 4 PM. Can you please confirm if you'll be able to make it?"
# }}

# Respond with ONLY the JSON object:
# """
    
#     elif call_state == "awaiting_confirmation":
#         # Include conversation history for better context
#         conversation_context = ""
#         if conversation_memory:
#             conversation_context = "\n\nPrevious conversation:\n"
#             for msg in conversation_memory[-5:]:  # Last 4 messages for context
#                 if isinstance(msg, HumanMessage):
#                     conversation_context += f"User: {msg.content}\n"
#                 elif isinstance(msg, AIMessage):
#                     conversation_context += f"Assistant: {msg.content}\n"
        
#         prompt = f"""
# You are an AI assistant handling appointment confirmations. A user has an appointment with {appointment_details['doctor']} on {appointment_details['day']} at {appointment_details['time']}.

# {conversation_context}

# The user just said: "{user_input}"

# Analyze their response and determine if they are confirming (yes/true) or declining (no/false) the appointment.
# Be more lenient with unclear responses - try to infer intent from context and previous conversation.

# Common ways people confirm: "yes", "yeah", "sure", "ok", "confirmed", "I'll be there", "that works"
# Common ways people decline: "no", "can't make it", "I have work", "I'm busy", "not available", "reschedule"

# Respond with a JSON object containing:
# 1. "confirmation": true (if confirming), false (if declining), or null (if truly unclear)
# 2. "intent": "confirm", "decline", or "unclear"
# 3. "response_text": An appropriate natural response

# Examples:
# - If confirming: {{"confirmation": true, "intent": "confirm", "response_text": "Great! Your appointment is confirmed. See you on Friday at 4 PM."}}
# - If declining: {{"confirmation": false, "intent": "decline", "response_text": "No problem. Would you like to reschedule or cancel the appointment?"}}
# - If asking for clarification: {{"confirmation": null, "intent": "unclear", "response_text": "I understand you'd like clarification. Your appointment with Dr. Sharma is scheduled for Friday at 4 PM. Can you confirm if this works for you?"}}
# - If truly unclear: {{"confirmation": null, "intent": "unclear", "response_text": "I didn't quite catch that. Can you please say yes if you can make your appointment on Friday at 4 PM, or no if you need to reschedule?"}}

# Respond with ONLY the JSON object:
# """
    
#     elif call_state == "awaiting_followup":
#         # Include conversation history for better context
#         conversation_context = ""
#         if conversation_memory:
#             conversation_context = "\n\nPrevious conversation:\n"
#             for msg in conversation_memory[-5:]:  # Last 4 messages for context
#                 if isinstance(msg, HumanMessage):
#                     conversation_context += f"User: {msg.content}\n"
#                 elif isinstance(msg, AIMessage):
#                     conversation_context += f"Assistant: {msg.content}\n"
        
#         prompt = f"""
# You are an AI assistant handling appointment follow-up. The user declined their appointment with {appointment_details['doctor']} on {appointment_details['day']} at {appointment_details['time']}.

# {conversation_context}

# The user just said: "{user_input}"

# Determine their intent: reschedule, cancel, or unclear.

# Respond with a JSON object containing:
# 1. "confirmation": false (they already declined)
# 2. "intent": "reschedule", "cancel", or "unclear"
# 3. "response_text": An appropriate natural response

# Examples:
# - If rescheduling: {{"confirmation": false, "intent": "reschedule", "response_text": "Sure! I'd be happy to help you reschedule. What day and time would work better for you?"}}
# - If canceling: {{"confirmation": false, "intent": "cancel", "response_text": "I understand. Your appointment has been canceled. Is there anything else I can help you with?"}}
# - If unclear: {{"confirmation": false, "intent": "unclear", "response_text": "I want to make sure I understand correctly. Would you like to reschedule your appointment or cancel it completely?"}}

# Respond with ONLY the JSON object:
# """
    
#     try:
#         # Add user message to conversation memory
#         conversation_memory.append(HumanMessage(content=user_input))
        
#         # Create messages for the LLM including conversation history
#         messages = []
        
#         # Add conversation history (last 6 messages to keep context reasonable)
#         if conversation_memory:
#             messages.extend(conversation_memory[-6:])
        
#         # Add the current prompt as a human message
#         messages.append(HumanMessage(content=prompt))
        
#         # Get response from LLM with conversation context
#         response = llm.invoke(messages).content
#         print(f"🤖 Raw Gemini Response: {response}")
        
#         # Parse the structured response
#         structured_response = await parse_structured_response(response)
        
#         # Add AI response to conversation memory
#         if structured_response.get("response_text"):
#             conversation_memory.append(AIMessage(content=structured_response["response_text"]))
        
#         return structured_response
        
#     except Exception as e:
#         print(f"❌ Error processing with Gemini: {e}")
#         error_response = {
#             "confirmation": None,
#             "intent": "error",
#             "response_text": "I'm sorry, I didn't catch that. Could you please repeat?"
#         }
        
#         # Add error response to memory too
#         conversation_memory.append(AIMessage(content=error_response["response_text"]))
#         return error_response

# @app.get("/", response_class=HTMLResponse)
# async def serve_home(request: Request):
#     return templates.TemplateResponse("index.html", {"request": request})

# @app.post("/continue-stream")
# async def continue_stream():
#     """Webhook to continue the stream after AI response"""
#     twiml_response = """<?xml version="1.0" encoding="UTF-8"?>
#     <Response>
#         <Start>
#             <Stream url="wss://desirable-ee-ordinary-plugins.trycloudflare.com/twilio-stream" />
#         </Start>
#         <Pause length="20"/>
#     </Response>
#     """
#     return PlainTextResponse(content=twiml_response, media_type="application/xml")

# @app.websocket("/twilio-stream")
# async def twilio_stream(websocket: WebSocket):
#     global current_call_sid, processed_transcripts, active_connections, call_state, conversation_memory, appointment_details, active_call_sids, ai_is_speaking
#     await websocket.accept()
    
#     # Add this connection to active connections
#     connection_id = id(websocket)
#     active_connections.add(connection_id)
#     print(f"🔗 Twilio connected (Connection #{len(active_connections)})")
    
#     # Initialize variables for this connection
#     this_connection_call_sid = None
#     is_primary_connection = False  # Track if this is the primary processing connection
    
#     # 🔥 ONLY clear state for the FIRST connection of a new call
#     # Don't clear state for duplicate connections of the same call
#     if len(active_connections) == 1:  # This is the first connection
#         processed_transcripts.clear()
#         call_state = "initial"  # Reset call state for new call
#         conversation_memory.clear()  # Clear conversation memory for new call
#         current_call_sid = None  # Reset call SID
#         appointment_details = get_fresh_appointment_details()  # Reset to original appointment
#         active_call_sids.clear()  # Clear active call SIDs
#         ai_is_speaking = False  # Reset speaking flag
#         is_primary_connection = True  # This connection will handle all processing
#         print("🧹 Cleared ALL state for new call - fresh start!")
#     else:
#         print("🔄 Additional connection detected - maintaining existing state")
    
#     # Extract call SID from the connection (you might need to modify this based on how Twilio sends it)
#     # For now, we'll set it manually - in production, extract from Twilio's WebSocket data

#     try:
#         # Connect to Deepgram WebSocket with enhanced settings (only for primary connection)
#         deepgram_ws = None
#         if is_primary_connection:
#             deepgram_ws = await websockets.connect(
#                 "wss://api.deepgram.com/v1/listen?encoding=mulaw&sample_rate=8000&keep_alive=true&smart_format=true&punctuate=true&interim_results=true&endpointing=300",
#                 # Enhanced parameters:
#                 # smart_format=true: Better formatting and capitalization
#                 # punctuate=true: Automatic punctuation
#                 # interim_results=true: Get partial results for better user experience
#                 # endpointing=300: Wait 300ms of silence before finalizing (instead of default)
#                 additional_headers={"Authorization": f"Token {DEEPGRAM_API_KEY}"}
#             )
#             print("🔗 Connected to Deepgram with enhanced settings")
#             # Send initial keep-alive message to Deepgram
#             await deepgram_ws.send(json.dumps({"type": "KeepAlive"}))
#         else:
#             print("🔇 Secondary connection - no Deepgram connection needed")

#         async def keep_deepgram_alive():
#             """Send periodic keep-alive messages to prevent Deepgram timeout"""
#             if not is_primary_connection or not deepgram_ws:
#                 return  # Only primary connection needs keep-alive
                
#             try:
#                 while True:
#                     await asyncio.sleep(30)  # Send keep-alive every 30 seconds
#                     try:
#                         await deepgram_ws.send(json.dumps({"type": "KeepAlive"}))
#                         print("🔄 Sent Deepgram keep-alive")
#                     except Exception as e:
#                         print(f"❌ Keep-alive failed: {e}")
#                         break
#             except asyncio.CancelledError:
#                 print("🔄 Keep-alive task cancelled")
#             except Exception as e:
#                 print(f"❌ Keep-alive error: {e}")

#         async def receive_from_twilio():
#             global current_call_sid
#             try:
#                 while True:
#                     data = await websocket.receive_text()           #Waits for data from Twilio
#                     json_data = json.loads(data)
                    
#                     # Extract call SID from Twilio data
#                     if json_data.get("event") == "start":
#                         this_connection_call_sid = json_data.get("start", {}).get("callSid")
#                         print(f"📞 Call SID: {this_connection_call_sid}")
                        
#                         # � PREVENT DUPLICATE PROCESSING FOR SAME CALL SID
#                         if this_connection_call_sid in active_call_sids:
#                             print(f"⚠️ Duplicate connection for Call SID {this_connection_call_sid} - skipping initial message")
#                             # Don't send initial message again, but continue processing audio
#                         else:
#                             # This is the first connection for this call SID
#                             current_call_sid = this_connection_call_sid
#                             active_call_sids.add(this_connection_call_sid)
                            
#                             # 🚀 AUTOMATICALLY TRIGGER INITIAL GREETING WITH DELAY
#                             print("🎯 Now sending initial appointment confirmation message")
#                             # Directly send initial confirmation message without processing as user input
#                             initial_message = f"Hii {appointment_details['name']} This is a reminder about your appointment with {appointment_details['doctor']} on {appointment_details['day']} at {appointment_details['time']}. Can you please confirm if you'll be able to make it?"
#                             await send_voice_response(initial_message, websocket)
#                             # Update state to awaiting confirmation
#                             global call_state
#                             call_state = "awaiting_confirmation"
#                             print("🔄 State changed to: awaiting_confirmation")

#                     # Only process 'media' events
#                     if json_data.get("event") != "media":           #Filters for audio data only
#                         continue

#                     # Decode base64 audio
#                     payload = json_data["media"]["payload"]     #Extracts base64-encoded audio

#                     audio_bytes = base64.b64decode(payload)         #Converts base64 to raw audio bytes

#                     # Send raw bytes to Deepgram (only from primary connection)
#                     if is_primary_connection and deepgram_ws:
#                         try:
#                             await deepgram_ws.send(audio_bytes)         #Sends audio to Deepgram for transcription
#                         except Exception as e:
#                             print("❌ Error sending to Deepgram:", e)
#                             break
#                     # Secondary connections just receive audio but don't process it

#             except WebSocketDisconnect:
#                 print("❌ Twilio disconnected")
#             except Exception as e:
#                 print("❌ Error from Twilio:", e)

#         async def receive_from_deepgram():
#             # 🚨 ONLY process audio in the primary connection to prevent duplicates
#             if not is_primary_connection:
#                 print("🔇 Secondary connection - skipping Deepgram processing")
#                 return
                
#             # Initialize local variables for this function
#             current_transcript = ""
#             interim_transcript = ""  # Track interim (partial) results
#             transcript_timer = None
#             last_processed_transcript = ""  # Track what we already processed
#             last_speech_time = 0  # Track when we last received speech
            
#             async def process_complete_transcript():
#                 """Process the complete transcript after user finishes speaking"""
#                 nonlocal current_transcript, last_processed_transcript
#                 global processed_transcripts, call_state, ai_is_speaking
                
#                 # 🚨 BLOCK PROCESSING IF AI IS CURRENTLY SPEAKING
#                 if ai_is_speaking:
#                     print(f"🤖 AI is speaking - ignoring user input: {current_transcript}")
#                     return
                
#                 # Clean and normalize the transcript
#                 clean_transcript = current_transcript.strip().lower()
#                 if not clean_transcript:
#                     return
                
#                 # Create a hash of the transcript to avoid duplicates
#                 transcript_hash = hash(clean_transcript)
                
#                 # Check for recent duplicates (within last 10 seconds) to allow conversation flow
#                 import time
#                 current_time = time.time()
                
#                 # Clean old processed transcripts (older than 15 seconds for longer conversations)
#                 processed_transcripts = {
#                     h: timestamp for h, timestamp in processed_transcripts.items() 
#                     if current_time - timestamp < 15
#                 }
                
#                 if (current_transcript != last_processed_transcript and
#                     transcript_hash not in processed_transcripts and
#                     call_state != "completed"):  # Don't process if call is completed
                    
#                     print(f"📝 Complete Transcript: {current_transcript}")
                    
#                     # Add to processed dict with timestamp for time-limited deduplication
#                     processed_transcripts[transcript_hash] = current_time
                    
#                     # Get AI-generated structured response based on user input and current state
#                     structured_response = await process_appointment_response(current_transcript)
#                     print(f"🤖 Structured Response: {structured_response}")
                    
#                     # Handle the conversation flow based on the structured response
#                     await handle_conversation_flow(structured_response, websocket)
                    
#                     # Remember what we processed to avoid duplicates
#                     last_processed_transcript = current_transcript
#                     # Clear the transcript for next input
#                     current_transcript = ""
#                 else:
#                     if call_state == "completed":
#                         print(f"✅ Call completed - ignoring transcript: {current_transcript}")
#                     else:
#                         print(f"🔄 Skipping duplicate transcript: {current_transcript}")
            
#             try:
#                 async for msg in deepgram_ws:
#                     msg_data = json.loads(msg)
                    
#                     if "channel" in msg_data:
#                         # Handle both interim and final results
#                         alternatives = msg_data["channel"]["alternatives"]
#                         if alternatives:
#                             transcript = alternatives[0]["transcript"]
#                             is_final = msg_data["channel"].get("is_final", False)
                            
#                             if transcript:
#                                 if is_final:
#                                     # Final result - use this for processing
#                                     current_transcript = transcript
#                                     print(f"📝 Final: {transcript}")
                                    
#                                     # Update last speech time
#                                     import time
#                                     last_speech_time = time.time()
                                    
#                                     # Cancel previous timer if it exists
#                                     if transcript_timer:
#                                         transcript_timer.cancel()
                                    
#                                     # Set a simple 3-second silence timer
#                                     async def delayed_process():
#                                         await asyncio.sleep(3.0)  # Wait 3 seconds
#                                         # Check if we're still the latest speech
#                                         if time.time() - last_speech_time >= 2.8:  # Small buffer
#                                             print(f"🔇 3-second silence detected - processing: {current_transcript}")
#                                             await process_complete_transcript()
                                    
#                                     # Create the timer task but don't await it here
#                                     transcript_timer = asyncio.create_task(delayed_process())
                                    
#                                 else:
#                                     # Interim result - show progress but don't process yet
#                                     interim_transcript = transcript
#                                     print(f"📝 Interim: {transcript}")
                                    
#                                     # For very long interim results, also update the final transcript
#                                     # This helps when final results don't come through properly
#                                     if len(transcript) > 10:  # If it's a substantial interim result
#                                         current_transcript = transcript
                                        
#                                         # Update last speech time
#                                         import time
#                                         last_speech_time = time.time()
                                        
#                                         # Cancel previous timer if it exists
#                                         if transcript_timer:
#                                             transcript_timer.cancel()
                                        
#                                         # Set a timer for interim results too (slightly longer)
#                                         async def delayed_process_interim():
#                                             await asyncio.sleep(3.0)  # Wait 4 seconds for interim
#                                             # Check if we're still the latest speech
#                                             if time.time() - last_speech_time >= 2.8:
#                                                 print(f"🔇 4-second silence (interim) detected - processing: {current_transcript}")
#                                                 await process_complete_transcript()
                                        
#                                         # Create the timer task for interim results
#                                         transcript_timer = asyncio.create_task(delayed_process_interim())
                                
#             except websockets.exceptions.ConnectionClosedError as e:
#                 print("🔗 Deepgram connection closed:", e)
#             except Exception as e:
#                 print("❌ Error from Deepgram:", e)

#         # Run all coroutines concurrently
#         try:
#             await asyncio.gather(                       # Runs all functions simultaneously
#                 receive_from_twilio(),
#                 receive_from_deepgram(),
#                 keep_deepgram_alive()
#             )
#         except Exception as e:
#             print("❌ Error in concurrent tasks:", e)
#         finally:
#             # Clean up Deepgram connection (only for primary connection)
#             if is_primary_connection and deepgram_ws:
#                 try:
#                     await deepgram_ws.close()
#                 except:
#                     pass

#     except Exception as e:
#         print("❌ Could not connect to Deepgram:", e)
#     finally:
#         # Remove this connection from active connections
#         active_connections.discard(connection_id)
        
#         # Clean up call SID tracking when the last connection closes
#         if len(active_connections) == 0:
#             # This was the last connection, reset everything
#             current_call_sid = None
#             active_call_sids.clear()
#             print(f"🔌 Last connection closed - Reset all call state")
#         else:
#             print(f"🔌 Connection closed (Remaining connections: {len(active_connections)})")
        
#         # Ensure WebSocket is closed properly
#         try:
#             if not websocket.client_state.DISCONNECTED:
#                 await websocket.close()
#         except:
#             pass






# 📞 NEW CALL CONNECTED: CAe614a76efec39a104ff627f440e9b3e5
# 🎯 Server successfully handling new request!
# ==================================================
# 🎤 Ready for user input after greeting
# 📝 User said: 'Hey. How are you?' (Full: 'Hey. How are you?')
# 💓 Keep-alive sent to Deepgram
# ⏰ 7-second timeout - processing input
# 💬 Processing user input: 'Hey. How are you?'
# 🤖 Processing query for call CAe614a76efec39a104ff627f440e9b3e5: Hey. How are you?
# 🔄 Calling Gemini API...
# 🤖 Gemini response: Hello! I'm doing great, thank you for asking.  Chitkara University offers a wide range of programs and excellent facilities;  how can I help you further today?
# 🔊 AI Speaking to CAe614a76efec39a104ff627f440e9b3e5: Hello! I'm doing great, thank you for asking.  Chitkara University offers a wide range of programs and excellent facilities;  how can I help you further today?
# 🗣️ Speaking via TwiML: Hello! I'm doing great, thank you for asking.  Chitkara University offers a wide range of proograms and excellent facilities;  how can I help you further today?
# ⏱️ Estimated speech duration: 11.4 seconds
# 💓 Keep-alive sent to Deepgram
# 💓 Keep-alive sent to Deepgram
# 🎤 Now WAITING_INPUT for call CAe614a76efec39a104ff627f440e9b3e5
# 🔊 AI Speaking to CAe614a76efec39a104ff627f440e9b3e5: Is there anything else you would like to know about Chitkara University?
# 🗣️ Speaking via TwiML: Is there anything else you would like to know about Chitkara University?
# ⏱️ Estimated speech duration: 5.8 seconds
# 🎤 Now WAITING_INPUT for call CAe614a76efec39a104ff627f440e9b3e5
# 🎤 READY FOR IMMEDIATE INPUT - You can speak now!
# 🔢 User has asked 1 questions - unlimited conversation!
# 📝 User said: 'No. Thanks. No.' (Full: 'No. Thanks. No.')
# 💓 Keep-alive sent to Deepgram
# ⏰ 7-second timeout - processing input
# 💬 Processing user input: 'No. Thanks. No.'
# 🤖 Processing query for call CAe614a76efec39a104ff627f440e9b3e5: No. Thanks. No.
# 🔄 Calling Gemini API...
# 💓 Keep-alive sent to Deepgram
# 🤖 Gemini response: I understand.  Is there anything else I can help you with regarding Chitkara University?
# 🔊 AI Speaking to CAe614a76efec39a104ff627f440e9b3e5: I understand.  Is there anything else I can help you with regarding Chitkara University?
# 🗣️ Speaking via TwiML: I understand.  Is there anything else I can help you with regarding Chitkara University?
# ⏱️ Estimated speech duration: 6.6 seconds
# 💓 Keep-alive sent to Deepgram
# 🎤 Now WAITING_INPUT for call CAe614a76efec39a104ff627f440e9b3e5
# 🔊 AI Speaking to CAe614a76efec39a104ff627f440e9b3e5: Is there anything else you would like to know about Chitkara University?
# 🗣️ Speaking via TwiML: Is there anything else you would like to know about Chitkara University?
# ⏱️ Estimated speech duration: 5.8 seconds
# 💓 Keep-alive sent to Deepgram
# 🎤 Now WAITING_INPUT for call CAe614a76efec39a104ff627f440e9b3e5
# 📝 User said: 'No.' (Full: 'No. Thanks. No. No.')
# ⏰ 7-second timeout - processing input
# 💬 Processing user input: 'No. Thanks. No. No.'
# 🤖 Processing query for call CAe614a76efec39a104ff627f440e9b3e5: No. Thanks. No. No.
# 🔄 Calling Gemini API...
# 🛑 Call stopped: CAe614a76efec39a104ff627f440e9b3e5
# INFO:     connection closed
# 🧹 Cleaned up call CAe614a76efec39a104ff627f440e9b3e5
# ============================================================
# 🧹 CALL ENDED - ALL STATE CLEANED UP
# 🔄 SERVER RESET COMPLETE
# 📞 READY FOR NEW CALLS!
# ============================================================
