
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





# working fine before new streaming tts
# import asyncio
# import traceback
# from config import twilio_client, state_manager, call_states, conversation_states, active_websockets
# from state import estimate_speech_duration, cleanup_after_delay
# BASE_URL="https://village-evaluation-carroll-likelihood.trycloudflare.com"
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


# async def speak_async(call_sid: str, text: str, hangup: bool = False):
#     """Non-blocking TTS - returns immediately, webhook handles completion"""
#     print(f"🔊 [ASYNC] Speaking to {call_sid}: {text[:50]}...")
    
#     if not state_manager.is_call_active(call_sid):
#         print(f"⚠️ Call {call_sid} not active")
#         return False
    
#     state_manager.update_call_state(call_sid, 'SPEAKING')
    
#     # Store hangup flag for webhook to check later
#     if hangup:
#         state_manager._call_states[call_sid]['should_hangup'] = True
#     else:
#         state_manager._call_states[call_sid]['should_hangup'] = False
    
#     # Clean text
#     def clean_text_for_twiml(text):
#         import re, html
#         text = re.sub(r'\*+', '', text)
#         text = re.sub(r'#+', '', text)
#         text = re.sub(r'`+', '', text)
#         text = re.sub(r'_+', '', text)
#         text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
#         text = re.sub(r'[<>&"\']', '', text)
#         text = html.escape(text, quote=False)
#         return text.strip()
    
#     cleaned_text = clean_text_for_twiml(text)
    
#     # Detect language
#     has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
#     detected_lang = state_manager.get_language(call_sid)
    
#     if has_hindi or detected_lang == 'hi':
#         language_code = "hi-IN"
#         voice = "Google.hi-IN-Chirp3-HD-Aoede"
#     else:
#         language_code = "en-US"
#         voice = "alice"
    
#     # Build webhook URL
#     from config import BASE_URL
#     webhook_url = f"{BASE_URL}/speech-complete/{call_sid}"
    
#     # TwiML with webhook redirect
#     twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="{voice}" language="{language_code}">{cleaned_text}</Say>
#   <Redirect method="POST">{webhook_url}</Redirect>
# </Response>"""
    
#     try:
#         twilio_client.calls(call_sid).update(twiml=twiml)
#         print(f"✅ [ASYNC] TTS initiated with webhook callback")
#         return True
#     except Exception as e:
#         print(f"❌ [ASYNC] TTS failed: {e}")
#         state_manager.end_call(call_sid)
#         return False



import asyncio
import traceback
from config import twilio_client, state_manager, call_states, conversation_states, active_websockets, BASE_URL
from_number = "+19804487778"  # Must be string with +
to_number = "+919996420826"   # Must be string with +

# OLD BLOCKING FUNCTION - NOT USED ANYMORE (kept for reference only)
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

#for tts
async def speak_async(call_sid: str, text: str, hangup: bool = False, is_followup: bool = False):
    """Non-blocking TTS - returns immediately, webhook handles completion"""
    print(f"🔊 [ASYNC] Speaking to {call_sid}: {text[:50]}...")
    
    if not state_manager.is_call_active(call_sid):
        print(f"⚠️ Call {call_sid} not active")
        return False
    
    state_manager.update_call_state(call_sid, 'SPEAKING')
    
    # Store hangup flag and speech type for webhook to check later
    if hangup:
        state_manager._call_states[call_sid]['should_hangup'] = True
    else:
        state_manager._call_states[call_sid]['should_hangup'] = False
    
    # Track whether this is a follow-up question or main response
    state_manager._call_states[call_sid]['is_followup'] = is_followup
    print(f"📝 [ASYNC] Speech type: {'follow-up' if is_followup else 'main response'}")
    
    # Clean text
    def clean_text_for_twiml(text):
        import re, html
        text = re.sub(r'\*+', '', text)
        text = re.sub(r'#+', '', text)
        text = re.sub(r'`+', '', text)
        text = re.sub(r'_+', '', text)
        text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
        text = re.sub(r'[<>&"\']', '', text)
        text = html.escape(text, quote=False)
        return text.strip()
    
    cleaned_text = clean_text_for_twiml(text)
    
    # # Detect language
    # has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in text)
    detected_lang = state_manager.get_language(call_sid)
    
    if detected_lang == 'hi':
        language_code = "hi-IN"
        voice = "Polly.Aditi"  # Changed from Google voice to Polly.Aditi
    else:
        language_code = "en-US"
        # voice = "alice"
        voice = "Polly.Aditi"
    
    # Build webhook URL
    from config import BASE_URL
    webhook_url = f"{BASE_URL}/speech-complete/{call_sid}"
    
    # ✅ ALWAYS use <Redirect> to know when speech finishes
    # The webhook will handle state changes properly
    # Using <prosody rate="slow"> for clear but not overly slow speech
    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Say voice="{voice}" language="{language_code}" >{cleaned_text}</Say>
  <Redirect method="POST">{webhook_url}</Redirect>
</Response>"""
    
    try:
        twilio_client.calls(call_sid).update(twiml=twiml)
        print(f"✅ [ASYNC] TTS initiated with webhook callback")
        print(f"🔗 Webhook URL: {webhook_url}")
        return True
    except Exception as e:
        error_msg = str(e)
        print(f"❌ [ASYNC] TTS failed: {error_msg}")
        
        # Detect specific tunnel-related errors
        if "530" in error_msg or "unregistered" in error_msg.lower():
            print(f"🔴 TUNNEL ERROR DETECTED: Cloudflare tunnel is down!")
            print(f"   Run: python test_tunnel.py to diagnose")
        elif "not in-progress" in error_msg.lower():
            print(f"⚠️ Call already ended (race condition)")
        elif "timeout" in error_msg.lower():
            print(f"⚠️ Network timeout - possible tunnel instability")
        
        state_manager.end_call(call_sid)
        return False
