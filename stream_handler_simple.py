




# working fine before new stream

import json
import base64
import asyncio
import websockets
import random
import logging
from fastapi import WebSocket
from config import DEEPGRAM_URL, DEEPGRAM_API_KEY, state_manager
from state import cleanup_after_delay
from llm_handler import process_university_query

# Reduce noisy Twilio HTTP client logs
logging.getLogger('twilio').setLevel(logging.WARNING)
logging.getLogger("twilio.http_client").setLevel(logging.WARNING)

async def connect_to_deepgram(retries: int = 5, base_delay: float = 2.0):
    """Try to connect to Deepgram with retry/backoff"""
    for attempt in range(retries):
        try:
            ws = await asyncio.wait_for(
                websockets.connect(
                    DEEPGRAM_URL,
                    additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
                ),
                timeout=15,
            )
            print("✅ Connected to Deepgram successfully")
            return ws
        except (websockets.exceptions.ConnectionClosedError, asyncio.TimeoutError, Exception) as e:
            wait = base_delay * (2 ** attempt) + random.random()
            print(f"⚠️ Deepgram connect failed (attempt {attempt+1}) → retrying in {wait:.1f}s | {e}")
            await asyncio.sleep(wait)
    print("❌ Could not connect to Deepgram after retries")
    return None

async def twilio_stream_websocket(websocket: WebSocket):
    await websocket.accept()
    call_sid, deepgram_ws, cleanup_done = None, None, False
    current_transcript = ""
    input_timer = None
    silence_timer = None  # Timer for complete silence detection
    last_speech_time = None  # Track when user last spoke
    silence_count = 0  # 👉 Counts how many times user stayed silent

    try:
        deepgram_ws = await connect_to_deepgram()
        if not deepgram_ws:
            return

        async def ask_followup_question():
            """Ask follow-up when user is completely silent"""
            nonlocal silence_count
            from tts import speak_and_wait

            silence_count += 1
            print(f"🤫 Silence detected — count = {silence_count}")

            # 👉 If user silent 3 times, end the call
            if silence_count >= 3:
                print("📵 User silent 3 times — ending call")
                try:
                    farewell_message = "Since you are not responding, I will end the call now. Have a great day!"
                    await speak_and_wait(call_sid, farewell_message, hangup=True)  # Set hangup=True to properly terminate the call
                except Exception as e:
                    print(f"⚠️ Error speaking farewell: {e}")
                cleanup()   # ✅ End the call
                return

            # Otherwise just ask follow-up
            followup_message = "Are you still there? Do you have any questions about the university?"
            try:
                await speak_and_wait(call_sid, followup_message)
                state_manager.set_call_state(call_sid, "WAITING_INPUT")
                state_manager.set_input_start_time(call_sid, asyncio.get_event_loop().time())
                print("🎤 Asked follow-up, waiting for user response")
                await start_complete_silence_timer()
            except Exception as e:
                print(f"❌ Error asking follow-up: {e}")


        async def start_complete_silence_timer():
            """Starts timer for complete silence (no speech at all)"""
            nonlocal silence_timer
            
            # Cancel existing silence timer
            if silence_timer and not silence_timer.done():
                silence_timer.cancel()
            
            async def handle_complete_silence():
                await asyncio.sleep(5)
                if not state_manager.is_call_active(call_sid):
                    return
                state = state_manager.get_call_state(call_sid)
                if state.get("status") == "WAITING_INPUT":
                    # Check if there's been no speech activity
                    if not current_transcript.strip():
                        await ask_followup_question()
            
            silence_timer = asyncio.create_task(handle_complete_silence())
            print("🔕 Started complete silence timer (5s)")

        async def process_user_input():
            nonlocal current_transcript, silence_timer,silence_count
            silence_count = 0  # ✅ Reset counter when user talks again

            if call_sid and state_manager.get_call_state(call_sid).get("status") == "WAITING_INPUT":
                print(f"💬 Processing: '{current_transcript}'")
                processed_transcript = current_transcript.strip()
                current_transcript = ""

                # Cancel silence timer since we're processing user input
                if silence_timer and not silence_timer.done():
                    silence_timer.cancel()

                state_manager.update_call_state(call_sid, "PROCESSING")     #state is being updated
                try:
                    await process_university_query(call_sid, processed_transcript)
                    print("✅ Query processing completed with TTS")
                    
                    # After processing, start silence detection for next input
                    if state_manager.is_call_active(call_sid):
                        await start_complete_silence_timer()
                        
                except Exception as e:
                    print(f"❌ Error in process_university_query: {e}")
                    if state_manager.is_call_active(call_sid):
                        state_manager.set_call_state(call_sid, "WAITING_INPUT")
                        state_manager.set_input_start_time(call_sid, asyncio.get_event_loop().time())
                        print("🎤 Reset to WAITING_INPUT after error")
                        await start_complete_silence_timer()

        async def start_silence_timer():
            """Starts or resets a 5s silence timeout after user speech"""
            nonlocal input_timer, silence_timer, last_speech_time

            # Cancel both timers when user speaks
            if input_timer and not input_timer.done():
                input_timer.cancel()
            if silence_timer and not silence_timer.done():
                silence_timer.cancel()
            
            # Update last speech time
            last_speech_time = asyncio.get_event_loop().time()

            async def handle_timeout():
                await asyncio.sleep(5)
                if not state_manager.is_call_active(call_sid):
                    return
                state = state_manager.get_call_state(call_sid)
                if state.get("status") != "WAITING_INPUT":
                    return
                if current_transcript.strip():
                    print(f"⏰ 5s silence — processing transcript: '{current_transcript}'")
                    await process_user_input()
                else:
                    # No transcript but timer expired - start silence detection
                    await start_complete_silence_timer()

            input_timer = asyncio.create_task(handle_timeout())
            print("⏰ Started speech silence timer (5s)")

        async def forward_audio_to_deepgram():
            nonlocal call_sid, deepgram_ws
            while True:
                try:
                    data = await websocket.receive_text()
                    message = json.loads(data)

                    if message["event"] == "start":
                        call_sid = message["start"]["callSid"]
                        if state_manager.is_call_active(call_sid):
                            print(f"❌ Duplicate call {call_sid} - closing")
                            return
                        state_manager.register_websocket(call_sid, websocket)
                        state_manager.register_call(call_sid, "SPEAKING")
                        print(f"📞 NEW CALL CONNECTED: {call_sid}")

                        state_manager.set_call_state(call_sid, "WAITING_INPUT")
                        state_manager.set_input_start_time(call_sid, asyncio.get_event_loop().time())
                        print("🎤 Ready for user input")
                        
                        # Start silence detection for initial input
                        await start_complete_silence_timer()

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

        async def process_deepgram_transcripts():
            nonlocal deepgram_ws, current_transcript

            while not cleanup_done and state_manager.is_call_active(call_sid):
                try:
                    msg = await deepgram_ws.recv()
                    message = json.loads(msg)

                    # Handle user speech transcripts only
                    if "channel" in message and "alternatives" in message["channel"]:
                        transcript = message["channel"]["alternatives"][0].get("transcript", "").strip()
                        is_final = message.get("is_final", False)

                        if transcript and state_manager.is_call_active(call_sid):
                            state = state_manager.get_call_state(call_sid)
                            if state.get("status") == "WAITING_INPUT":
                                current_transcript = f"{current_transcript} {transcript}".strip()
                                if not is_final:
                                    print(f"🎙️ Interim user speech: '{transcript}'")
                                else:
                                    print(f"📝 Final user speech: '{transcript}' (Full: '{current_transcript}')")
                                await start_silence_timer()

                except (websockets.exceptions.ConnectionClosedError, Exception) as e:
                    print(f"🚨 Deepgram connection error: {e}. Reconnecting...")
                    deepgram_ws = await connect_to_deepgram()
                    if not deepgram_ws:
                        break

        async def keep_deepgram_alive():
            while not cleanup_done and state_manager.is_call_active(call_sid):
                try:
                    await asyncio.sleep(10)
                    if cleanup_done or not state_manager.is_call_active(call_sid):
                        break
                    await deepgram_ws.send(json.dumps({"type": "KeepAlive"}))
                except Exception as e:
                    print(f"⚠️ Keep-alive error: {e}")
                    break

        def cleanup():
            nonlocal cleanup_done, input_timer, silence_timer
            if cleanup_done:
                return

            cleanup_done = True
            
            # Cancel both timers
            if input_timer and not input_timer.done():
                input_timer.cancel()
            if silence_timer and not silence_timer.done():
                silence_timer.cancel()

            if deepgram_ws:
                asyncio.create_task(close_deepgram())

            if call_sid:
                state_manager.end_call(call_sid)
                print("🧹 CALL ENDED - ALL STATE CLEANED UP")
                asyncio.create_task(cleanup_after_delay())

        async def close_deepgram():
            if deepgram_ws:
                try:
                    await deepgram_ws.close()
                    print("🔌 Closed Deepgram connection")
                except Exception as e:
                    print(f"⚠️ Error closing Deepgram connection: {e}")

        # Run all tasks concurrently
        await asyncio.gather(
            forward_audio_to_deepgram(),
            process_deepgram_transcripts(),
            keep_deepgram_alive(),
        )

    except Exception as e:
        print(f"❌ Stream handler error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if not cleanup_done:
            cleanup()
        if deepgram_ws:
            try:
                await deepgram_ws.close()
                print("🔌 Closed Deepgram connection in finally block")
            except:
                pass




