# import asyncio
# from config import llm, GOOGLE_API_KEY
# from tts import speak_and_wait
# from config import conversation_history, conversation_states, call_states

# async def process_university_query(call_sid: str, user_input: str):
#     """Process user query with Gemini for Chitkara University information"""
#     print(f"🤖 Processing query for call {call_sid}: {user_input}")

#     user_lower = user_input.lower().strip()
#     user_clean = user_lower.rstrip('.,!?')

#     end_phrases = ["no", "no thank you", "nothing", "that's it", "nah", "bye", "goodbye", "no more questions", "no thanks", "nothing else", "that's all", "i'm done", "finished", "end call"]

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

#     if call_sid not in conversation_history:
#         conversation_history[call_sid] = []

#     conversation_context = ""
#     if conversation_history[call_sid]:
#         recent_history = conversation_history[call_sid][-6:]
#         conversation_context = "\n\nPrevious conversation context:\n"
#         for i in range(0, len(recent_history), 2):
#             if i + 1 < len(recent_history):
#                 conversation_context += f"User previously asked: {recent_history[i]}\n"
#                 conversation_context += f"You responded: {recent_history[i+1]}\n"

#     university_prompt = f"""
#     You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{user_input}"
#     {conversation_context}
#     Provide a helpful, accurate, and concise response about Chitkara University. Use the conversation context to understand references like "it", "that course", "those documents", etc.
#     IMPORTANT: Keep your response very short - maximum 2 sentences only. Be direct and to the point.
#     """

#     try:
#         print(f"🔄 Calling Gemini API...")
#         response = await asyncio.wait_for(
#             asyncio.to_thread(lambda: llm.invoke(university_prompt).content),
#             timeout=15.0
#         )
#         print(f"🤖 Gemini response: {response}")
#     except asyncio.TimeoutError:
#         print(f"⏰ Gemini API timeout after 15 seconds")
#         response = "I'm having trouble processing your request right now. Could you please repeat your question?"
#     except Exception as e:
#         print(f"❌ Gemini Error: {e}")
#         import traceback
#         traceback.print_exc()
#         response = "I'm having a little trouble right now. Could you please repeat your question?"

#     conversation_history[call_sid].append(user_input)
#     conversation_history[call_sid].append(response)

#     if len(conversation_history[call_sid]) > 10:
#         conversation_history[call_sid] = conversation_history[call_sid][-10:]

#     await speak_and_wait(call_sid, response)

#     follow_up = "Is there anything else you would like to know about Chitkara University?"
#     await speak_and_wait(call_sid, follow_up)

#     if call_sid in call_states:
#         await asyncio.sleep(0.5)
#         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#         print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")

#     if call_sid in conversation_states:
#         conversation_states[call_sid]['conversation_count'] += 1
#         print(f"🔢 User has asked {conversation_states[call_sid]['conversation_count']} questions - unlimited conversation!")




# ///working with hindi

import asyncio
from config import llm, GOOGLE_API_KEY
from tts import speak_and_wait
from config import conversation_history, conversation_states, call_states
from deep_translator import GoogleTranslator
from langdetect import detect

async def process_university_query(call_sid: str, user_input: str):
    """Process user query with Gemini for Chitkara University information"""
    print(f"🤖 Processing query for call {call_sid}: {user_input}")
    
    # Simple approach: Let the user choose language with keywords
    if call_sid not in conversation_history:
        conversation_history[call_sid] = []

    # Get previous responses to check for language used
    previous_langs = []
    for i in range(0, len(conversation_history.get(call_sid, [])), 2):
        if i+1 < len(conversation_history.get(call_sid, [])):
            response = conversation_history[call_sid][i+1]
            # Check if response contains Hindi characters
            has_hindi = any(0x0900 <= ord(c) <= 0x097F for c in response)
            if has_hindi:
                previous_langs.append('hi')
    
    # If we've previously used Hindi in this conversation, continue using Hindi
    if 'hi' in previous_langs:
        detected_lang = 'hi'
        print(f"🌍 Continuing with Hindi based on conversation history")
    # Check for explicit Hindi markers in speech
    elif any(word in user_input.lower() for word in ["hindi", "namaste", "हिंदी", "नमस्ते", "india", "indian"]):
        detected_lang = 'hi'
        print(f"🌍 Detected Hindi markers in text")
    # Check if this is gibberish that might be poorly transcribed Hindi
    elif len(user_input.split()) < 6 and not user_input.strip().endswith('?'):
        detected_lang = 'hi'  
        print(f"🌍 Short non-question input - assuming Hindi")
    # Otherwise use standard detection
    else:
        try:
            detected_lang = detect(user_input)
            print(f"🌍 Detected language: {detected_lang}")
        except:
            detected_lang = 'en'
            print(f"⚠️ Language detection failed, defaulting to English")
    
    # Store the detected language in conversation state for TTS to use
    if call_sid not in conversation_states:
        conversation_states[call_sid] = {'conversation_count': 0, 'detected_lang': detected_lang}
    else:
        conversation_states[call_sid]['detected_lang'] = detected_lang
    
    print(f"🔤 Stored language '{detected_lang}' in conversation state")
    
    # Translate to English if not English
    translated_input = user_input
    if detected_lang != 'en':
        try:
            translator = GoogleTranslator(source=detected_lang, target='en')
            translated_input = translator.translate(user_input)
            print(f"🔄 Translated to English: {translated_input}")
        except Exception as e:
            print(f"⚠️ Translation error: {e}")
    
    user_lower = translated_input.lower().strip()
    user_clean = user_lower.rstrip('.,!?')

    end_phrases = ["no", "no thank you", "nothing", "that's it", "nah", "bye", "goodbye", "no more questions", "no thanks", "nothing else", "that's all", "i'm done", "finished", "end call"]

    is_goodbye = (user_clean in end_phrases or 
                  user_lower.startswith("no,") or 
                  user_lower.startswith("no thank you") or
                  user_lower.startswith("bye") or
                  user_lower.startswith("goodbye") or
                  user_lower.startswith("that's") or
                  user_lower.startswith("nothing") or
                  user_lower.startswith("i don't") or
                  user_lower.startswith("i'm good") or
                  "no more" in user_lower or
                  "don't need" in user_lower)

    if is_goodbye:
        goodbye_msg = "Thank you for calling Chitkara University. Have a great day!"
        if detected_lang != 'en':
            try:
                translator = GoogleTranslator(source='en', target=detected_lang)
                translated_goodbye = translator.translate(text=goodbye_msg)
                print(f"🔄 Translated goodbye to {detected_lang}: {translated_goodbye}")
                
                # Add Hindi characters for Hindi responses
                if detected_lang == 'hi' and not any(0x0900 <= ord(c) <= 0x097F for c in translated_goodbye):
                    hindi_phrases = {
                        'hi': "चितकारा विश्वविद्यालय को कॉल करने के लिए धन्यवाद। आपका दिन शुभ हो!"
                    }
                    if detected_lang in hindi_phrases:
                        translated_goodbye = hindi_phrases[detected_lang]
                        print(f"🔄 Using hardcoded Hindi goodbye phrase")
                goodbye_msg = translated_goodbye
            except Exception as e:
                print(f"⚠️ Goodbye translation error: {e}")
                # Fallback to hardcoded Hindi goodbye if translation fails
                if detected_lang == 'hi':
                    goodbye_msg = "चितकारा विश्वविद्यालय को कॉल करने के लिए धन्यवाद। आपका दिन शुभ हो!"
                    print(f"🔄 Using fallback Hindi goodbye phrase")
        await speak_and_wait(call_sid, goodbye_msg, hangup=True)
        return

    if call_sid not in conversation_history:
        conversation_history[call_sid] = []

    conversation_context = ""
    if conversation_history[call_sid]:
        recent_history = conversation_history[call_sid][-6:]
        conversation_context = "\n\nPrevious conversation context:\n"
        for i in range(0, len(recent_history), 2):
            if i + 1 < len(recent_history):
                conversation_context += f"User previously asked: {recent_history[i]}\n"
                conversation_context += f"You responded: {recent_history[i+1]}\n"

    university_prompt = f"""
    You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{translated_input}"
    {conversation_context}
    Provide a helpful, accurate, and concise response about Chitkara University. Use the conversation context to understand references like "it", "that course", "those documents", etc.
    IMPORTANT: Keep your response very short - maximum 2 sentences only. Be direct and to the point.
    """

    try:
        print(f"🔄 Calling Gemini API...")
        response = await asyncio.wait_for(
            asyncio.to_thread(lambda: llm.invoke(university_prompt).content),
            timeout=15.0
        )
        print(f"🤖 Gemini response: {response}")
    except asyncio.TimeoutError:
        print(f"⏰ Gemini API timeout after 15 seconds")
        response = "I'm having trouble processing your request right now. Could you please repeat your question?"
    except Exception as e:
        print(f"❌ Gemini Error: {e}")
        import traceback
        traceback.print_exc()
        response = "I'm having a little trouble right now. Could you please repeat your question?"

    # Store original English response in conversation history
    conversation_history[call_sid].append(user_input)
    conversation_history[call_sid].append(response)

    if len(conversation_history[call_sid]) > 10:
        conversation_history[call_sid] = conversation_history[call_sid][-10:]

    # Translate response back if needed
    if detected_lang != 'en':
        try:
            translator = GoogleTranslator(source='en', target=detected_lang)
            translated_response = translator.translate(text=response)
            print(f"🔄 Translated response to {detected_lang}: {translated_response}")
            
            # For Hindi responses, ensure proper formatting
            if detected_lang == 'hi':
                # Make sure there are Hindi characters
                if not any(0x0900 <= ord(c) <= 0x097F for c in translated_response):
                    # Try a different translation approach
                    hindi_common_responses = {
                        "I'm sorry": "मुझे खेद है",
                        "Hello": "नमस्ते",
                        "Thank you": "धन्यवाद",
                        "University": "विश्वविद्यालय",
                        "Chitkara": "चितकारा"
                    }
                    # Add Hindi words
                    for eng, hin in hindi_common_responses.items():
                        if eng.lower() in response.lower():
                            translated_response = translated_response.replace(eng, hin)
                    
                    # Still add greeting if no Hindi characters
                    if not any(0x0900 <= ord(c) <= 0x097F for c in translated_response):
                        translated_response = "नमस्ते! " + translated_response
                print(f"🔄 Added Hindi greeting to ensure Hindi display")
            response = translated_response
        except Exception as e:
            print(f"⚠️ Response translation error: {e}")

    await speak_and_wait(call_sid, response)

    # Translate follow-up question
    follow_up = "Is there anything else you would like to know about Chitkara University?"
    if detected_lang != 'en':
        try:
            translator = GoogleTranslator(source='en', target=detected_lang)
            translated_follow_up = translator.translate(text=follow_up)
            print(f"🔄 Translated follow-up to {detected_lang}: {translated_follow_up}")
            
            # Add Hindi characters for Hindi responses
            if detected_lang == 'hi' and not any(0x0900 <= ord(c) <= 0x097F for c in translated_follow_up):
                hindi_phrases = {
                    'hi': "क्या आप चितकारा विश्वविद्यालय के बारे में कुछ और जानना चाहेंगे?"
                }
                if detected_lang in hindi_phrases:
                    translated_follow_up = hindi_phrases[detected_lang]
                    print(f"🔄 Using hardcoded Hindi follow-up phrase")
            
            follow_up = translated_follow_up
        except Exception as e:
            print(f"⚠️ Follow-up translation error: {e}")
    
    await speak_and_wait(call_sid, follow_up)

    if call_sid in call_states:
        await asyncio.sleep(0.5)
        call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
        print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")

    if call_sid in conversation_states:
        conversation_states[call_sid]['conversation_count'] += 1
        print(f"🔢 User has asked {conversation_states[call_sid]['conversation_count']} questions - unlimited conversation!")
