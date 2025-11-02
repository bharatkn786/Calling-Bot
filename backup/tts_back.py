# # # # import asyncio
# # # # from config import twilio_client
# # # # from state import estimate_speech_duration, cleanup_after_delay
# # # # from config import call_states, conversation_states, active_websockets

# # # # async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
# # # #     """Speak text via Twilio and manage state transitions"""
# # # #     print(f"🔊 AI Speaking to {call_sid}: {text}")

# # # #     if call_sid not in call_states:
# # # #         print(f"⚠️ Call {call_sid} no longer active, skipping speech")
# # # #         return

# # # #     call_states[call_sid] = {'status': 'SPEAKING'}

# # # #     try:
# # # #         call_info = twilio_client.calls(call_sid).fetch()
# # # #         if call_info.status not in ['in-progress', 'ringing']:
# # # #             print(f"⚠️ Call {call_sid} not in-progress (status: {call_info.status}), skipping TwiML update")
# # # #             if call_sid in call_states:
# # # #                 del call_states[call_sid]
# # # #             if call_sid in conversation_states:
# # # #                 del conversation_states[call_sid]
# # # #             return
# # # #     except Exception as e:
# # # #         print(f"❌ Failed to check call status: {e}")
# # # #         return

# # # #     try:
# # # #         call = twilio_client.calls(call_sid).update(
# # # #             twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# # # # <Response>
# # # #   <Say voice="alice">{text}</Say>
# # # #   <Pause length="3600"/>
# # # # </Response>"""
# # # #         )
# # # #         print(f"🗣️ Speaking via TwiML: {text}")
# # # #     except Exception as e:
# # # #         print(f"❌ TwiML update failed: {e}")
# # # #         if "not in-progress" in str(e) or "Cannot redirect" in str(e):
# # # #             print(f"🧹 Call {call_sid} ended, cleaning up state")
# # # #             if call_sid in call_states:
# # # #                 del call_states[call_sid]
# # # #             if call_sid in conversation_states:
# # # #                 del conversation_states[call_sid]
# # # #             return
# # # #         print(f"🗣️ Fallback - Would speak: {text}")

# # # #     duration = estimate_speech_duration(text)
# # # #     print(f"⏱️ Estimated speech duration: {duration:.1f} seconds")
# # # #     await asyncio.sleep(duration)

# # # #     if hangup:
# # # #         print(f"👋 Call ending: {text}")
# # # #         try:
# # # #             twilio_client.calls(call_sid).update(status='completed')
# # # #         except Exception as e:
# # # #             print(f"❌ Failed to end call: {e}")
# # # #         if call_sid in call_states:
# # # #             del call_states[call_sid]
# # # #         if call_sid in conversation_states:
# # # #             del conversation_states[call_sid]
# # # #         if call_sid in active_websockets:
# # # #             del active_websockets[call_sid]
# # # #         asyncio.create_task(cleanup_after_delay())
# # # #         return

# # # #     if call_sid not in call_states:
# # # #         print(f"⚠️ Call {call_sid} ended during speech")
# # # #         return

# # # #     call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
# # # #     print(f"🎤 Now WAITING_INPUT for call {call_sid}")



# # # #updated with hindi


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
# # #         # Check if the call has a detected language stored
# # #         language_code = "en-US"  # Default language
        
# # #         if call_sid in conversation_states and 'detected_lang' in conversation_states[call_sid]:
# # #             detected_lang = conversation_states[call_sid]['detected_lang']
            
# # #             # Map detected language codes to Twilio language codes
# # #             lang_map = {
# # #                 'en': 'en-US',
# # #                 'hi': 'hi-IN',
# # #                 'es': 'es-ES',
# # #                 'fr': 'fr-FR',
# # #                 'de': 'de-DE',
# # #                 'it': 'it-IT',
# # #                 'ja': 'ja-JP',
# # #                 'ko': 'ko-KR',
# # #                 'pt': 'pt-BR',
# # #                 'ru': 'ru-RU',
# # #                 'zh': 'cmn-CN',
# # #                 # Add more language mappings as needed
# # #             }
            
# # #             if detected_lang in lang_map:
# # #                 language_code = lang_map[detected_lang]
# # #                 print(f"🌍 Using language code {language_code} for detected language {detected_lang}")
# # #             else:
# # #                 # Check for Hindi characters regardless of detected language
# # #                 has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
# # #                 if has_hindi:
# # #                     language_code = "hi-IN"
# # #                     print(f"🌍 Detected Hindi characters, using hi-IN language code")
# # #         else:
# # #             # No language stored, check for script indicators
# # #             has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
# # #             if has_hindi:
# # #                 language_code = "hi-IN"
# # #                 print(f"🌍 Detected Hindi characters, using hi-IN language code")
        
# # #         # Use Google voice for Hindi, alice for other languages
# # #         if language_code == "hi-IN":
# # #             # Use a specific Google Hindi Chirp3 HD voice
# # #             call = twilio_client.calls(call_sid).update(
# # #                 twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# # # <Response>
# # #   <Say language="{language_code}" voice="Google.hi-IN-Chirp3-HD-Aoede">{text}</Say>
# # #   <Pause length="3600"/>
# # # </Response>"""
# # #             )
# # #         else:
# # #             # Use standard voice for other languages
# # #             call = twilio_client.calls(call_sid).update(
# # #                 twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# # # <Response>
# # #   <Say voice="alice" language="{language_code}">{text}</Say>
# # #   <Pause length="3600"/>
# # # </Response>"""
# # #             )
# # #         print(f"🗣️ Speaking via TwiML using {language_code}: {text}")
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
            
# #             # Map detected language codes to Twilio language codes - restricting to just English and Hindi
# #             lang_map = {
# #                 'en': 'en-US',
# #                 'hi': 'hi-IN',
# #                 # All other languages will be handled by the else clause below
# #             }
            
# #             # Use only Hindi or English
# #             has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
            
# #             if has_hindi:
# #                 language_code = "hi-IN"
# #                 print(f"🌍 Detected Hindi characters, using hi-IN language code")
# #             elif detected_lang == 'hi':
# #                 language_code = "hi-IN"
# #                 print(f"🌍 Using Hindi language code based on detected language")
# #             else:
# #                 # Default to English for everything else
# #                 language_code = "en-US"
# #                 print(f"🌍 Using English language code for detected language {detected_lang}")
# #         else:
# #             # No language stored, check for Hindi characters or default to English
# #             has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
# #             if has_hindi:
# #                 language_code = "hi-IN"
# #                 print(f"🌍 Detected Hindi characters, using hi-IN language code")
# #             else:
# #                 # Default to English
# #                 language_code = "en-US"
# #                 print(f"🌍 No language detected, using default English")
        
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
            
# #             # Map detected language codes to Twilio language codes - restricting to just English and Hindi
# #             lang_map = {
# #                 'en': 'en-US',
# #                 'hi': 'hi-IN',
# #                 # All other languages will be handled by the else clause below
# #             }
            
# #             # Use only Hindi or English
# #             has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
            
# #             if has_hindi:
# #                 language_code = "hi-IN"
# #                 print(f"🌍 Detected Hindi characters, using hi-IN language code")
# #             elif detected_lang == 'hi':
# #                 language_code = "hi-IN"
# #                 print(f"🌍 Using Hindi language code based on detected language")
# #             else:
# #                 # Default to English for everything else
# #                 language_code = "en-US"
# #                 print(f"🌍 Using English language code for detected language {detected_lang}")
# #         else:
# #             # No language stored, check for Hindi characters or default to English
# #             has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
# #             if has_hindi:
# #                 language_code = "hi-IN"
# #                 print(f"🌍 Detected Hindi characters, using hi-IN language code")
# #             else:
# #                 # Default to English
# #                 language_code = "en-US"
# #                 print(f"🌍 No language detected, using default English")
        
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



# working fine
# import asyncio
# import traceback
# from config import twilio_client
# from state import estimate_speech_duration, cleanup_after_delay
# from config import call_states, conversation_states, active_websockets


# from_number = "+19804487778"  # Must be string with +
# to_number = "+919996420826"   # Must be string with +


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
#         print(f"❌ Failed to check call status for {call_sid}: {e}")
#         print(f"❌ Error type: {type(e).__name__}")
#         print(f"❌ Full traceback: {traceback.format_exc()}")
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
#   <Pause length="30"/>
# </Response>"""
#             )
#         else:
#             # Use standard voice for other languages
#             call = twilio_client.calls(call_sid).update(
#                 twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice" language="{language_code}">{text}</Say>
#   <Pause length="30"/>
# </Response>"""
#             )
#         print(f"🗣️ Speaking via TwiML using {language_code}: {text}")
#     except Exception as e:
#         print(f"❌ TwiML update failed for call {call_sid}: {e}")
#         print(f"❌ Error type: {type(e).__name__}")
#         print(f"❌ Text being spoken: '{text[:100]}...' (truncated)")
#         print(f"❌ Language code used: {language_code}")
#         print(f"❌ Full traceback: {traceback.format_exc()}")
#         if "not in-progress" in str(e) or "Cannot redirect" in str(e):
#             print(f"🧹 Call {call_sid} ended, cleaning up state")
#             if call_sid in call_states:
#                 del call_states[call_sid]
#             if call_sid in conversation_states:
#                 del conversation_states[call_sid]
#             return
#         # Don't return here, continue to cleanup state if needed
#         print(f"🗣️ Fallback - Would speak: {text}")

#     duration = estimate_speech_duration(text)
#     print(f"⏱️ Estimated speech duration: {duration:.1f} seconds")
    
#     # Monitor call status periodically during speech to avoid hanging
#     start_time = asyncio.get_event_loop().time()
#     check_interval = 0.5  # Check every 0.5 seconds
#     max_checks = int(duration / check_interval) + 1
#     checks_done = 0
    
#     while checks_done < max_checks:
#         remaining_time = duration - (asyncio.get_event_loop().time() - start_time)
#         if remaining_time <= 0:
#             break
        
#         sleep_time = min(check_interval, remaining_time)
#         await asyncio.sleep(sleep_time)
        
#         # Check if call is still active
#         try:
#             call_info = twilio_client.calls(call_sid).fetch()
#             if call_info.status not in ['in-progress', 'ringing']:
#                 print(f"⚠️ Call {call_sid} ended during speech (status: {call_info.status})")
#                 if call_sid in call_states:
#                     del call_states[call_sid]
#                 if call_sid in conversation_states:
#                     del conversation_states[call_sid]
#                 return
#         except Exception as e:
#             print(f"❌ Error checking call status during speech: {e}")
#             # Continue anyway, don't break the loop
        
#         checks_done += 1
    
#     # Ensure we wait for the full duration if checks completed
#     elapsed = asyncio.get_event_loop().time() - start_time
#     if elapsed < duration:
#         await asyncio.sleep(duration - elapsed)

#     if hangup:
#         print(f"👋 Call ending: {text}")
#         try:
#             twilio_client.calls(call_sid).update(status='completed')
#         except Exception as e:
#             print(f"❌ Failed to end call: {e}")
#         # Send SMS after call ends
#         try:
#             # Attempt to get the caller's number from the call info
#             call_info = twilio_client.calls(call_sid).fetch()
#             twilio_client.messages.create(
#                 body="Thanks for calling Chitkara University!",
#                 from_=from_number,
#                 to=to_number
#             )
#             print(f"📩 SMS sent to {to_number} after call end.")
#         except Exception as e:
#             print(f"❌ Failed to send SMS: {e}")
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
# import traceback
# from config import twilio_client
# from state import estimate_speech_duration, cleanup_after_delay
# from config import call_states, conversation_states, active_websockets

# from_number = "+19804487778"
# to_number = "+919996420826"

# async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
#     """Speak text via Twilio and manage state transitions"""
#     print(f"🔊 AI Speaking to {call_sid}: {text}")

#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} no longer active, skipping speech")
#         return

#     call_states[call_sid] = {'status': 'SPEAKING'}

#     # Simple call status check
#     try:
#         call_info = twilio_client.calls(call_sid).fetch()
#         if call_info.status not in ['in-progress', 'ringing']:
#             print(f"⚠️ Call {call_sid} not active (status: {call_info.status})")
#             return
#     except Exception as e:
#         print(f"❌ Failed to check call status: {e}")
#         return

#     # Determine language
#     language_code = "en-US"
#     has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
#     if has_hindi:
#         language_code = "hi-IN"
#         print(f"🌍 Using Hindi voice")

#     # Send TwiML
#     try:
#         if language_code == "hi-IN":
#             twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say language="hi-IN" voice="Google.hi-IN-Chirp3-HD-Aoede">{text}</Say>
#   <Pause length="60"/>
# </Response>"""
#         else:
#             twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice" language="en-US">{text}</Say>
#   <Pause length="60"/>
# </Response>"""
        
#         twilio_client.calls(call_sid).update(twiml=twiml)
#         print(f"🗣️ Speaking: {text}")
        
#     except Exception as e:
#         print(f"❌ TwiML update failed: {e}")
#         if "not in-progress" in str(e):
#             return
#         print(f"🗣️ Continuing anyway...")

#     # Wait for speech to complete - SIMPLE VERSION
#     duration = estimate_speech_duration(text)
#     print(f"⏱️ Waiting {duration:.1f} seconds for speech")
    
#     # Just wait the full duration without aggressive checking
#     await asyncio.sleep(duration)

#     # Handle hangup
#     if hangup:
#         print(f"👋 Ending call")
#         try:
#             twilio_client.calls(call_sid).update(status='completed')
#             twilio_client.messages.create(
#                 body="Thanks for calling Chitkara University!",
#                 from_=from_number,
#                 to=to_number
#             )
#             print(f"📩 SMS sent")
#         except Exception as e:
#             print(f"❌ Failed to end call/send SMS: {e}")
        
#         # Cleanup
#         if call_sid in call_states:
#             del call_states[call_sid]
#         if call_sid in conversation_states:
#             del conversation_states[call_sid]
#         if call_sid in active_websockets:
#             del active_websockets[call_sid]
#         asyncio.create_task(cleanup_after_delay())
#         return

#     # Check if call still exists before transitioning
#     if call_sid not in call_states:
#         print(f"⚠️ Call {call_sid} ended during speech")
#         return

#     # Transition to waiting for input
#     call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#     print(f"🎤 Now WAITING_INPUT for call {call_sid}")














# import asyncio
# import traceback
# from config import twilio_client
# from state import estimate_speech_duration, cleanup_after_delay
# from config import call_states, conversation_states, active_websockets

# from_number = "+19804487778"
# to_number = "+919996420826"

# async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
#     """Speak text via Twilio and manage state transitions - Bulletproof version"""
#     try:
#         print(f"🔊 AI Speaking to {call_sid}: {text}")

#         # Check if call exists in our state
#         if call_sid not in call_states:
#             print(f"⚠️ Call {call_sid} no longer active, skipping speech")
#             return

#         # Set speaking state
#         try:
#             call_states[call_sid] = {'status': 'SPEAKING'}
#         except Exception as e:
#             print(f"⚠️ Could not set speaking state: {e}")
#             return

#         # Check call status with Twilio
#         try:
#             call_info = twilio_client.calls(call_sid).fetch()
#             if call_info.status not in ['in-progress', 'ringing']:
#                 print(f"⚠️ Call {call_sid} not active (status: {call_info.status})")
#                 return
#         except Exception as e:
#             print(f"⚠️ Could not check call status: {e}")
#             # Continue anyway - might still work
        
#         # Determine language safely
#         language_code = "en-US"
#         try:
#             has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
#             if has_hindi:
#                 language_code = "hi-IN"
#                 print(f"🌍 Using Hindi voice")
#         except Exception as e:
#             print(f"⚠️ Language detection error: {e}")
#             # Use default English

#         # Create TwiML safely
#         try:
#             if language_code == "hi-IN":
#                 twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say language="hi-IN" voice="Google.hi-IN-Chirp3-HD-Aoede">{text}</Say>
#   <Pause length="60"/>
# </Response>"""
#             else:
#                 twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice" language="en-US">{text}</Say>
#   <Pause length="60"/>
# </Response>"""
            
#             # Send TwiML with error handling
#             twilio_client.calls(call_sid).update(twiml=twiml)
#             print(f"🗣️ Speaking: {text}")
            
#         except Exception as e:
#             print(f"❌ TwiML update failed: {e}")
#             if "not in-progress" in str(e) or "completed" in str(e):
#                 print(f"ℹ️ Call ended, stopping processing")
#                 return
#             # Continue anyway
#             print(f"⚠️ Continuing despite TwiML error...")

#         # Calculate duration safely
#         try:
#             duration = estimate_speech_duration(text)
#             print(f"⏱️ Waiting {duration:.1f} seconds for speech")
#         except Exception as e:
#             print(f"⚠️ Duration calculation error: {e}")
#             # Use fallback duration
#             duration = len(text.split()) * 0.5  # Simple fallback
#             print(f"⏱️ Using fallback duration: {duration:.1f} seconds")
        
#         # Wait for speech with error handling
#         try:
#             chunk_size = 3.0  # Check every 3 seconds
#             elapsed = 0
            
#             while elapsed < duration:
#                 sleep_time = min(chunk_size, duration - elapsed)
#                 await asyncio.sleep(sleep_time)
#                 elapsed += sleep_time
                
#                 # Check if call state still exists (handles caller hangup)
#                 if call_sid not in call_states:
#                     print(f"ℹ️ Call {call_sid} ended during speech (caller hung up)")
#                     return
                    
#         except Exception as e:
#             print(f"⚠️ Error during speech wait: {e}")
#             # Wait a bit anyway
#             await asyncio.sleep(2.0)

#         # Handle hangup safely
#         if hangup:
#             try:
#                 print(f"👋 Ending call")
#                 twilio_client.calls(call_sid).update(status='completed')
#             except Exception as e:
#                 print(f"⚠️ Could not end call: {e}")
            
#             try:
#                 twilio_client.messages.create(
#                     body="Thanks for calling Chitkara University!",
#                     from_=from_number,
#                     to=to_number
#                 )
#                 print(f"📩 SMS sent")
#             except Exception as e:
#                 print(f"⚠️ Could not send SMS: {e}")
            
#             # Cleanup safely
#             try:
#                 if call_sid in call_states:
#                     del call_states[call_sid]
#                 if call_sid in conversation_states:
#                     del conversation_states[call_sid]
#                 if call_sid in active_websockets:
#                     del active_websockets[call_sid]
#                 asyncio.create_task(cleanup_after_delay())
#             except Exception as e:
#                 print(f"⚠️ Cleanup error: {e}")
#             return

#         # Transition to waiting for input safely
#         try:
#             if call_sid not in call_states:
#                 print(f"ℹ️ Call {call_sid} ended during speech")
#                 return

#             call_states[call_sid] = {
#                 'status': 'WAITING_INPUT', 
#                 'input_start_time': asyncio.get_event_loop().time()
#             }
#             print(f"🎤 Now WAITING_INPUT for call {call_sid}")
            
#         except Exception as e:
#             print(f"⚠️ State transition error: {e}")
#             # Continue anyway

#     except Exception as e:
#         # Catch any unhandled errors to prevent application crashes
#         print(f"❌ CRITICAL ERROR in speak_and_wait: {e}")
#         print(f"❌ Full traceback: {traceback.format_exc()}")
        
#         # Try to clean up gracefully
#         try:
#             if call_sid in call_states:
#                 del call_states[call_sid]
#         except:
#             pass
        
#         print(f"🛡️ Error handled gracefully, call processing stopped")




#old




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



# 12/10/25


# # //according to new state managemnet
# import asyncio
# import traceback
# from config import twilio_client, state_manager, call_states, conversation_states, active_websockets
# from state import estimate_speech_duration, cleanup_after_delay

# from_number = "+19804487778"  # Must be string with +
# to_number = "+919996420826"   # Must be string with +

# async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
#     """Speak text via Twilio and manage state transitions"""
#     print(f"🔊 AI Speaking to {call_sid}: {text}")

#     # Check if call is active using state manager
#     if not state_manager.is_call_active(call_sid):
#         print(f"⚠️ Call {call_sid} no longer active, skipping speech")
#         return

#     # Update call state to SPEAKING
#     state_manager.update_call_state(call_sid, 'SPEAKING')

#     # Verify with Twilio that call is still active
#     if not state_manager.verify_call_with_twilio(call_sid):
#         print(f"⚠️ Call {call_sid} not in-progress according to Twilio, skipping TwiML update")
#         return

#     try:
#         # Validate text input
#         if not text or text.strip() == "":
#             print(f"⚠️ Empty text provided for TTS, skipping")
#             return
        
#         # Clean and escape text for TwiML
#         def clean_text_for_twiml(text):
#             """Clean text to remove invalid characters for TwiML Say element"""
#             import re
#             import html
            
#             # Remove markdown formatting
#             text = re.sub(r'\*+', '', text)  # Remove asterisks
#             text = re.sub(r'#+', '', text)   # Remove hashtags
#             text = re.sub(r'`+', '', text)   # Remove backticks
#             text = re.sub(r'_+', '', text)   # Remove underscores
#             text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)  # Remove markdown links
            
#             # # Clean up multiple spaces and line breaks
#             # text = re.sub(r'\s+', ' ', text)  # Multiple spaces to single space
#             # text = re.sub(r'\n+', ' ', text)  # Line breaks to spaces
            
#             # Remove special characters that cause TwiML issues
#             text = re.sub(r'[<>&"\']', '', text)  # Remove XML special chars
            
#             # Escape HTML entities properly
#             text = html.escape(text, quote=False)
            
#             return text.strip()
        
#         # Clean the text before sending to Twilio
#         original_text = text
#         cleaned_text = clean_text_for_twiml(text)
        
#         print(f"🔧 Original text: {original_text[:100]}...")
#         print(f"🔧 Escaped text: {cleaned_text[:100]}...")
            
#         # Check if the call has a detected language stored
#         language_code = "en-US"  # Default language
        
#         # Get detected language from state manager
#         detected_lang = state_manager.get_language(call_sid)
        
#         # Map detected language codes to Twilio language codes - restricting to just English and Hindi
#         lang_map = {
#             'en': 'en-US',
#             'hi': 'hi-IN',
#             # All other languages will be handled by the else clause below
#         }
        
#         # Use only Hindi or English
#         has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
        
#         if has_hindi:
#             language_code = "hi-IN"
#             print(f"🌍 Detected Hindi characters, using hi-IN language code")
#         elif detected_lang == 'hi':
#             language_code = "hi-IN"
#             print(f"🌍 Using Hindi language code based on detected language")
#         else:
#             # Default to English for everything else
#             language_code = "en-US"
#             print(f"🌍 Using English language code for detected language {detected_lang}")
        
#         # Use Google voice for Hindi, alice for other languages
#         if language_code == "hi-IN":
#             # Use a specific Google Hindi Chirp3 HD voice
#             call = twilio_client.calls(call_sid).update(
#                 twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say language="{language_code}" voice="Google.hi-IN-Chirp3-HD-Aoede">{cleaned_text}</Say>
#   <Pause length="3600"/>
# </Response>"""
#             )
#         else:
#             # Use standard voice for other languages
#             call = twilio_client.calls(call_sid).update(
#                 twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice" language="{language_code}">{cleaned_text}</Say>
#   <Pause length="3600"/>
# </Response>"""
#             )
#         print(f"🗣️ Speaking via TwiML using {language_code}: {text}")
#     except Exception as e:
#         print(f"❌ TwiML update failed: {e}")
#         error_str = str(e).lower()
#         if any(error_type in error_str for error_type in ["not in-progress", "cannot redirect", "completed", "canceled", "failed"]):
#             print(f"🧹 Call {call_sid} ended/failed, cleaning up state")
#             # Use state manager to clean up
#             state_manager.end_call(call_sid)
#             return
#         else:
#             print(f"🗣️ Unexpected TTS error, continuing: {e}")
#             # Don't return here - continue with the function flow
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
            
#         # Clean up using state manager
#         state_manager.end_call(call_sid)
#         return

#     # Check if call is still active
#     if not state_manager.is_call_active(call_sid):
#         print(f"⚠️ Call {call_sid} ended during speech")
#         return

#     # Update state to WAITING_INPUT
#     state_manager.update_call_state(call_sid, 'WAITING_INPUT', 
#                                    input_start_time=asyncio.get_event_loop().time())
#     print(f"🎤 Now WAITING_INPUT for call {call_sid}")
















# # working fine before new streaming tts
# import asyncio
# import traceback
# from config import twilio_client, state_manager, call_states, conversation_states, active_websockets
# from state import estimate_speech_duration, cleanup_after_delay

# from_number = "+19804487778"  # Must be string with +
# to_number = "+919996420826"   # Must be string with +

# async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
#     """Speak text via Twilio and manage state transitions"""
#     print(f"🔊 AI Speaking to {call_sid}: {text}")

#     # Check if call is active using state manager
#     if not state_manager.is_call_active(call_sid):
#         print(f"⚠️ Call {call_sid} no longer active, skipping speech")
#         return

#     # Update call state to SPEAKING
#     state_manager.update_call_state(call_sid, 'SPEAKING')   #yha update krdi state

#     # Verify with Twilio that call is still active
#     if not state_manager.verify_call_with_twilio(call_sid):
#         print(f"⚠️ Call {call_sid} not in-progress according to Twilio, skipping TwiML update")
#         return

#     try:
#         # Validate text input
#         if not text or text.strip() == "":
#             print(f"⚠️ Empty text provided for TTS, skipping")
#             return
        
#         # Clean and escape text for TwiML
#         def clean_text_for_twiml(text):
#             """Clean text to remove invalid characters for TwiML Say element"""
#             import re
#             import html
            
#             # Remove markdown formatting
#             text = re.sub(r'\*+', '', text)  # Remove asterisks
#             text = re.sub(r'#+', '', text)   # Remove hashtags
#             text = re.sub(r'`+', '', text)   # Remove backticks
#             text = re.sub(r'_+', '', text)   # Remove underscores
#             text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)  # Remove markdown links
            
#             # # Clean up multiple spaces and line breaks
#             # text = re.sub(r'\s+', ' ', text)  # Multiple spaces to single space
#             # text = re.sub(r'\n+', ' ', text)  # Line breaks to spaces
            
#             # Remove special characters that cause TwiML issues
#             text = re.sub(r'[<>&"\']', '', text)  # Remove XML special chars
            
#             # Escape HTML entities properly
#             text = html.escape(text, quote=False)
            
#             return text.strip()
        
#         # Clean the text before sending to Twilio
#         original_text = text
#         cleaned_text = clean_text_for_twiml(text)
        
#         print(f"🔧 Original text: {original_text[:100]}...")
#         print(f"🔧 Escaped text: {cleaned_text[:100]}...")
            
#         # Check if the call has a detected language stored
#         language_code = "en-US"  # Default language
        
#         # Get detected language from state manager
#         detected_lang = state_manager.get_language(call_sid)
        
#         # Map detected language codes to Twilio language codes - restricting to just English and Hindi
#         lang_map = {
#             'en': 'en-US',
#             'hi': 'hi-IN',
#             # All other languages will be handled by the else clause below
#         }
        
#         # Use only Hindi or English
#         has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
        
#         if has_hindi:
#             language_code = "hi-IN"
#             print(f"🌍 Detected Hindi characters, using hi-IN language code")
#         elif detected_lang == 'hi':
#             language_code = "hi-IN"
#             print(f"🌍 Using Hindi language code based on detected language")
#         else:
#             # Default to English for everything else
#             language_code = "en-US"
#             print(f"🌍 Using English language code for detected language {detected_lang}")
        
#         # Use Google voice for Hindi, alice for other languages
#         if language_code == "hi-IN":
#             # Use a specific Google Hindi Chirp3 HD voice
#             call = twilio_client.calls(call_sid).update(
#                 twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say language="{language_code}" voice="Google.hi-IN-Chirp3-HD-Aoede">{cleaned_text}</Say>
#   <Pause length="3600"/>
# </Response>"""
#             )
#         else:
#             # Use standard voice for other languages
#             call = twilio_client.calls(call_sid).update(
#                 twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice" language="{language_code}">{cleaned_text}</Say>
#   <Pause length="3600"/>
# </Response>"""
#             )
#         print(f"🗣️ Speaking via TwiML using {language_code}: {text}")
#     except Exception as e:
#         print(f"❌ TwiML update failed: {e}")
#         error_str = str(e).lower()
#         if any(error_type in error_str for error_type in ["not in-progress", "cannot redirect", "completed", "canceled", "failed"]):
#             print(f"🧹 Call {call_sid} ended/failed, cleaning up state")
#             # Use state manager to clean up
#             state_manager.end_call(call_sid)
#             return
#         else:
#             print(f"🗣️ Unexpected TTS error, continuing: {e}")
#             # Don't return here - continue with the function flow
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
            
#         # Clean up using state manager
#         state_manager.end_call(call_sid)
#         return

#     # Check if call is still active
#     if not state_manager.is_call_active(call_sid):
#         print(f"⚠️ Call {call_sid} ended during speech")
#         return

#     # Update state to WAITING_INPUT
#     state_manager.update_call_state(call_sid, 'WAITING_INPUT', 
#                                    input_start_time=asyncio.get_event_loop().time())
#     print(f"🎤 Now WAITING_INPUT for call {call_sid}")




# 12/10/25


# working fine before new streaming tts
import asyncio
import traceback
from config import twilio_client, state_manager, call_states, conversation_states, active_websockets
from state import estimate_speech_duration, cleanup_after_delay

from_number = "+19804487778"  # Must be string with +
to_number = "+919996420826"   # Must be string with +

async def speak_and_wait(call_sid: str, text: str, hangup: bool = False):
    """Speak text via Twilio and manage state transitions"""
    print(f"🔊 AI Speaking to {call_sid}: {text}")

    # Check if call is active using state manager
    if not state_manager.is_call_active(call_sid):
        print(f"⚠️ Call {call_sid} no longer active, skipping speech")
        return

    # Update call state to SPEAKING
    state_manager.update_call_state(call_sid, 'SPEAKING')   #yha update krdi state

    # Verify with Twilio that call is still active
    if not state_manager.verify_call_with_twilio(call_sid):
        print(f"⚠️ Call {call_sid} not in-progress according to Twilio, skipping TwiML update")
        return

    try:
        # Validate text input
        if not text or text.strip() == "":
            print(f"⚠️ Empty text provided for TTS, skipping")
            return
        
        # Clean and escape text for TwiML
        def clean_text_for_twiml(text):
            """Clean text to remove invalid characters for TwiML Say element"""
            import re
            import html
            
            # Remove markdown formatting
            text = re.sub(r'\*+', '', text)  # Remove asterisks
            text = re.sub(r'#+', '', text)   # Remove hashtags
            text = re.sub(r'`+', '', text)   # Remove backticks
            text = re.sub(r'_+', '', text)   # Remove underscores
            text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)  # Remove markdown links
            
            # # Clean up multiple spaces and line breaks
            # text = re.sub(r'\s+', ' ', text)  # Multiple spaces to single space
            # text = re.sub(r'\n+', ' ', text)  # Line breaks to spaces
            
            # Remove special characters that cause TwiML issues
            text = re.sub(r'[<>&"\']', '', text)  # Remove XML special chars
            
            # Escape HTML entities properly
            text = html.escape(text, quote=False)
            
            return text.strip()
        
        # Clean the text before sending to Twilio
        original_text = text
        cleaned_text = clean_text_for_twiml(text)
        
        print(f"🔧 Original text: {original_text[:100]}...")
        print(f"🔧 Escaped text: {cleaned_text[:100]}...")
            
        # Check if the call has a detected language stored
        language_code = "en-US"  # Default language
        
        # Get detected language from state manager
        detected_lang = state_manager.get_language(call_sid)
        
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
        
        # Use Google voice for Hindi, alice for other languages
        if language_code == "hi-IN":
            # Use a specific Google Hindi Chirp3 HD voice
            call = twilio_client.calls(call_sid).update(
                twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Say language="{language_code}" voice="Google.hi-IN-Chirp3-HD-Aoede">{cleaned_text}</Say>
  <Pause length="3600"/>
</Response>"""
            )
        else:
            # Use standard voice for other languages
            call = twilio_client.calls(call_sid).update(
                twiml=f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Say voice="alice" language="{language_code}">{cleaned_text}</Say>
  <Pause length="3600"/>
</Response>"""
            )
        print(f"🗣️ Speaking via TwiML using {language_code}: {text}")
    except Exception as e:
        print(f"❌ TwiML update failed: {e}")
        error_str = str(e).lower()
        if any(error_type in error_str for error_type in ["not in-progress", "cannot redirect", "completed", "canceled", "failed"]):
            print(f"🧹 Call {call_sid} ended/failed, cleaning up state")
            # Use state manager to clean up
            state_manager.end_call(call_sid)
            return
        else:
            print(f"🗣️ Unexpected TTS error, continuing: {e}")
            # Don't return here - continue with the function flow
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
            
        # Clean up using state manager
        state_manager.end_call(call_sid)
        return

    # Check if call is still active
    if not state_manager.is_call_active(call_sid):
        print(f"⚠️ Call {call_sid} ended during speech")
        return

    # Update state to WAITING_INPUT
    state_manager.update_call_state(call_sid, 'WAITING_INPUT', 
                                   input_start_time=asyncio.get_event_loop().time())
    print(f"🎤 Now WAITING_INPUT for call {call_sid}")
