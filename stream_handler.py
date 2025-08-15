import json
import base64
import asyncio
import websockets
from fastapi import WebSocket
from config import DEEPGRAM_URL, DEEPGRAM_API_KEY
from config import call_states, conversation_states, conversation_history, active_websockets
from state import cleanup_after_delay
from llm_handler import process_university_query

async def twilio_stream_websocket(websocket: WebSocket):
    await websocket.accept()
    call_sid = None
    deepgram_ws = None
    cleanup_done = False

    try:
        print(f"🔗 Connecting to Deepgram: {DEEPGRAM_URL}")
        deepgram_ws = await websockets.connect(
            DEEPGRAM_URL,
            additional_headers=[("Authorization", f"Token {DEEPGRAM_API_KEY}")]
        )
        print("✅ Connected to Deepgram successfully")

        async def forward_audio_to_deepgram():
            nonlocal call_sid
            while True:
                data = await websocket.receive_text()
                message = json.loads(data)

                if message["event"] == "start":
                    call_sid = message["start"]["callSid"]

                    if call_sid in active_websockets:
                        print(f"❌ Duplicate connection for {call_sid} - closing immediately")
                        return

                    active_websockets[call_sid] = websocket
                    call_states[call_sid] = {'status': 'SPEAKING'}
                    conversation_states[call_sid] = {'conversation_count': 0}
                    conversation_history[call_sid] = []
                    print("=" * 50)
                    print(f"📞 NEW CALL CONNECTED: {call_sid}")
                    print("🎯 Server successfully handling new request!")
                    print("=" * 50)

                    await asyncio.sleep(8.0)
                    if call_sid in call_states:
                        call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
                        print(f"🎤 Ready for user input after greeting")

                elif message["event"] == "media":
                    payload = base64.b64decode(message["media"]["payload"])
                    await deepgram_ws.send(payload)

                elif message["event"] == "stop":
                    print(f"🛑 Call stopped: {call_sid}")
                    cleanup_done = True
                    if call_sid:
                        call_states.pop(call_sid, None)
                        conversation_states.pop(call_sid, None)
                        active_websockets.pop(call_sid, None)
                    asyncio.create_task(cleanup_after_delay())
                    return

        async def process_deepgram_transcripts():
            current_transcript = ""
            input_timer = None

            async def process_user_input():
                nonlocal current_transcript
                if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
                    print(f"💬 Processing user input: '{current_transcript}'")
                    call_states[call_sid] = {'status': 'PROCESSING'}
                    await process_university_query(call_sid, current_transcript)
                    current_transcript = ""  # Reset transcript after processing
                else:
                    print(f"🔇 Ignoring transcript (wrong state or empty): '{current_transcript}' - State: {call_states.get(call_sid, {}).get('status')}")
                    current_transcript = ""  # Also reset transcript when ignored

            async def start_input_timeout():
                try:
                    await asyncio.sleep(7.0)
                    if call_sid and call_states.get(call_sid, {}).get('status') == 'WAITING_INPUT':
                        print("⏰ 7-second timeout - processing input")
                        await process_user_input()
                except asyncio.CancelledError:
                    pass

            while not cleanup_done and call_sid in call_states:
                try:
                    message_str = await deepgram_ws.recv()
                    message = json.loads(message_str)

                    if message.get("is_final", False):
                        transcript = message.get("channel", {}).get("alternatives", [{}])[0].get("transcript", "").strip()

                        if transcript and call_sid and call_sid in call_states:
                            state = call_states.get(call_sid, {})

                            if state.get('status') == 'WAITING_INPUT':
                                # Only add to transcript if it's within the same conversation turn
                                # If we're just starting to listen after AI spoke, reset transcript
                                if 'input_start_time' in state and (asyncio.get_event_loop().time() - state['input_start_time']) < 5.0:
                                    if current_transcript:
                                        current_transcript += " " + transcript
                                    else:
                                        current_transcript = transcript
                                else:
                                    # New conversation turn, reset transcript
                                    current_transcript = transcript
                                    # Update the input start time
                                    call_states[call_sid]['input_start_time'] = asyncio.get_event_loop().time()
                                
                                print(f"📝 User said: '{transcript}' (Full: '{current_transcript}')")

                                if input_timer:
                                    input_timer.cancel()

                                input_timer = asyncio.create_task(start_input_timeout())
                            else:
                                print(f"🔇 Ignoring transcript (AI busy - {state.get('status')}): '{transcript}'")

                except Exception as e:
                    print(f"🚨 Deepgram receive error or closed: {e}")
                    break

        async def keep_deepgram_alive():
            while not cleanup_done and call_sid in call_states:
                try:
                    await asyncio.sleep(10)
                    if cleanup_done or call_sid not in call_states:
                        break
                    keep_alive_msg = json.dumps({"type": "KeepAlive"})
                    await deepgram_ws.send(keep_alive_msg)
                    print("💓 Keep-alive sent to Deepgram")
                except:
                    break

        tasks = [
            asyncio.create_task(forward_audio_to_deepgram()),
            asyncio.create_task(process_deepgram_transcripts()),
            asyncio.create_task(keep_deepgram_alive())
        ]

        try:
            if not cleanup_done:
                await asyncio.gather(*tasks, return_exceptions=True)
        except:
            pass

        if not cleanup_done and call_sid:
            call_states.pop(call_sid, None)
            conversation_states.pop(call_sid, None)
            active_websockets.pop(call_sid, None)
            print(f"🧹 Cleaned up call {call_sid}")

    except Exception as e:
        print(f"❌ Stream handler error: {e}")
    finally:
        if deepgram_ws:
            try:
                await deepgram_ws.close()
            except:
                pass
