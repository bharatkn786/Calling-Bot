# # import json
# # import base64
# # import asyncio
# # import websockets
# # from fastapi import WebSocket
# # from config import DEEPGRAM_URL, DEEPGRAM_API_KEY
# # from config import call_states, conversation_states, conversation_history, active_websockets
# # from state import cleanup_after_delay
# # from llm_handler import process_university_query

# # async def twilio_stream_websocket(websocket: WebSocket):
# #     await websocket.accept()
# #     call_sid = None
# #     deepgram_ws = None
# #     cleanup_done = False

# #     try:
# #         print(f"🔗 Connecting to Deepgram: {DEEPGRAM_URL}")
# #         deepgram_ws = await websockets.connect(
# #             DEEPGRAM_URL,
# #             additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
# #         )
# #         print("✅ Connected to Deepgram successfully")

# #         async def forward_audio_to_deepgram():
# #             nonlocal call_sid
# #             while True:
# #                 data = await websocket.receive_text()
# #                 message = json.loads(data)

# #                 if message["event"] == "start":
# #                     call_sid = message["start"]["callSid"]

# #                     if call_sid in active_websockets:
# #                         print(f"❌ Duplicate connection for {call_sid} - closing immediately")
# #                         return

# #                     active_websockets[call_sid] = websocket
# #                     call_states[call_sid] = {'status': 'SPEAKING'}
# #                     conversation_states[call_sid] = {'conversation_count': 0}
# #                     conversation_history[call_sid] = []
# #                     print("=" * 50)
# #                     print(f"📞 NEW CALL CONNECTED: {call_sid}")
# #                     print("🎯 Server successfully handling new request!")
# #                     print("=" * 50)

# #                     await asyncio.sleep(8.0)
# #                     if call_sid in call_states:
# #                         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
# #                         print(f"🎤 Ready for user input after greeting")

# #                 elif message["event"] == "media":
# #                     payload = base64.b64decode(message["media"]["payload"])
# #                     await deepgram_ws.send(payload)

# #                 elif message["event"] == "stop":
# #                     print(f"🛑 Call stopped: {call_sid}")
# #                     cleanup_done = True
# #                     if call_sid:
# #                         call_states.pop(call_sid, None)
# #                         conversation_states.pop(call_sid, None)
# #                         active_websockets.pop(call_sid, None)
# #                     asyncio.create_task(cleanup_after_delay())
# #                     return

# #         async def process_deepgram_transcripts():
# #             current_transcript = ""
# #             input_timer = None

# #             async def process_user_input():
# #                 nonlocal current_transcript
# #                 if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
# #                     print(f"💬 Processing user input: '{current_transcript}'")
# #                     call_states[call_sid] = {'status': 'PROCESSING'}
# #                     await process_university_query(call_sid, current_transcript)
# #                     current_transcript = ""
# #                 else:
# #                     print(f"🔇 Ignoring transcript (wrong state or empty): '{current_transcript}' - State: {call_states.get(call_sid, {}).get('status')}")

# #             async def start_input_timeout():
# #                 try:
# #                     await asyncio.sleep(7.0)
# #                     if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
# #                         print("⏰ 7-second timeout - processing input")
# #                         await process_user_input()
# #                 except asyncio.CancelledError:
# #                     pass

# #             while not cleanup_done and call_sid in call_states:
# #                 try:
# #                     message_str = await deepgram_ws.recv()
# #                     message = json.loads(message_str)

# #                     if message.get("is_final", False):
# #                         transcript = message.get("channel", {}).get("alternatives", [{}])[0].get("transcript", "").strip()

# #                         if transcript and call_sid and call_sid in call_states:
# #                             state = call_states.get(call_sid, {})

# #                             if state.get('status') == 'WAITING_INPUT':
# #                                 if current_transcript:
# #                                     current_transcript += " " + transcript
# #                                 else:
# #                                     current_transcript = transcript
# #                                 print(f"📝 User said: '{transcript}' (Full: '{current_transcript}')")

# #                                 if input_timer:
# #                                     input_timer.cancel()

# #                                 input_timer = asyncio.create_task(start_input_timeout())
# #                             else:
# #                                 print(f"🔇 Ignoring transcript (AI busy - {state.get('status')}): '{transcript}'")

# #                 except Exception as e:
# #                     print(f"🚨 Deepgram receive error or closed: {e}")
# #                     break

# #         async def keep_deepgram_alive():
# #             while not cleanup_done and call_sid in call_states:
# #                 try:
# #                     await asyncio.sleep(10)
# #                     if cleanup_done or call_sid not in call_states:
# #                         break
# #                     keep_alive_msg = json.dumps({"type": "KeepAlive"})
# #                     await deepgram_ws.send(keep_alive_msg)
# #                     print("💓 Keep-alive sent to Deepgram")
# #                 except:
# #                     break

# #         tasks = [
# #             asyncio.create_task(forward_audio_to_deepgram()),
# #             asyncio.create_task(process_deepgram_transcripts()),
# #             asyncio.create_task(keep_deepgram_alive())
# #         ]

# #         try:
# #             if not cleanup_done:
# #                 await asyncio.gather(*tasks, return_exceptions=True)
# #         except:
# #             pass

# #         if not cleanup_done and call_sid:
# #             call_states.pop(call_sid, None)
# #             conversation_states.pop(call_sid, None)
# #             active_websockets.pop(call_sid, None)
# #             print(f"🧹 Cleaned up call {call_sid}")

# #     except Exception as e:
# #         print(f"❌ Stream handler error: {e}")
# #     finally:
# #         if deepgram_ws:
# #             try:
# #                 await deepgram_ws.close()
# #             except:
# #                 pass





# import json
# import base64
# import asyncio
# import websockets
# from fastapi import WebSocket
# from config import DEEPGRAM_URL, DEEPGRAM_API_KEY
# from config import call_states, conversation_states, conversation_history, active_websockets
# from state import cleanup_after_delay
# from llm_handler import process_university_query

# async def twilio_stream_websocket(websocket: WebSocket):
#     await websocket.accept()
#     call_sid = None
#     deepgram_ws = None
#     cleanup_done = False
#     try:
#         print(f"🔗 Connecting to Deepgram: {DEEPGRAM_URL}")
#         deepgram_ws = await websockets.connect(
#             DEEPGRAM_URL,
#             additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
#         )
#         print("✅ Connected to Deepgram successfully")

#         async def forward_audio_to_deepgram():
#             nonlocal call_sid
#             while True:
#                 data = await websocket.receive_text()
#                 message = json.loads(data)

#                 if message["event"] == "start":
#                     call_sid = message["start"]["callSid"]

#                     if call_sid in active_websockets:
#                         print(f"❌ Duplicate connection for {call_sid} - closing immediately")
#                         return

#                     active_websockets[call_sid] = websocket
#                     call_states[call_sid] = {'status': 'SPEAKING'}
#                     conversation_states[call_sid] = {'conversation_count': 0}
#                     conversation_history[call_sid] = []
#                     print("=" * 50)
#                     print(f"📞 NEW CALL CONNECTED: {call_sid}")
#                     print("🎯 Server successfully handling new request!")
#                     print("=" * 50)

#                     await asyncio.sleep(8.0)
#                     if call_sid in call_states:
#                         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#                         print(f"🎤 Ready for user input after greeting")

#                 elif message["event"] == "media":
#                     payload = base64.b64decode(message["media"]["payload"])
#                     await deepgram_ws.send(payload)

#                 elif message["event"] == "stop":
#                     print(f"🛑 Call stopped: {call_sid}")
#                     cleanup_done = True
#                     if call_sid:
#                         call_states.pop(call_sid, None)
#                         conversation_states.pop(call_sid, None)
#                         active_websockets.pop(call_sid, None)
#                     asyncio.create_task(cleanup_after_delay())
#                     return

#         async def process_deepgram_transcripts():
#             current_transcript = ""
#             input_timer = None

#             async def process_user_input():
#                 nonlocal current_transcript
#                 if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                     print(f"💬 Processing user input: '{current_transcript}'")
#                     call_states[call_sid] = {'status': 'PROCESSING'}
#                     await process_university_query(call_sid, current_transcript)
#                     current_transcript = ""  # Reset transcript after processing
#                 else:
#                     print(f"🔇 Ignoring transcript (wrong state or empty): '{current_transcript}' - State: {call_states.get(call_sid, {}).get('status')}")
#                     current_transcript = ""  # Also reset transcript when ignored

#             async def start_input_timeout():
#                 try:
#                     # Use exactly 5 seconds for silence detection
#                     await asyncio.sleep(5.0)
#                     if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                         # Only process if we actually have something to process
#                         if current_transcript and len(current_transcript.strip()) > 0:
#                             print(f"⏰ 5-second silence detected - processing input: '{current_transcript}'")
#                             await process_user_input()
#                         else:
#                             print("⏰ 5-second timeout - no input to process")
#                 except asyncio.CancelledError:
#                     # Timer was cancelled because new input arrived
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
#                                 # Always accumulate user speech fragments in one continuous window
#                                 # Reset only when the system has processed the input
#                                 if 'input_start_time' not in state:
#                                     # First fragment after system spoke
#                                     call_states[call_sid]['input_start_time'] = asyncio.get_event_loop().time()
                                
#                                 # Always accumulate fragments regardless of timing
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

#                 except Exception as e:
#                     print(f"🚨 Deepgram receive error or closed: {e}")
#                     break

#         async def keep_deepgram_alive():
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

#         tasks = [
#             asyncio.create_task(forward_audio_to_deepgram()),
#             asyncio.create_task(process_deepgram_transcripts()),
#             asyncio.create_task(keep_deepgram_alive())
#         ]

#         try:
#             if not cleanup_done:
#                 await asyncio.gather(*tasks, return_exceptions=True)
#         except:
#             pass

#         if not cleanup_done and call_sid:
#             call_states.pop(call_sid, None)
#             conversation_states.pop(call_sid, None)
#             active_websockets.pop(call_sid, None)
#             print(f"🧹 Cleaned up call {call_sid}")

#     except Exception as e:
#         print(f"❌ Stream handler error: {e}")
#     finally:
#         if deepgram_ws:
#             try:
#                 await deepgram_ws.close()
#             except:
#                 pass









# import json
# import base64
# import asyncio
# import websockets
# from fastapi import WebSocket
# from config import DEEPGRAM_URL, DEEPGRAM_API_KEY
# from config import call_states, conversation_states, conversation_history, active_websockets
# from state import cleanup_after_delay
# from llm_handler import process_university_query

# async def twilio_stream_websocket(websocket: WebSocket):
#     await websocket.accept()
#     call_sid = None
#     deepgram_ws = None
#     cleanup_done = False
#     try:
#         print(f"🔗 Connecting to Deepgram: {DEEPGRAM_URL}")
#         deepgram_ws = await websockets.connect(
#             DEEPGRAM_URL,
#             additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
#         )
#         print("✅ Connected to Deepgram successfully")

#         async def forward_audio_to_deepgram():
#             nonlocal call_sid
#             while True:
#                 data = await websocket.receive_text()
#                 message = json.loads(data)

#                 if message["event"] == "start":
#                     call_sid = message["start"]["callSid"]

#                     if call_sid in active_websockets:
#                         print(f"❌ Duplicate connection for {call_sid} - closing immediately")
#                         return

#                     active_websockets[call_sid] = websocket
#                     call_states[call_sid] = {'status': 'SPEAKING'}
#                     conversation_states[call_sid] = {'conversation_count': 0}
#                     conversation_history[call_sid] = []
#                     print("=" * 50)
#                     print(f"📞 NEW CALL CONNECTED: {call_sid}")
#                     print("🎯 Server successfully handling new request!")
#                     print("=" * 50)

#                     await asyncio.sleep(8.0)
#                     if call_sid in call_states:
#                         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#                         print(f"🎤 Ready for user input after greeting")

#                 elif message["event"] == "media":
#                     payload = base64.b64decode(message["media"]["payload"])
#                     await deepgram_ws.send(payload)

#                 elif message["event"] == "stop":
#                     print(f"🛑 Call stopped: {call_sid}")
#                     cleanup_done = True
#                     if call_sid:
#                         call_states.pop(call_sid, None)
#                         conversation_states.pop(call_sid, None)
#                         active_websockets.pop(call_sid, None)
#                     asyncio.create_task(cleanup_after_delay())
#                     return

#         async def process_deepgram_transcripts():
#             current_transcript = ""
#             input_timer = None

#             async def process_user_input():
#                 nonlocal current_transcript
#                 if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                     print(f"💬 Processing user input: '{current_transcript}'")
#                     call_states[call_sid] = {'status': 'PROCESSING'}
#                     await process_university_query(call_sid, current_transcript)
#                     current_transcript = ""  # Reset transcript after processing
#                 else:
#                     print(f"🔇 Ignoring transcript (wrong state or empty): '{current_transcript}' - State: {call_states.get(call_sid, {}).get('status')}")
#                     current_transcript = ""  # Also reset transcript when ignored

#             async def start_input_timeout():
#                 try:
#                     # Use exactly 5 seconds for silence detection
#                     await asyncio.sleep(5.0)
#                     if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                         # Only process if we actually have something to process
#                         if current_transcript and len(current_transcript.strip()) > 0:
#                             print(f"⏰ 5-second silence detected - processing input: '{current_transcript}'")
#                             await process_user_input()
#                         else:
#                             print("⏰ 5-second timeout - no input to process")
#                 except asyncio.CancelledError:
#                     # Timer was cancelled because new input arrived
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
#                                 # Always accumulate user speech fragments in one continuous window
#                                 # Reset only when the system has processed the input
#                                 if 'input_start_time' not in state:
#                                     # First fragment after system spoke
#                                     call_states[call_sid]['input_start_time'] = asyncio.get_event_loop().time()
                                
#                                 # Always accumulate fragments regardless of timing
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

#                 except Exception as e:
#                     print(f"🚨 Deepgram receive error or closed: {e}")
#                     break

#         async def keep_deepgram_alive():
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

#         tasks = [
#             asyncio.create_task(forward_audio_to_deepgram()),
#             asyncio.create_task(process_deepgram_transcripts()),
#             asyncio.create_task(keep_deepgram_alive())
#         ]

#         try:
#             if not cleanup_done:
#                 await asyncio.gather(*tasks, return_exceptions=True)
#         except:
#             pass

#         if not cleanup_done and call_sid:
#             call_states.pop(call_sid, None)
#             conversation_states.pop(call_sid, None)
#             active_websockets.pop(call_sid, None)
#             print(f"🧹 Cleaned up call {call_sid}")

#     except Exception as e:
#         print(f"❌ Stream handler error: {e}")
#     finally:
#         if deepgram_ws:
#             try:
#                 await deepgram_ws.close()
#             except:
#                 pass



#working fine before data.py


# import json, base64, asyncio, websockets, random
# from fastapi import WebSocket
# from config import DEEPGRAM_URL, DEEPGRAM_API_KEY
# from config import call_states, conversation_states, conversation_history, active_websockets
# from state import cleanup_after_delay
# from llm_handler import process_university_query

# # Global variable to store transcript
# current_transcript = ""

# async def connect_to_deepgram(retries: int = 3, base_delay: float = 2.0):
#     """Try to connect to Deepgram with retry/backoff"""
#     for attempt in range(retries):
#         try:
#             ws = await asyncio.wait_for(
#                 websockets.connect(
#                     DEEPGRAM_URL,
#                     additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
#                 ),
#                 timeout=10,
#             )
#             print("✅ Connected to Deepgram successfully")
#             return ws
#         except Exception as e:
#             wait = base_delay * (2 ** attempt) + random.random()
#             print(f"⚠️ Deepgram connect failed (attempt {attempt+1}) → retrying in {wait:.1f}s | {e}")
#             await asyncio.sleep(wait)
#     print("❌ Could not connect to Deepgram after retries")
#     return None


# async def twilio_stream_websocket(websocket: WebSocket):
#     await websocket.accept()
#     call_sid, deepgram_ws, cleanup_done = None, None, False

#     try:
#         deepgram_ws = await connect_to_deepgram()
#         if not deepgram_ws:
#             return  # abort if cannot connect

#         async def forward_audio_to_deepgram():
#             nonlocal call_sid, deepgram_ws
#             while True:
#                 try:
#                     data = await websocket.receive_text()
#                     message = json.loads(data)

#                     if message["event"] == "start":
#                         call_sid = message["start"]["callSid"]
#                         if call_sid in active_websockets:
#                             print(f"❌ Duplicate call {call_sid} - closing")
#                             return
#                         active_websockets[call_sid] = websocket
#                         call_states[call_sid] = {"status": "SPEAKING"}
#                         conversation_states[call_sid] = {"conversation_count": 0}
#                         conversation_history[call_sid] = []
#                         print(f"📞 NEW CALL CONNECTED: {call_sid}")

#                         await asyncio.sleep(8.0)
#                         if call_sid in call_states:
#                             call_states[call_sid] = {
#                                 "status": "WAITING_INPUT",
#                                 "input_start_time": asyncio.get_event_loop().time(),
#                             }
#                             print("🎤 Ready for user input")

#                     elif message["event"] == "media":
#                         payload = base64.b64decode(message["media"]["payload"])
#                         try:
#                             await deepgram_ws.send(payload)
#                         except Exception as e:
#                             print(f"🚨 Lost Deepgram during send: {e}")
#                             deepgram_ws = await connect_to_deepgram()
#                             if not deepgram_ws:
#                                 break

#                     elif message["event"] == "stop":
#                         print(f"🛑 Call stopped: {call_sid}")
#                         cleanup()
#                         return

#                 except Exception as e:
#                     print(f"🚨 Twilio stream error: {e}")
#                     break

#         async def process_deepgram_transcripts():
#             nonlocal deepgram_ws
#             global current_transcript  # Use the global transcript variable
#             input_timer = None
            
#             # Reset the global transcript at the beginning
#             current_transcript = ""

#             async def process_user_input():
#                 global current_transcript  # Ensure we're using the global variable
#                 if call_sid and call_states.get(call_sid, {}).get("status") == "WAITING_INPUT":
#                     print(f"💬 Processing: '{current_transcript}'")
#                     call_states[call_sid] = {"status": "PROCESSING"}
#                     await process_university_query(call_sid, current_transcript)
#                     current_transcript = ""  # Reset transcript after processing
#                 else:
#                     current_transcript = ""  # Reset transcript when ignored

#             async def start_input_timeout():
#                 global current_transcript  # Declare global first
#                 try:
#                     await asyncio.sleep(5.0)
#                     if call_sid in call_states and call_states[call_sid].get("status") == "WAITING_INPUT":
#                         if current_transcript.strip():
#                             print(f"⏰ Silence detected - processing: '{current_transcript}'")
#                             await process_user_input()
#                         else:
#                             print("⏰ Timeout - no input")
#                 except asyncio.CancelledError:
#                     # Timer was cancelled because new input arrived
#                     pass

#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     msg = await deepgram_ws.recv()
#                     message = json.loads(msg)

#                     if message.get("is_final", False):
#                         transcript = (
#                             message.get("channel", {}).get("alternatives", [{}])[0].get("transcript", "").strip()
#                         )
#                         if transcript and call_sid in call_states:
#                             state = call_states[call_sid]
#                             if state.get("status") == "WAITING_INPUT":
#                                 # No need to redeclare global here since it's already declared at function level
#                                 # Update the transcript
#                                 current_transcript = f"{current_transcript} {transcript}".strip()
#                                 print(f"📝 User said: '{transcript}' (Full: '{current_transcript}')")
#                                 if input_timer:
#                                     input_timer.cancel()
#                                 input_timer = asyncio.create_task(start_input_timeout())
#                             else:
#                                 print(f"🔇 Ignoring transcript (status={state.get('status')})")
#                 except Exception as e:
#                     print(f"🚨 Deepgram receive error: {e}")
#                     deepgram_ws = await connect_to_deepgram()
#                     if not deepgram_ws:
#                         break

#         async def keep_deepgram_alive():
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     await asyncio.sleep(10)
#                     await deepgram_ws.send(json.dumps({"type": "KeepAlive"}))
#                     print("💓 Keep-alive sent")
#                 except:
#                     break

#         def cleanup():
#             nonlocal cleanup_done
#             cleanup_done = True
#             if call_sid:
#                 call_states.pop(call_sid, None)
#                 conversation_states.pop(call_sid, None)
#                 active_websockets.pop(call_sid, None)
#                 asyncio.create_task(cleanup_after_delay())
#                 print(f"🧹 Cleaned up call {call_sid}")

#         await asyncio.gather(
#             forward_audio_to_deepgram(),
#             process_deepgram_transcripts(),
#             keep_deepgram_alive(),
#         )

#     except Exception as e:
#         print(f"❌ Stream handler error: {e}")
#     finally:
#         if deepgram_ws:
#             try:
#                 await deepgram_ws.close()
#             except:
#                 pass













# import json
# import base64
# import asyncio
# import websockets
# from fastapi import WebSocket
# from config import DEEPGRAM_URL, DEEPGRAM_API_KEY
# from config import call_states, conversation_states, conversation_history, active_websockets
# from state import cleanup_after_delay
# from llm_handler import process_university_query

# async def twilio_stream_websocket(websocket: WebSocket):
#     await websocket.accept()
#     call_sid = None
#     deepgram_ws = None
#     cleanup_done = False
#     try:
#         print(f"🔗 Connecting to Deepgram: {DEEPGRAM_URL}")
#         deepgram_ws = await websockets.connect(
#             DEEPGRAM_URL,
#             additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
#         )
#         print("✅ Connected to Deepgram successfully")

#         async def forward_audio_to_deepgram():
#             nonlocal call_sid
#             while True:
#                 data = await websocket.receive_text()
#                 message = json.loads(data)

#                 if message["event"] == "start":
#                     call_sid = message["start"]["callSid"]

#                     if call_sid in active_websockets:
#                         print(f"❌ Duplicate connection for {call_sid} - closing immediately")
#                         return

#                     active_websockets[call_sid] = websocket
#                     call_states[call_sid] = {'status': 'SPEAKING'}
#                     conversation_states[call_sid] = {'conversation_count': 0}
#                     conversation_history[call_sid] = []
#                     print("=" * 50)
#                     print(f"📞 NEW CALL CONNECTED: {call_sid}")
#                     print("🎯 Server successfully handling new request!")
#                     print("=" * 50)

#                     await asyncio.sleep(8.0)
#                     if call_sid in call_states:
#                         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#                         print(f"🎤 Ready for user input after greeting")

#                 elif message["event"] == "media":
#                     payload = base64.b64decode(message["media"]["payload"])
#                     await deepgram_ws.send(payload)

#                 elif message["event"] == "stop":
#                     print(f"🛑 Call stopped: {call_sid}")
#                     cleanup_done = True
#                     if call_sid:
#                         call_states.pop(call_sid, None)
#                         conversation_states.pop(call_sid, None)
#                         active_websockets.pop(call_sid, None)
#                     asyncio.create_task(cleanup_after_delay())
#                     return

#         async def process_deepgram_transcripts():
#             current_transcript = ""
#             input_timer = None

#             async def process_user_input():
#                 nonlocal current_transcript
#                 if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                     print(f"💬 Processing user input: '{current_transcript}'")
#                     call_states[call_sid] = {'status': 'PROCESSING'}
#                     await process_university_query(call_sid, current_transcript)
#                     current_transcript = ""  # Reset transcript after processing
#                 else:
#                     print(f"🔇 Ignoring transcript (wrong state or empty): '{current_transcript}' - State: {call_states.get(call_sid, {}).get('status')}")
#                     current_transcript = ""  # Also reset transcript when ignored

#             async def start_input_timeout():
#                 try:
#                     # Use exactly 5 seconds for silence detection
#                     await asyncio.sleep(5.0)
#                     if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
#                         # Only process if we actually have something to process
#                         if current_transcript and len(current_transcript.strip()) > 0:
#                             print(f"⏰ 5-second silence detected - processing input: '{current_transcript}'")
#                             await process_user_input()
#                         else:
#                             print("⏰ 5-second timeout - no input to process")
#                 except asyncio.CancelledError:
#                     # Timer was cancelled because new input arrived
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
#                                 # Always accumulate user speech fragments in one continuous window
#                                 # Reset only when the system has processed the input
#                                 if 'input_start_time' not in state:
#                                     # First fragment after system spoke
#                                     call_states[call_sid]['input_start_time'] = asyncio.get_event_loop().time()
                                
#                                 # Always accumulate fragments regardless of timing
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

#                 except Exception as e:
#                     print(f"🚨 Deepgram receive error or closed: {e}")
#                     break

#         async def keep_deepgram_alive():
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

#         tasks = [
#             asyncio.create_task(forward_audio_to_deepgram()),
#             asyncio.create_task(process_deepgram_transcripts()),
#             asyncio.create_task(keep_deepgram_alive())
#         ]

#         try:
#             if not cleanup_done:
#                 await asyncio.gather(*tasks, return_exceptions=True)
#         except:
#             pass

#         if not cleanup_done and call_sid:
#             call_states.pop(call_sid, None)
#             conversation_states.pop(call_sid, None)
#             active_websockets.pop(call_sid, None)
#             print(f"🧹 Cleaned up call {call_sid}")

#     except Exception as e:
#         print(f"❌ Stream handler error: {e}")
#     finally:
#         if deepgram_ws:
#             try:
#                 await deepgram_ws.close()
#             except:
#                 pass





# import json, base64, asyncio, websockets, random
# from fastapi import WebSocket
# from config import DEEPGRAM_URL, DEEPGRAM_API_KEY
# from config import call_states, conversation_states, conversation_history, active_websockets
# from state import cleanup_after_delay
# from llm_handler import process_university_query

# # Global variable to store transcript
# current_transcript = ""

# async def connect_to_deepgram(retries: int = 3, base_delay: float = 2.0):
#     """Try to connect to Deepgram with retry/backoff"""
#     for attempt in range(retries):
#         try:
#             ws = await asyncio.wait_for(
#                 websockets.connect(
#                     DEEPGRAM_URL,
#                     additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
#                 ),
#                 timeout=10,
#             )
#             print("✅ Connected to Deepgram successfully")
#             return ws
#         except Exception as e:
#             wait = base_delay * (2 ** attempt) + random.random()
#             print(f"⚠️ Deepgram connect failed (attempt {attempt+1}) → retrying in {wait:.1f}s | {e}")
#             await asyncio.sleep(wait)
#     print("❌ Could not connect to Deepgram after retries")
#     return None


# async def twilio_stream_websocket(websocket: WebSocket):
#     await websocket.accept()
#     call_sid, deepgram_ws, cleanup_done = None, None, False

#     try:
#         deepgram_ws = await connect_to_deepgram()
#         if not deepgram_ws:
#             return  # abort if cannot connect

#         async def forward_audio_to_deepgram():
#             nonlocal call_sid, deepgram_ws
#             while True:
#                 try:
#                     data = await websocket.receive_text()
#                     message = json.loads(data)

#                     if message["event"] == "start":
#                         call_sid = message["start"]["callSid"]
#                         if call_sid in active_websockets:
#                             print(f"❌ Duplicate call {call_sid} - closing")
#                             return
#                         active_websockets[call_sid] = websocket
#                         call_states[call_sid] = {"status": "SPEAKING"}
#                         conversation_states[call_sid] = {"conversation_count": 0}
#                         conversation_history[call_sid] = []
#                         print(f"📞 NEW CALL CONNECTED: {call_sid}")

#                         await asyncio.sleep(8.0)
#                         if call_sid in call_states:
#                             call_states[call_sid] = {
#                                 "status": "WAITING_INPUT",
#                                 "input_start_time": asyncio.get_event_loop().time(),
#                             }
#                             print("🎤 Ready for user input")

#                     elif message["event"] == "media":
#                         payload = base64.b64decode(message["media"]["payload"])
#                         try:
#                             await deepgram_ws.send(payload)
#                         except Exception as e:
#                             print(f"🚨 Lost Deepgram during send: {e}")
#                             deepgram_ws = await connect_to_deepgram()
#                             if not deepgram_ws:
#                                 break

#                     elif message["event"] == "stop":
#                         print(f"🛑 Call stopped: {call_sid}")
#                         cleanup()
#                         return

#                 except Exception as e:
#                     print(f"🚨 Twilio stream error: {e}")
#                     break

#         async def process_deepgram_transcripts():
#             nonlocal deepgram_ws
#             global current_transcript  # Use the global transcript variable
#             input_timer = None
            
#             # Reset the global transcript at the beginning
#             current_transcript = ""

#             async def process_user_input():
#                 global current_transcript  # Ensure we're using the global variable
#                 if call_sid and call_states.get(call_sid, {}).get("status") == "WAITING_INPUT":
#                     print(f"💬 Processing: '{current_transcript}'")
#                     call_states[call_sid] = {"status": "PROCESSING"}
#                     await process_university_query(call_sid, current_transcript)
#                     current_transcript = ""  # Reset transcript after processing
#                 else:
#                     current_transcript = ""  # Reset transcript when ignored

#             async def start_input_timeout():
#                 global current_transcript  # Declare global first
#                 try:
#                     await asyncio.sleep(5.0)
#                     if call_sid in call_states and call_states[call_sid].get("status") == "WAITING_INPUT":
#                         if current_transcript.strip():
#                             print(f"⏰ Silence detected - processing: '{current_transcript}'")
#                             await process_user_input()
#                         else:
#                             print("⏰ Timeout - no input")
#                 except asyncio.CancelledError:
#                     # Timer was cancelled because new input arrived
#                     pass

#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     msg = await deepgram_ws.recv()
#                     message = json.loads(msg)

#                     if message.get("is_final", False):
#                         transcript = (
#                             message.get("channel", {}).get("alternatives", [{}])[0].get("transcript", "").strip()
#                         )
#                         if transcript and call_sid in call_states:
#                             state = call_states[call_sid]
#                             if state.get("status") == "WAITING_INPUT":
#                                 # No need to redeclare global here since it's already declared at function level
#                                 # Update the transcript
#                                 current_transcript = f"{current_transcript} {transcript}".strip()
#                                 print(f"📝 User said: '{transcript}' (Full: '{current_transcript}')")
#                                 if input_timer:
#                                     input_timer.cancel()
#                                 input_timer = asyncio.create_task(start_input_timeout())
#                             else:
#                                 print(f"🔇 Ignoring transcript (status={state.get('status')})")
#                 except Exception as e:
#                     print(f"🚨 Deepgram receive error: {e}")
#                     deepgram_ws = await connect_to_deepgram()
#                     if not deepgram_ws:
#                         break

#         async def keep_deepgram_alive():
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     await asyncio.sleep(10)
#                     await deepgram_ws.send(json.dumps({"type": "KeepAlive"}))
#                     print("💓 Keep-alive sent")
#                 except:
#                     break

#         def cleanup():
#             nonlocal cleanup_done
#             cleanup_done = True
#             if call_sid:
#                 call_states.pop(call_sid, None)
#                 conversation_states.pop(call_sid, None)
#                 active_websockets.pop(call_sid, None)
#                 asyncio.create_task(cleanup_after_delay())
#                 print(f"🧹 Cleaned up call {call_sid}")

#         await asyncio.gather(
#             forward_audio_to_deepgram(),
#             process_deepgram_transcripts(),
#             keep_deepgram_alive(),
#         )

#     except Exception as e:
#         print(f"❌ Stream handler error: {e}")
#     finally:
#         if deepgram_ws:
#             try:
#                 await deepgram_ws.close()
#             except:
#                 pass





# import json, base64, asyncio, websockets, random
# from fastapi import WebSocket
# from config import DEEPGRAM_URL, DEEPGRAM_API_KEY
# from config import call_states, conversation_states, conversation_history, active_websockets
# from state import cleanup_after_delay
# from llm_handler import process_university_query

# # NOTE: current_transcript is now correctly scoped per-call inside twilio_stream_websocket to avoid cross-call leaks.

# async def connect_to_deepgram(retries: int = 3, base_delay: float = 2.0):
#     """Try to connect to Deepgram with retry/backoff"""
#     for attempt in range(retries):
#         try:
#             ws = await asyncio.wait_for(
#                 websockets.connect(
#                     DEEPGRAM_URL,
#                     additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
#                 ),
#                 timeout=10,
#             )
#             print("✅ Connected to Deepgram successfully")
#             return ws
#         except Exception as e:
#             wait = base_delay * (2 ** attempt) + random.random()
#             print(f"⚠️ Deepgram connect failed (attempt {attempt+1}) → retrying in {wait:.1f}s | {e}")
#             await asyncio.sleep(wait)
#     print("❌ Could not connect to Deepgram after retries")
#     return None


# async def twilio_stream_websocket(websocket: WebSocket):
#     await websocket.accept()
#     call_sid, deepgram_ws, cleanup_done = None, None, False
#     # Per-call transcript buffer
#     current_transcript = ""

#     try:
#         deepgram_ws = await connect_to_deepgram()
#         if not deepgram_ws:
#             return  # abort if cannot connect

#         # ----------------------------
#         # Silence timer helpers
#         # ----------------------------
#         input_timer = None
#         silence_timeout_count = 0
#         MAX_SILENCE_TIMEOUTS = 3
#         INITIAL_SILENCE_TIMEOUT = 7.0
#         MID_SPEECH_SILENCE_TIMEOUT = 5.0
#         speech_detected = False
#         silence_prompt = "Are you still there? Do you want to ask anything?"
#         end_prompt = "No response received. Ending the call. Goodbye!"
        
#         def create_new_silence_timer():
#             """Helper function to create and manage a new silence timer."""
#             nonlocal input_timer
#             if input_timer and not input_timer.done():
#                 input_timer.cancel()
#             print("🔄 Starting new silence timer")
#             input_timer = asyncio.create_task(start_input_timeout())

#         async def send_twilio_speak_prompt(prompt, hangup=False):
#             from tts import speak_and_wait
#             if call_sid:
#                 await speak_and_wait(call_sid, prompt, hangup=hangup)
#                 print(f"🔊 AI Speaking: '{prompt}' {'(and ending call)' if hangup else '(complete)'}")

#         async def process_user_input():
#             nonlocal current_transcript, input_timer, silence_timeout_count, speech_detected
#             if call_sid and call_states.get(call_sid, {}).get("status") == "WAITING_INPUT":
#                 print(f"💬 Processing: '{current_transcript}'")
                
#                 processed_transcript = current_transcript
#                 current_transcript = ""  # Reset immediately
#                 print(f"🔄 Transcript reset for processing: '{processed_transcript}'")
                
#                 if call_sid in call_states:
#                     call_states[call_sid] = {"status": "PROCESSING"}
#                 await process_university_query(call_sid, processed_transcript)

#                 # After AI finishes, check if call still exists before going back to waiting
#                 if call_sid in call_states:
#                     call_states[call_sid] = {
#                         "status": "WAITING_INPUT",
#                         "input_start_time": asyncio.get_event_loop().time(),
#                     }
#                     print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")
#                     current_transcript = ""
#                     print(f"🧹 Transcript cleared for next question")
#                     silence_timeout_count = 0
#                     speech_detected = False
#                     create_new_silence_timer()
#             else:
#                 current_transcript = ""

#         async def start_input_timeout():
#             nonlocal silence_timeout_count, speech_detected, current_transcript
#             try:
#                 timeout_duration = MID_SPEECH_SILENCE_TIMEOUT if speech_detected else INITIAL_SILENCE_TIMEOUT
#                 print(f"⏰ Starting silence detection with {timeout_duration}s timeout {'(after speech)' if speech_detected else '(initial)'}")
                
#                 await asyncio.sleep(timeout_duration)
                
#                 current_state = call_states.get(call_sid)
#                 if not current_state:
#                     print("⏰ Call no longer active, exiting timeout")
#                     return
                
#                 if current_state.get("status") != "WAITING_INPUT":
#                     print(f"⏰ Call not in WAITING_INPUT status ({current_state.get('status')}), exiting timeout")
#                     return
                
#                 if current_transcript.strip():
#                     print(f"⏰ User input detected - processing: '{current_transcript}'")
#                     await process_user_input()
#                 else:
#                     silence_timeout_count += 1
#                     print(f"⏰ Timeout {silence_timeout_count}/{MAX_SILENCE_TIMEOUTS} - no input detected")
                    
#                     if silence_timeout_count < MAX_SILENCE_TIMEOUTS:
#                         print(f"⏰ Prompting user: '{silence_prompt}'")
#                         await send_twilio_speak_prompt(silence_prompt)
#                         await asyncio.sleep(1.0)
                        
#                         if call_states.get(call_sid, {}).get("status") == "WAITING_INPUT":
#                             print(f"⏰ Restarting silence timer after prompt (timeout {silence_timeout_count}/{MAX_SILENCE_TIMEOUTS})")
#                             speech_detected = False
#                             create_new_silence_timer()
#                         else:
#                             print(f"⏰ Call not in WAITING_INPUT status after prompt, not restarting timer")
#                     else:
#                         print(f"⏰ Max timeouts ({MAX_SILENCE_TIMEOUTS}) reached - ending call")
#                         await send_twilio_speak_prompt(end_prompt, hangup=True)
#                         cleanup()
#             except asyncio.CancelledError:
#                 print("⏰ Timer cancelled - new input received")
#                 pass

#         # ----------------------------
#         # Forward audio to Deepgram
#         # ----------------------------
#         async def forward_audio_to_deepgram():
#             nonlocal call_sid, deepgram_ws
#             while True:
#                 try:
#                     data = await websocket.receive_text()
#                     message = json.loads(data)

#                     if message["event"] == "start":
#                         call_sid = message["start"]["callSid"]
#                         if call_sid in active_websockets:
#                             print(f"❌ Duplicate call {call_sid} - closing")
#                             return
#                         active_websockets[call_sid] = websocket
#                         call_states[call_sid] = {"status": "SPEAKING"}
#                         conversation_states[call_sid] = {"conversation_count": 0}
#                         conversation_history[call_sid] = []
#                         print(f"📞 NEW CALL CONNECTED: {call_sid}")

#                         await asyncio.sleep(1.0)
#                         if call_sid in call_states:
#                             call_states[call_sid] = {
#                                 "status": "WAITING_INPUT",
#                                 "input_start_time": asyncio.get_event_loop().time(),
#                             }
#                             print("🎤 Ready for user input")
#                             silence_timeout_count = 0
#                             speech_detected = False
#                             create_new_silence_timer()

#                     elif message["event"] == "media":
#                         payload = base64.b64decode(message["media"]["payload"])
#                         # --- FIX: Don't check connection state, just try to send and handle exception ---
#                         try:
#                             if deepgram_ws:
#                                 await deepgram_ws.send(payload)
#                         except websockets.exceptions.ConnectionClosed:
#                             print("🚨 Deepgram connection closed on send. Reconnecting...")
#                             deepgram_ws = await connect_to_deepgram()
#                             if not deepgram_ws:
#                                 break
#                         except Exception as e:
#                             print(f"🚨 Unhandled error during Deepgram send: {e}")
#                             deepgram_ws = await connect_to_deepgram()
#                             if not deepgram_ws:
#                                 break

#                     elif message["event"] == "stop":
#                         print(f"🛑 Call stopped: {call_sid}")
#                         cleanup()
#                         return

#                 except Exception as e:
#                     print(f"🚨 Twilio stream error: {e}")
#                     break

#         # ----------------------------
#         # Process transcripts from Deepgram
#         # ----------------------------
#         async def process_deepgram_transcripts():
#             nonlocal deepgram_ws, current_transcript
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     if not deepgram_ws:
#                         await asyncio.sleep(0.5)
#                         continue
                    
#                     msg = await deepgram_ws.recv()
#                     message = json.loads(msg)

#                     if message.get("is_final", False):
#                         transcript = (
#                             message.get("channel", {}).get("alternatives", [{}])[0].get("transcript", "").strip()
#                         )
#                         state = call_states.get(call_sid)
#                         if transcript and state and state.get("status") == "WAITING_INPUT":
#                             current_transcript = f"{current_transcript} {transcript}".strip()
#                             print(f"📝 User said: '{transcript}' (Full: '{current_transcript}')")
#                             speech_detected = True
#                             create_new_silence_timer()
#                         elif transcript:
#                             print(f"🔇 Ignoring transcript (status={state.get('status') if state else 'N/A'}) - transcript: '{transcript}'")
#                 except websockets.exceptions.ConnectionClosed as e:
#                     print(f"🚨 Deepgram connection closed on receive: {e}. Reconnecting...")
#                     deepgram_ws = await connect_to_deepgram()
#                     if not deepgram_ws:
#                         break
#                 except Exception as e:
#                     print(f"🚨 Deepgram receive error: {e}")
#                     deepgram_ws = await connect_to_deepgram()
#                     if not deepgram_ws:
#                         break

#         # ----------------------------
#         # Keep connection alive
#         # ----------------------------
#         async def keep_deepgram_alive():
#             while not cleanup_done and call_sid in call_states:
#                 try:
#                     await asyncio.sleep(10)
#                     # --- FIX: Don't check connection state, just try to send and handle exception ---
#                     if deepgram_ws:
#                         await deepgram_ws.send(json.dumps({"type": "KeepAlive"}))
#                         print("💓 Keep-alive sent")
#                 except websockets.exceptions.ConnectionClosed:
#                     print("💓 Deepgram connection closed, stopping keep-alive.")
#                     break
#                 except Exception as e:
#                     print(f"💓 Could not send keep-alive, connection may be lost: {e}")
#                     break

#         # ----------------------------
#         # Cleanup
#         # ----------------------------
#         def cleanup():
#             nonlocal cleanup_done, input_timer
#             if cleanup_done:
#                 return
#             cleanup_done = True
#             if input_timer and not input_timer.done():
#                 input_timer.cancel()
#             if call_sid:
#                 call_states.pop(call_sid, None)
#                 conversation_states.pop(call_sid, None)
#                 active_websockets.pop(call_sid, None)
#                 asyncio.create_task(cleanup_after_delay())
#                 print(f"🧹 Cleaned up call {call_sid}")

#         # Run tasks concurrently
#         await asyncio.gather(
#             forward_audio_to_deepgram(),
#             process_deepgram_transcripts(),
#             keep_deepgram_alive(),
#         )

#     except Exception as e:
#         print(f"❌ Stream handler error: {e}")
#     finally:
#         cleanup() # Ensure cleanup is always called
#         if deepgram_ws:
#             try:
#                 await deepgram_ws.close()
#             except:
#                 pass






import json, base64, asyncio, websockets, random
from fastapi import WebSocket
from config import DEEPGRAM_URL, DEEPGRAM_API_KEY
from config import call_states, conversation_states, conversation_history, active_websockets
from state import cleanup_after_delay
from llm_handler import process_university_query

# NOTE: current_transcript moved per-call inside twilio_stream_websocket to avoid cross-call leaks


async def connect_to_deepgram(retries: int = 3, base_delay: float = 2.0):
    """Try to connect to Deepgram with retry/backoff"""
    for attempt in range(retries):
        try:
            ws = await asyncio.wait_for(
                websockets.connect(
                    DEEPGRAM_URL,
                    additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
                ),
                timeout=10,
            )
            print("✅ Connected to Deepgram successfully")
            return ws
        except Exception as e:
            wait = base_delay * (2 ** attempt) + random.random()
            print(f"⚠️ Deepgram connect failed (attempt {attempt+1}) → retrying in {wait:.1f}s | {e}")
            await asyncio.sleep(wait)
    print("❌ Could not connect to Deepgram after retries")
    return None


async def twilio_stream_websocket(websocket: WebSocket):
    await websocket.accept()
    call_sid, deepgram_ws, cleanup_done = None, None, False
    # Per-call transcript buffer (was previously a module-level global which caused cross-call interference)
    current_transcript = ""

    try:
        deepgram_ws = await connect_to_deepgram()
        if not deepgram_ws:
            return  # abort if cannot connect

        # ----------------------------
        # Silence timer helpers
        # ----------------------------
        input_timer = None
        silence_timeout_count = 0
        MAX_SILENCE_TIMEOUTS = 3
        INITIAL_SILENCE_TIMEOUT = 7.0  # 7 seconds for initial silence (when no speech detected yet)
        MID_SPEECH_SILENCE_TIMEOUT = 5.0  # 5 seconds for silence after speech has started
        speech_detected = False  # Flag to track if any speech has been detected in this turn
        silence_prompt = "Are you still there? Do you want to ask anything?"
        end_prompt = "No response received. Ending the call. Goodbye!"
        
        def create_new_silence_timer():
            """Helper function to create a new silence timer"""
            nonlocal input_timer
            if input_timer and not input_timer.done():
                input_timer.cancel()
            print("🔄 Starting new silence timer")
            input_timer = asyncio.create_task(start_input_timeout())

        async def send_twilio_speak_prompt(prompt, hangup=False):
            from tts import speak_and_wait  # local import to avoid circular dependency
            if call_sid:
                await speak_and_wait(call_sid, prompt, hangup=hangup)
                # Important: tts.speak_and_wait changes the call state to WAITING_INPUT at the end
                # Unless hangup=True, in which case it will terminate the call
                print(f"🔊 AI Speaking: '{prompt}' {'(and ending call)' if hangup else '(complete)'}")

        async def process_user_input():
            nonlocal current_transcript
            nonlocal input_timer, silence_timeout_count, speech_detected  # make sure timer can be restarted
            if call_sid and call_states.get(call_sid, {}).get("status") == "WAITING_INPUT":
                print(f"💬 Processing: '{current_transcript}'")
                
                # Immediately reset transcript when we start processing to prevent concatenation
                processed_transcript = current_transcript
                current_transcript = ""  # Reset immediately
                print(f"🔄 Transcript reset for processing: '{processed_transcript}'")
                
                call_states[call_sid] = {"status": "PROCESSING"}
                await process_university_query(call_sid, processed_transcript)
                # Transcript already reset above

                # After AI finishes, go back to waiting and restart silence detection
                if call_sid in call_states:
                    call_states[call_sid] = {
                        "status": "WAITING_INPUT",
                        "input_start_time": asyncio.get_event_loop().time(),
                    }
                    print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")

                    # Ensure transcript is clean for next question
                    current_transcript = ""
                    print(f"🧹 Transcript cleared for next question")

                    # Always reset the silence counter when user provides input
                    silence_timeout_count = 0
                    
                    # Reset speech detection flag for the new turn - will use initial (longer) timeout
                    speech_detected = False
                    
                    # Create a new timer task
                    create_new_silence_timer()
            else:
                current_transcript = ""

        async def start_input_timeout():
            nonlocal silence_timeout_count, speech_detected, current_transcript
            try:
                # Choose timeout based on whether speech has been detected
                timeout_duration = MID_SPEECH_SILENCE_TIMEOUT if speech_detected else INITIAL_SILENCE_TIMEOUT
                print(f"⏰ Starting silence detection with {timeout_duration}s timeout {'(after speech)' if speech_detected else '(initial)'}")
                
                # Run one timeout cycle at a time (no while loop needed)
                await asyncio.sleep(timeout_duration)
                
                # Check if call is still active and in waiting state
                if call_sid not in call_states:
                    print("⏰ Call no longer active, exiting timeout")
                    return
                
                if call_states[call_sid].get("status") != "WAITING_INPUT":
                    print(f"⏰ Call not in WAITING_INPUT status ({call_states[call_sid].get('status')}), exiting timeout")
                    return
                
                # Check if user has spoken
                if current_transcript.strip():
                    print(f"⏰ User input detected - processing: '{current_transcript}'")
                    await process_user_input()
                    # No need to reset silence_timeout_count here as it's done in process_user_input
                    # No need to break - this function will exit naturally
                else:
                    # No input detected - increment timeout counter
                    silence_timeout_count += 1
                    print(f"⏰ Timeout {silence_timeout_count}/{MAX_SILENCE_TIMEOUTS} - no input detected")
                    
                    if silence_timeout_count < MAX_SILENCE_TIMEOUTS:
                        # Still have attempts left - prompt user and restart timer
                        print(f"⏰ Prompting user: '{silence_prompt}'")
                        await send_twilio_speak_prompt(silence_prompt)
                        
                        # TTS changes the call status to SPEAKING and then back to WAITING_INPUT
                        # We need to wait a small amount to let TTS complete and status to change back
                        await asyncio.sleep(1.0)
                        
                        # Now create a new timer only if we're in WAITING_INPUT state
                        if call_sid in call_states and call_states[call_sid].get("status") == "WAITING_INPUT":
                            print(f"⏰ Restarting silence timer after prompt (timeout {silence_timeout_count}/{MAX_SILENCE_TIMEOUTS})")
                            
                            # Reset speech detection flag after system prompt
                            # This ensures we use the longer initial timeout again
                            speech_detected = False
                            
                            # Use the helper function to ensure consistent timer creation
                            create_new_silence_timer()
                        else:
                            print(f"⏰ Call not in WAITING_INPUT status after prompt, not restarting timer")
                    else:
                        # Max timeouts reached - end the call
                        print(f"⏰ Max timeouts ({MAX_SILENCE_TIMEOUTS}) reached - ending call")
                        await send_twilio_speak_prompt(end_prompt, hangup=True)
                        # The speak_and_wait function will handle cleanup when hangup=True
                        # But let's also call cleanup() here to ensure all resources are released
                        cleanup()
            except asyncio.CancelledError:
                # Timer was cancelled because new input arrived
                print("⏰ Timer cancelled - new input received")
                pass

        # ----------------------------
        # Forward audio to Deepgram
        # ----------------------------
        async def forward_audio_to_deepgram():
            nonlocal call_sid, deepgram_ws, input_timer
            while True:
                try:
                    data = await websocket.receive_text()
                    message = json.loads(data)

                    if message["event"] == "start":
                        call_sid = message["start"]["callSid"]
                        if call_sid in active_websockets:
                            print(f"❌ Duplicate call {call_sid} - closing")
                            return
                        active_websockets[call_sid] = websocket
                        call_states[call_sid] = {"status": "SPEAKING"}
                        conversation_states[call_sid] = {"conversation_count": 0}
                        conversation_history[call_sid] = []
                        print(f"📞 NEW CALL CONNECTED: {call_sid}")

                        # Wait a bit before expecting input
                        await asyncio.sleep(1.0)# changed from 8 to 1
                        if call_sid in call_states:
                            call_states[call_sid] = {
                                "status": "WAITING_INPUT",
                                "input_start_time": asyncio.get_event_loop().time(),
                            }
                            print("🎤 Ready for user input")

                            # Reset the silence counter at the start of the call
                            silence_timeout_count = 0
                            
                            # Reset speech detection flag for a new call
                            speech_detected = False
                            
                            # ✅ Start silence timer immediately (even if user never speaks)
                            create_new_silence_timer()

                    elif message["event"] == "media":
                        payload = base64.b64decode(message["media"]["payload"])
                        try:
                            await deepgram_ws.send(payload)
                        except Exception as e:
                            print(f"🚨 Lost Deepgram during send: {e}")
                            deepgram_ws = await connect_to_deepgram()
                            if not deepgram_ws:
                                break

                    elif message["event"] == "stop":
                        print(f"🛑 Call stopped: {call_sid}")
                        cleanup()
                        return

                except Exception as e:
                    print(f"🚨 Twilio stream error: {e}")
                    break

        # ----------------------------
        # Process transcripts from Deepgram
        # ----------------------------
        async def process_deepgram_transcripts():
            nonlocal deepgram_ws, input_timer, current_transcript
            current_transcript = ""  # reset at start

            while not cleanup_done and call_sid in call_states:
                try:
                    msg = await deepgram_ws.recv()
                    message = json.loads(msg)

                    if message.get("is_final", False):
                        transcript = (
                            message.get("channel", {}).get("alternatives", [{}])[0].get("transcript", "").strip()
                        )
                        if transcript and call_sid in call_states:
                            state = call_states[call_sid]
                            if state.get("status") == "WAITING_INPUT":
                                current_transcript = f"{current_transcript} {transcript}".strip()
                                print(f"📝 User said: '{transcript}' (Full: '{current_transcript}')")
                                
                                # Mark that speech has been detected for this turn
                                speech_detected = True
                                
                                # Reset timer when user speaks - will use shorter timeout now
                                create_new_silence_timer()
                            else:
                                print(f"🔇 Ignoring transcript (status={state.get('status')}) - transcript: '{transcript}'")
                except Exception as e:
                    print(f"🚨 Deepgram receive error: {e}")
                    deepgram_ws = await connect_to_deepgram()
                    if not deepgram_ws:
                        break

        # ----------------------------
        # Keep connection alive
        # ----------------------------
        async def keep_deepgram_alive():
            while not cleanup_done and call_sid in call_states:
                try:
                    await asyncio.sleep(10)
                    await deepgram_ws.send(json.dumps({"type": "KeepAlive"}))
                    print("💓 Keep-alive sent")
                except:
                    break

        # ----------------------------
        # Cleanup
        # ----------------------------
        def cleanup():
            nonlocal cleanup_done
            cleanup_done = True
            if call_sid:
                call_states.pop(call_sid, None)
                conversation_states.pop(call_sid, None)
                active_websockets.pop(call_sid, None)
                asyncio.create_task(cleanup_after_delay())
                print(f"🧹 Cleaned up call {call_sid}")

        # Run tasks concurrently
        await asyncio.gather(
            forward_audio_to_deepgram(),
            process_deepgram_transcripts(),
            keep_deepgram_alive(),
        )

    except Exception as e:
        print(f"❌ Stream handler error: {e}")
    finally:
        if deepgram_ws:
            try:
                await deepgram_ws.close()
            except:
                pass
