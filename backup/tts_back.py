# # # import asyncio
# # # from config import twilio_client
# # # from state import estimate_speech_duration, cleanup_after_delay
# # # from config import call_states, conversation_states, active_websockets

# # # async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
# # #     """Speak text via Twilio and manage state transitions"""
# # #     print(f"🔊 AI Speaking to {call_sid}: {text}")

# # #     if call_sid not in call_states:
# # #         print(f"⚠️ Call {call_sid} no longer active, skipping speech")
# # #         return

# # #     call_states[call_sid] = {'status': 'SPEAKING'}

# # #     try:
# # #         call_info = twilio_client.calls(call_sid).fetch()
# # #         if call_info.status not in ['in-progress', 'ringing']:
# # #             print(f"⚠️ Call {call_sid} not in-progress (status: {call_info.status}), skipping TwiML update")
# # #             if call_sid in call_states:
# # #                 del call_states[call_sid]
# # #             if call_sid in conversation_states:
# # #                 del conversation_states[call_sid]
# # #             return
# # #     except Exception as e:
# # #         print(f"❌ Failed to check call status: {e}")
# # #         return

# # #     try:
# # #         call = twilio_client.calls(call_sid).update(
# # #             twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# # # <Response>
# # #   <Say voice="alice">{text}</Say>
# # #   <Pause length="3600"/>
# # # </Response>"""
# # #         )
# # #         print(f"🗣️ Speaking via TwiML: {text}")
# # #     except Exception as e:
# # #         print(f"❌ TwiML update failed: {e}")
# # #         if "not in-progress" in str(e) or "Cannot redirect" in str(e):
# # #             print(f"🧹 Call {call_sid} ended, cleaning up state")
# # #             if call_sid in call_states:
# # #                 del call_states[call_sid]
# # #             if call_sid in conversation_states:
# # #                 del conversation_states[call_sid]
# # #             return
# # #         print(f"🗣️ Fallback - Would speak: {text}")

# # #     duration = estimate_speech_duration(text)
# # #     print(f"⏱️ Estimated speech duration: {duration:.1f} seconds")
# # #     await asyncio.sleep(duration)

# # #     if hangup:
# # #         print(f"👋 Call ending: {text}")
# # #         try:
# # #             twilio_client.calls(call_sid).update(status='completed')
# # #         except Exception as e:
# # #             print(f"❌ Failed to end call: {e}")
# # #         if call_sid in call_states:
# # #             del call_states[call_sid]
# # #         if call_sid in conversation_states:
# # #             del conversation_states[call_sid]
# # #         if call_sid in active_websockets:
# # #             del active_websockets[call_sid]
# # #         asyncio.create_task(cleanup_after_delay())
# # #         return

# # #     if call_sid not in call_states:
# # #         print(f"⚠️ Call {call_sid} ended during speech")
# # #         return

# # #     call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
# # #     print(f"🎤 Now WAITING_INPUT for call {call_sid}")



# # #updated with hindi


# # import asyncio
# # from config import twilio_client
# # from state import estimate_speech_duration, cleanup_after_delay
# # from config import call_states, conversation_states, active_websockets

# # async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
# #     """Speak text via Twilio and manage state transitions"""
# #     print(f"🔊 AI Speaking to {call_sid}: {text}")

# #     if call_sid not in call_states:
# #         print(f"⚠️ Call {call_sid} no longer active, skipping speech")
# #         return

# #     call_states[call_sid] = {'status': 'SPEAKING'}

# #     try:
# #         call_info = twilio_client.calls(call_sid).fetch()
# #         if call_info.status not in ['in-progress', 'ringing']:
# #             print(f"⚠️ Call {call_sid} not in-progress (status: {call_info.status}), skipping TwiML update")
# #             if call_sid in call_states:
# #                 del call_states[call_sid]
# #             if call_sid in conversation_states:
# #                 del conversation_states[call_sid]
# #             return
# #     except Exception as e:
# #         print(f"❌ Failed to check call status: {e}")
# #         return

# #     try:
# #         # Check if the call has a detected language stored
# #         language_code = "en-US"  # Default language
        
# #         if call_sid in conversation_states and 'detected_lang' in conversation_states[call_sid]:
# #             detected_lang = conversation_states[call_sid]['detected_lang']
            
# #             # Map detected language codes to Twilio language codes
# #             lang_map = {
# #                 'en': 'en-US',
# #                 'hi': 'hi-IN',
# #                 'es': 'es-ES',
# #                 'fr': 'fr-FR',
# #                 'de': 'de-DE',
# #                 'it': 'it-IT',
# #                 'ja': 'ja-JP',
# #                 'ko': 'ko-KR',
# #                 'pt': 'pt-BR',
# #                 'ru': 'ru-RU',
# #                 'zh': 'cmn-CN',
# #                 # Add more language mappings as needed
# #             }
            
# #             if detected_lang in lang_map:
# #                 language_code = lang_map[detected_lang]
# #                 print(f"🌍 Using language code {language_code} for detected language {detected_lang}")
# #             else:
# #                 # Check for Hindi characters regardless of detected language
# #                 has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
# #                 if has_hindi:
# #                     language_code = "hi-IN"
# #                     print(f"🌍 Detected Hindi characters, using hi-IN language code")
# #         else:
# #             # No language stored, check for script indicators
# #             has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
# #             if has_hindi:
# #                 language_code = "hi-IN"
# #                 print(f"🌍 Detected Hindi characters, using hi-IN language code")
        
# #         # Use Google voice for Hindi, alice for other languages
# #         if language_code == "hi-IN":
# #             # Use a specific Google Hindi Chirp3 HD voice
# #             call = twilio_client.calls(call_sid).update(
# #                 twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# # <Response>
# #   <Say language="{language_code}" voice="Google.hi-IN-Chirp3-HD-Aoede">{text}</Say>
# #   <Pause length="3600"/>
# # </Response>"""
# #             )
# #         else:
# #             # Use standard voice for other languages
# #             call = twilio_client.calls(call_sid).update(
# #                 twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# # <Response>
# #   <Say voice="alice" language="{language_code}">{text}</Say>
# #   <Pause length="3600"/>
# # </Response>"""
# #             )
# #         print(f"🗣️ Speaking via TwiML using {language_code}: {text}")
# #     except Exception as e:
# #         print(f"❌ TwiML update failed: {e}")
# #         if "not in-progress" in str(e) or "Cannot redirect" in str(e):
# #             print(f"🧹 Call {call_sid} ended, cleaning up state")
# #             if call_sid in call_states:
# #                 del call_states[call_sid]
# #             if call_sid in conversation_states:
# #                 del conversation_states[call_sid]
# #             return
# #         print(f"🗣️ Fallback - Would speak: {text}")

# #     duration = estimate_speech_duration(text)
# #     print(f"⏱️ Estimated speech duration: {duration:.1f} seconds")
# #     await asyncio.sleep(duration)

# #     if hangup:
# #         print(f"👋 Call ending: {text}")
# #         try:
# #             twilio_client.calls(call_sid).update(status='completed')
# #         except Exception as e:
# #             print(f"❌ Failed to end call: {e}")
# #         if call_sid in call_states:
# #             del call_states[call_sid]
# #         if call_sid in conversation_states:
# #             del conversation_states[call_sid]
# #         if call_sid in active_websockets:
# #             del active_websockets[call_sid]
# #         asyncio.create_task(cleanup_after_delay())
# #         return

# #     if call_sid not in call_states:
# #         print(f"⚠️ Call {call_sid} ended during speech")
# #         return

# #     call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
# #     print(f"🎤 Now WAITING_INPUT for call {call_sid}")








# import asyncio
# from config import twilio_client
# from state import estimate_speech_duration, cleanup_after_delay
# from config import call_states, conversation_states, active_websockets

# async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
#     """Speak text via Twilio and manage state transitions"""
#     print(f"🔊 AI Speaking to {call_sid}: {text}")

#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} no longer active, skipping speech")
#         return

#     call_states[call_sid] = {'status': 'SPEAKING'}

#     try:
#         call_info = twilio_client.calls(call_sid).fetch()
#         if call_info.status not in ['in-progress', 'ringing']:
#             print(f"⚠️ Call {call_sid} not in-progress (status: {call_info.status}), skipping TwiML update")
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#     except Exception as e:
#         print(f"❌ Failed to check call status: {e}")
#         return

#     try:
#         # Check if the call has a detected language stored
#         language_code = "en-US"  # Default language
        
#         if call_sid in conversation_states and 'detected_lang' in conversation_states[call_sid]:
#             detected_lang = conversation_states[call_sid]['detected_lang']
            
#             # Map detected language codes to Twilio language codes - restricting to just English and Hindi
#             lang_map = {
#                 'en': 'en-US',
#                 'hi': 'hi-IN',
#                 # All other languages will be handled by the else clause below
#             }
            
#             # Use only Hindi or English
#             has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
            
#             if has_hindi:
#                 language_code = "hi-IN"
#                 print(f"🌍 Detected Hindi characters, using hi-IN language code")
#             elif detected_lang == 'hi':
#                 language_code = "hi-IN"
#                 print(f"🌍 Using Hindi language code based on detected language")
#             else:
#                 # Default to English for everything else
#                 language_code = "en-US"
#                 print(f"🌍 Using English language code for detected language {detected_lang}")
#         else:
#             # No language stored, check for Hindi characters or default to English
#             has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
#             if has_hindi:
#                 language_code = "hi-IN"
#                 print(f"🌍 Detected Hindi characters, using hi-IN language code")
#             else:
#                 # Default to English
#                 language_code = "en-US"
#                 print(f"🌍 No language detected, using default English")
        
#         # Use Google voice for Hindi, alice for other languages
#         if language_code == "hi-IN":
#             # Use a specific Google Hindi Chirp3 HD voice
#             call = twilio_client.calls(call_sid).update(
#                 twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say language="{language_code}" voice="Google.hi-IN-Chirp3-HD-Aoede">{text}</Say>
#   <Pause length="3600"/>
# </Response>"""
#             )
#         else:
#             # Use standard voice for other languages
#             call = twilio_client.calls(call_sid).update(
#                 twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice" language="{language_code}">{text}</Say>
#   <Pause length="3600"/>
# </Response>"""
#             )
#         print(f"🗣️ Speaking via TwiML using {language_code}: {text}")
#     except Exception as e:
#         print(f"❌ TwiML update failed: {e}")
#         if "not in-progress" in str(e) or "Cannot redirect" in str(e):
#             print(f"🧹 Call {call_sid} ended, cleaning up state")
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#         print(f"🗣️ Fallback - Would speak: {text}")

#     duration = estimate_speech_duration(text)
#     print(f"⏱️ Estimated speech duration: {duration:.1f} seconds")
#     await asyncio.sleep(duration)

#     if hangup:
#         print(f"👋 Call ending: {text}")
#         try:
#             twilio_client.calls(call_sid).update(status='completed')
#         except Exception as e:
#             print(f"❌ Failed to end call: {e}")
#         if call_sid in call_states:
#             del call_states[call_sid]
#         if call_sid in conversation_states:
#             del conversation_states[call_sid]
#         if call_sid in active_websockets:
#             del active_websockets[call_sid]
#         asyncio.create_task(cleanup_after_delay())
#         return

#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} ended during speech")
#         return

#     call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#     print(f"🎤 Now WAITING_INPUT for call {call_sid}")







# import asyncio
# from config import twilio_client
# from state import estimate_speech_duration, cleanup_after_delay
# from config import call_states, conversation_states, active_websockets

# async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
#     """Speak text via Twilio and manage state transitions"""
#     print(f"🔊 AI Speaking to {call_sid}: {text}")

#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} no longer active, skipping speech")
#         return

#     call_states[call_sid] = {'status': 'SPEAKING'}

#     try:
#         call_info = twilio_client.calls(call_sid).fetch()
#         if call_info.status not in ['in-progress', 'ringing']:
#             print(f"⚠️ Call {call_sid} not in-progress (status: {call_info.status}), skipping TwiML update")
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#     except Exception as e:
#         print(f"❌ Failed to check call status: {e}")
#         return

#     try:
#         # Check if the call has a detected language stored
#         language_code = "en-US"  # Default language
        
#         if call_sid in conversation_states and 'detected_lang' in conversation_states[call_sid]:
#             detected_lang = conversation_states[call_sid]['detected_lang']
            
#             # Map detected language codes to Twilio language codes - restricting to just English and Hindi
#             lang_map = {
#                 'en': 'en-US',
#                 'hi': 'hi-IN',
#                 # All other languages will be handled by the else clause below
#             }
            
#             # Use only Hindi or English
#             has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
            
#             if has_hindi:
#                 language_code = "hi-IN"
#                 print(f"🌍 Detected Hindi characters, using hi-IN language code")
#             elif detected_lang == 'hi':
#                 language_code = "hi-IN"
#                 print(f"🌍 Using Hindi language code based on detected language")
#             else:
#                 # Default to English for everything else
#                 language_code = "en-US"
#                 print(f"🌍 Using English language code for detected language {detected_lang}")
#         else:
#             # No language stored, check for Hindi characters or default to English
#             has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
#             if has_hindi:
#                 language_code = "hi-IN"
#                 print(f"🌍 Detected Hindi characters, using hi-IN language code")
#             else:
#                 # Default to English
#                 language_code = "en-US"
#                 print(f"🌍 No language detected, using default English")
        
#         # Use Google voice for Hindi, alice for other languages
#         if language_code == "hi-IN":
#             # Use a specific Google Hindi Chirp3 HD voice
#             call = twilio_client.calls(call_sid).update(
#                 twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say language="{language_code}" voice="Google.hi-IN-Chirp3-HD-Aoede">{text}</Say>
#   <Pause length="3600"/>
# </Response>"""
#             )
#         else:
#             # Use standard voice for other languages
#             call = twilio_client.calls(call_sid).update(
#                 twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice" language="{language_code}">{text}</Say>
#   <Pause length="3600"/>
# </Response>"""
#             )
#         print(f"🗣️ Speaking via TwiML using {language_code}: {text}")
#     except Exception as e:
#         print(f"❌ TwiML update failed: {e}")
#         if "not in-progress" in str(e) or "Cannot redirect" in str(e):
#             print(f"🧹 Call {call_sid} ended, cleaning up state")
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#         print(f"🗣️ Fallback - Would speak: {text}")

#     duration = estimate_speech_duration(text)
#     print(f"⏱️ Estimated speech duration: {duration:.1f} seconds")
#     await asyncio.sleep(duration)

#     if hangup:
#         print(f"👋 Call ending: {text}")
#         try:
#             twilio_client.calls(call_sid).update(status='completed')
#         except Exception as e:
#             print(f"❌ Failed to end call: {e}")
#         if call_sid in call_states:
#             del call_states[call_sid]
#         if call_sid in conversation_states:
#             del conversation_states[call_sid]
#         if call_sid in active_websockets:
#             del active_websockets[call_sid]
#         asyncio.create_task(cleanup_after_delay())
#         return

#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} ended during speech")
#         return

#     call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#     print(f"🎤 Now WAITING_INPUT for call {call_sid}")








import asyncio
from config import twilio_client
from state import estimate_speech_duration, cleanup_after_delay
from config import call_states, conversation_states, active_websockets

async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
    """Speak text via Twilio and manage state transitions"""
    print(f"🔊 AI Speaking to {call_sid}: {text}")

    if call_sid not in call_states:
        print(f"⚠️ Call {call_sid} no longer active, skipping speech")
        return

    call_states[call_sid] = {'status': 'SPEAKING'}

    try:
        call_info = twilio_client.calls(call_sid).fetch()
        if call_info.status not in ['in-progress', 'ringing']:
            print(f"⚠️ Call {call_sid} not in-progress (status: {call_info.status}), skipping TwiML update")
            if call_sid in call_states:
                del call_states[call_sid]
            if call_sid in conversation_states:
                del conversation_states[call_sid]
            return
    except Exception as e:
        print(f"❌ Failed to check call status: {e}")
        return

    try:
        # Check if the call has a detected language stored
        language_code = "en-US"  # Default language
        
        if call_sid in conversation_states and 'detected_lang' in conversation_states[call_sid]:
            detected_lang = conversation_states[call_sid]['detected_lang']
            
            # Map detected language codes to Twilio language codes - restricting to just English and Hindi
            lang_map = {
                'en': 'en-US',
                'hi': 'hi-IN',
                # All other languages will be handled by the else clause below
            }
            
            # Use only Hindi or English
            has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
            
            if has_hindi:
                language_code = "hi-IN"
                print(f"🌍 Detected Hindi characters, using hi-IN language code")
            elif detected_lang == 'hi':
                language_code = "hi-IN"
                print(f"🌍 Using Hindi language code based on detected language")
            else:
                # Default to English for everything else
                language_code = "en-US"
                print(f"🌍 Using English language code for detected language {detected_lang}")
        else:
            # No language stored, check for Hindi characters or default to English
            has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
            if has_hindi:
                language_code = "hi-IN"
                print(f"🌍 Detected Hindi characters, using hi-IN language code")
            else:
                # Default to English
                language_code = "en-US"
                print(f"🌍 No language detected, using default English")
        
        # Use Google voice for Hindi, alice for other languages
        if language_code == "hi-IN":
            # Use a specific Google Hindi Chirp3 HD voice
            call = twilio_client.calls(call_sid).update(
                twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Say language="{language_code}" voice="Google.hi-IN-Chirp3-HD-Aoede">{text}</Say>
  <Pause length="3600"/>
</Response>"""
            )
        else:
            # Use standard voice for other languages
            call = twilio_client.calls(call_sid).update(
                twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Say voice="alice" language="{language_code}">{text}</Say>
  <Pause length="3600"/>
</Response>"""
            )
        print(f"🗣️ Speaking via TwiML using {language_code}: {text}")
    except Exception as e:
        print(f"❌ TwiML update failed: {e}")
        if "not in-progress" in str(e) or "Cannot redirect" in str(e):
            print(f"🧹 Call {call_sid} ended, cleaning up state")
            if call_sid in call_states:
                del call_states[call_sid]
            if call_sid in conversation_states:
                del conversation_states[call_sid]
            return
        print(f"🗣️ Fallback - Would speak: {text}")

    duration = estimate_speech_duration(text)
    print(f"⏱️ Estimated speech duration: {duration:.1f} seconds")
    await asyncio.sleep(duration)

    if hangup:
        print(f"👋 Call ending: {text}")
        try:
            twilio_client.calls(call_sid).update(status='completed')
        except Exception as e:
            print(f"❌ Failed to end call: {e}")
        if call_sid in call_states:
            del call_states[call_sid]
        if call_sid in conversation_states:
            del conversation_states[call_sid]
        if call_sid in active_websockets:
            del active_websockets[call_sid]
        asyncio.create_task(cleanup_after_delay())
        return

    if call_sid not in call_states:
        print(f"⚠️ Call {call_sid} ended during speech")
        return

    call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
    print(f"🎤 Now WAITING_INPUT for call {call_sid}")
