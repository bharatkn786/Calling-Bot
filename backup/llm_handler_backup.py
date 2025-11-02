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
# import asyncio
# from config import llm, GOOGLE_API_KEY
# from tts import speak_and_wait
# from config import conversation_history, conversation_states, call_states
# from deep_translator import GoogleTranslator
# from langdetect import detect

# async def process_university_query(call_sid: str, user_input: str):
#     """Process user query with Gemini for Chitkara University information"""
#     print(f"🤖 Processing query for call {call_sid}: {user_input}")
    
#     # Simple approach: Let the user choose language with keywords
    
#     # Check for common English phrases first to avoid misdetection
#     try:
#             detected_lang = detect(user_input)
#             # Force English for anything other than Hindi
#             if detected_lang != 'hi':
#                 detected_lang = 'en'
#                 print(f"🌍 Detected language: {detected_lang}")
#             else: detected_lang='hi'
#     except:
#             detected_lang = 'en'
#             print(f"⚠️ Language detection failed, defaulting to English")

#     # Store the detected language in conversation state for TTS to use
#     if call_sid not in conversation_states:
#         conversation_states[call_sid] = {'conversation_count': 0, 'detected_lang': detected_lang}
#     else:
#         conversation_states[call_sid]['detected_lang'] = detected_lang
    
#     print(f"🔤 Stored language '{detected_lang}' in conversation state")
    
#     # Translate to English if not English
#     translated_input = user_input
#     if detected_lang != 'en':
#         try:
#             translator = GoogleTranslator(source=detected_lang, target='en')
#             translated_input = translator.translate(user_input)
#             print(f"🔄 Translated to English: {translated_input}")
#         except Exception as e:
#             print(f"⚠️ Translation error: {e}")
    
#     user_lower = translated_input.lower().strip()
#     user_clean = user_lower.rstrip('.,!?')

#     end_phrases = ["No","no", "no thank you", "nothing", "that's it", "nah", "bye", "goodbye", "no more questions", "no thanks", "nothing else", "that's all", "i'm done", "finished", "end call"]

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
#         goodbye_msg = "Thank you for calling Chitkara University. Have a great day!"
#         if detected_lang != 'en':
#             try:
#                 translator = GoogleTranslator(source='en', target=detected_lang)
#                 translated_goodbye = translator.translate(text=goodbye_msg)
#                 print(f"🔄 Translated goodbye to {detected_lang}: {translated_goodbye}")
                
#                 # Add Hindi characters for Hindi responses
#                 if detected_lang == 'hi' and not any(0x0900 <= ord(c) <= 0x097F for c in translated_goodbye):
#                     hindi_phrases = {
#                         'hi': "चितकारा विश्वविद्यालय को कॉल करने के लिए धन्यवाद। आपका दिन शुभ हो!"
#                     }
#                     if detected_lang in hindi_phrases:
#                         translated_goodbye = hindi_phrases[detected_lang]
#                         print(f"🔄 Using hardcoded Hindi goodbye phrase")
#                 goodbye_msg = translated_goodbye
#             except Exception as e:
#                 print(f"⚠️ Goodbye translation error: {e}")
#                 # Fallback to hardcoded Hindi goodbye if translation fails
#                 if detected_lang == 'hi':
#                     goodbye_msg = "चितकारा विश्वविद्यालय को कॉल करने के लिए धन्यवाद। आपका दिन शुभ हो!"
#                     print(f"🔄 Using fallback Hindi goodbye phrase")
#         await speak_and_wait(call_sid, goodbye_msg, hangup=True)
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
#     You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{translated_input}"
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

#     # Store original English response in conversation history
#     conversation_history[call_sid].append(user_input)
#     conversation_history[call_sid].append(response)

#     if len(conversation_history[call_sid]) > 10:
#         conversation_history[call_sid] = conversation_history[call_sid][-10:]

#     # Translate response back if needed
#     if detected_lang != 'en':
#         try:
#             translator = GoogleTranslator(source='en', target=detected_lang)
#             translated_response = translator.translate(text=response)
#             print(f"🔄 Translated response to {detected_lang}: {translated_response}")
            
#             # For Hindi responses, ensure proper formatting
#             if detected_lang == 'hi':
#                 # Make sure there are Hindi characters
#                 if not any(0x0900 <= ord(c) <= 0x097F for c in translated_response):
#                     # Try a different translation approach
#                     hindi_common_responses = {
#                         "I'm sorry": "मुझे खेद है",
#                         "Hello": "नमस्ते",
#                         "Thank you": "धन्यवाद",
#                         "University": "विश्वविद्यालय",
#                         "Chitkara": "चितकारा"
#                     }
#                     # Add Hindi words
#                     for eng, hin in hindi_common_responses.items():
#                         if eng.lower() in response.lower():
#                             translated_response = translated_response.replace(eng, hin)
                    
#                     # Still add greeting if no Hindi characters
#                     if not any(0x0900 <= ord(c) <= 0x097F for c in translated_response):
#                         translated_response = "नमस्ते! " + translated_response
#                 print(f"🔄 Added Hindi greeting to ensure Hindi display")
#             response = translated_response
#         except Exception as e:
#             print(f"⚠️ Response translation error: {e}")

#     await speak_and_wait(call_sid, response)

#     # Translate follow-up question
#     follow_up = "Is there anything else you would like to know about Chitkara University?"
#     if detected_lang != 'en':
#         try:
#             translator = GoogleTranslator(source='en', target=detected_lang)
#             translated_follow_up = translator.translate(text=follow_up)
#             print(f"🔄 Translated follow-up to {detected_lang}: {translated_follow_up}")
            
#             # Add Hindi characters for Hindi responses
#             if detected_lang == 'hi' and not any(0x0900 <= ord(c) <= 0x097F for c in translated_follow_up):
#                 hindi_phrases = {
#                     'hi': "क्या आप चितकारा विश्वविद्यालय के बारे में कुछ और जानना चाहेंगे?"
#                 }
#                 if detected_lang in hindi_phrases:
#                     translated_follow_up = hindi_phrases[detected_lang]
#                     print(f"🔄 Using hardcoded Hindi follow-up phrase")
            
#             follow_up = translated_follow_up
#         except Exception as e:
#             print(f"⚠️ Follow-up translation error: {e}")
    
#     await speak_and_wait(call_sid, follow_up)

#     if call_sid in call_states:
#         await asyncio.sleep(0.5)
#         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#         print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")

#     if call_sid in conversation_states:
#         conversation_states[call_sid]['conversation_count'] += 1
#         print(f"🔢 User has asked {conversation_states[call_sid]['conversation_count']} questions - unlimited conversation!")





# import asyncio
# from config import llm, GOOGLE_API_KEY
# from tts import speak_and_wait
# from config import conversation_history, conversation_states, call_states
# from deep_translator import GoogleTranslator
# from langdetect import detect

# async def process_university_query(call_sid: str, user_input: str):
#     """Process user query with Gemini for Chitkara University information"""
#     print(f"🤖 Processing query for call {call_sid}: {user_input}")
    
#     # Simple approach: Let the user choose language with keywords
    
#     # Check for common English phrases first to avoid misdetection
#     try:
#             detected_lang = detect(user_input)
#             # Force English for anything other than Hindi
#             if detected_lang != 'hi':
#                 detected_lang = 'en'
#                 print(f"🌍 Detected language: {detected_lang}")
#             else: detected_lang='hi'
#     except:
#             detected_lang = 'en'
#             print(f"⚠️ Language detection failed, defaulting to English")

#     # Store the detected language in conversation state for TTS to use
#     if call_sid not in conversation_states:
#         conversation_states[call_sid] = {'conversation_count': 0, 'detected_lang': detected_lang}
#     else:
#         conversation_states[call_sid]['detected_lang'] = detected_lang
    
#     print(f"🔤 Stored language '{detected_lang}' in conversation state")
    
#     # Translate to English if not English

#     # // trnaslated to english and passsed further to  gemini
#     translated_input = user_input
#     if detected_lang != 'en':
#         try:
#             translator = GoogleTranslator(source=detected_lang, target='en')
#             translated_input = translator.translate(user_input)
#             print(f"🔄 Translated to English: {translated_input}")
#         except Exception as e:
#             print(f"⚠️ Translation error: {e}")
    
#     user_lower = translated_input.lower().strip()
#     user_clean = user_lower.rstrip('.,!?')

#     end_phrases = ["No","no", "no thank you", "nothing", "that's it", "nah", "bye", "goodbye", "no more questions", "no thanks", "nothing else", "that's all", "i'm done", "finished", "end call"]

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
#         goodbye_msg = "Thank you for calling Chitkara University. Have a great day!"
#         if detected_lang != 'en':
#             try:
#                 translator = GoogleTranslator(source='en', target=detected_lang)
#                 translated_goodbye = translator.translate(text=goodbye_msg)
#                 print(f"🔄 Translated goodbye to {detected_lang}: {translated_goodbye}")
                
#                 # Add Hindi characters for Hindi responses
#                 if detected_lang == 'hi' and not any(0x0900 <= ord(c) <= 0x097F for c in translated_goodbye):
#                     hindi_phrases = {
#                         'hi': "चितकारा विश्वविद्यालय को कॉल करने के लिए धन्यवाद। आपका दिन शुभ हो!"
#                     }
#                     if detected_lang in hindi_phrases:
#                         translated_goodbye = hindi_phrases[detected_lang]
#                         print(f"🔄 Using hardcoded Hindi goodbye phrase")
#                 goodbye_msg = translated_goodbye
#             except Exception as e:
#                 print(f"⚠️ Goodbye translation error: {e}")
#                 # Fallback to hardcoded Hindi goodbye if translation fails
#                 if detected_lang == 'hi':
#                     goodbye_msg = "चितकारा विश्वविद्यालय को कॉल करने के लिए धन्यवाद। आपका दिन शुभ हो!"
#                     print(f"🔄 Using fallback Hindi goodbye phrase")
#         await speak_and_wait(call_sid, goodbye_msg, hangup=True)
#         return

#     if call_sid not in conversation_history:
#         conversation_history[call_sid] = []

#     conversation_context = ""
#     if conversation_history[call_sid]:
#         # Include last 3 items from conversation history (increased from 2)
#         recent_history = conversation_history[call_sid][-3:]
#         conversation_context = "\n\nPrevious exchange:\n"
#         for i in range(0, len(recent_history), 2):
#             if i + 1 < len(recent_history):
#                 conversation_context += f"User previously asked: {recent_history[i]}\n"
#                 conversation_context += f"You responded: {recent_history[i+1]}\n"

#     university_prompt = f"""
#     You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{translated_input}"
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

#     # Store original English response in conversation history
#     conversation_history[call_sid].append(user_input)
#     conversation_history[call_sid].append(response)

#     # Store only the last exchange (reduced from 10)
#     if len(conversation_history[call_sid]) > 4:
#         conversation_history[call_sid] = conversation_history[call_sid][-4:]

#     # Translate response back if needed

#     # // it is trnsalting the english response form gemini...if the detected or user language is non english thn it will convert it into that language and passed it to tts
#     if detected_lang != 'en':
#         try:
#             translator = GoogleTranslator(source='en', target=detected_lang)
#             translated_response = translator.translate(text=response)
#             print(f"🔄 Translated response to {detected_lang}: {translated_response}")
            
#         #     # For Hindi responses, ensure proper formatting
#         #     if detected_lang == 'hi':
#         #         # Make sure there are Hindi characters
#         #         if not any(0x0900 <= ord(c) <= 0x097F for c in translated_response):
#         #             # Try a different translation approach
#         #             hindi_common_responses = {
#         #                 "I'm sorry": "मुझे खेद है",
#         #                 "Hello": "नमस्ते",
#         #                 "Thank you": "धन्यवाद",
#         #                 "University": "विश्वविद्यालय",
#         #                 "Chitkara": "चितकारा"
#         #             }
#         #             # Add Hindi words
#         #             for eng, hin in hindi_common_responses.items():
#         #                 if eng.lower() in response.lower():
#         #                     translated_response = translated_response.replace(eng, hin)
                    
#         #             # Still add greeting if no Hindi characters
#         #             if not any(0x0900 <= ord(c) <= 0x097F for c in translated_response):
#         #                 translated_response = "नमस्ते! " + translated_response
#         #         print(f"🔄 Added Hindi greeting to ensure Hindi display")
#             response = translated_response
#         except Exception as e:
#             print(f"⚠️ Response translation error: {e}")
#     await speak_and_wait(call_sid, response)

#     # Translate follow-up question
#     follow_up = "Is there anything else you would like to know about Chitkara University?"
#     if detected_lang != 'en':
#         try:
#             translator = GoogleTranslator(source='en', target=detected_lang)
#             translated_follow_up = translator.translate(text=follow_up)
#             print(f"🔄 Translated follow-up to {detected_lang}: {translated_follow_up}")
            
#             # Add Hindi characters for Hindi responses
#             # if detected_lang == 'hi' and not any(0x0900 <= ord(c) <= 0x097F for c in translated_follow_up):
#             #     hindi_phrases = {
#             #         'hi': "क्या आप चितकारा विश्वविद्यालय के बारे में कुछ और जानना चाहेंगे?"
#             #     }
#             #     if detected_lang in hindi_phrases:
#             #         translated_follow_up = hindi_phrases[detected_lang]
#             #         print(f"🔄 Using hardcoded Hindi follow-up phrase")
            
#             follow_up = translated_follow_up
#         except Exception as e:
#             print(f"⚠️ Follow-up translation error: {e}")
    
#     await speak_and_wait(call_sid, follow_up)

#     if call_sid in call_states:
#         await asyncio.sleep(0.5)
#         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#         print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")

#     if call_sid in conversation_states:
#         conversation_states[call_sid]['conversation_count'] += 1
#         print(f"🔢 User has asked {conversation_states[call_sid]['conversation_count']} questions - unlimited conversation!")











# import asyncio
# from config import llm, GOOGLE_API_KEY
# from tts import speak_and_wait
# from config import conversation_history, conversation_states, call_states
# from deep_translator import GoogleTranslator
# from langdetect import detect

# async def process_university_query(call_sid: str, user_input: str):
#     """Process user query with Gemini for Chitkara University information"""
#     print(f"🤖 Processing query for call {call_sid}: {user_input}")
    
#     # Simple approach: Let the user choose language with keywords
    
#     # Check for common English phrases first to avoid misdetection
#     try:
#             detected_lang = detect(user_input)
#             # Force English for anything other than Hindi
#             if detected_lang != 'hi':
#                 detected_lang = 'en'
#                 print(f"🌍 Detected language: {detected_lang}")
#             else: detected_lang='hi'
#     except:
#             detected_lang = 'en'
#             print(f"⚠️ Language detection failed, defaulting to English")

#     # Store the detected language in conversation state for TTS to use
#     if call_sid not in conversation_states:
#         conversation_states[call_sid] = {'conversation_count': 0, 'detected_lang': detected_lang}
#     else:
#         conversation_states[call_sid]['detected_lang'] = detected_lang
    
#     print(f"🔤 Stored language '{detected_lang}' in conversation state")
    
#     # Translate to English if not English

#     # // trnaslated to english and passsed further to  gemini
#     translated_input = user_input
#     if detected_lang != 'en':
#         try:
#             translator = GoogleTranslator(source=detected_lang, target='en')
#             translated_input = translator.translate(user_input)
#             print(f"🔄 Translated to English: {translated_input}")
#         except Exception as e:
#             print(f"⚠️ Translation error: {e}")
#             print(f"🔄 Continuing with original input: {user_input}")
    
    
#     user_lower = translated_input.lower().strip()
#     user_clean = user_lower.rstrip('.,!?')

#     end_phrases = ["No","no", "no thank you", "nothing", "that's it", "nah", "bye", "goodbye", "no more questions", "no thanks", "nothing else", "that's all", "i'm done", "finished", "end call"]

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
#         goodbye_msg = "Thank you for calling Chitkara University. Have a great day!"
#         if detected_lang != 'en':
#             try:
#                 translator = GoogleTranslator(source='en', target=detected_lang)
#                 translated_goodbye = translator.translate(text=goodbye_msg)
#                 print(f"🔄 Translated goodbye to {detected_lang}: {translated_goodbye}")
                
#                 # Add Hindi characters for Hindi responses
#                 if detected_lang == 'hi' and not any(0x0900 <= ord(c) <= 0x097F for c in translated_goodbye):
#                     hindi_phrases = {
#                         'hi': "चितकारा विश्वविद्यालय को कॉल करने के लिए धन्यवाद। आपका दिन शुभ हो!"
#                     }
#                     if detected_lang in hindi_phrases:
#                         translated_goodbye = hindi_phrases[detected_lang]
#                         print(f"🔄 Using hardcoded Hindi goodbye phrase")
#                 goodbye_msg = translated_goodbye
#             except Exception as e:
#                 print(f"⚠️ Goodbye translation error: {e}")
#                 # Fallback to hardcoded Hindi goodbye if translation fails
#                 if detected_lang == 'hi':
#                     goodbye_msg = "चितकारा विश्वविद्यालय को कॉल करने के लिए धन्यवाद। आपका दिन शुभ हो!"
#                     print(f"🔄 Using fallback Hindi goodbye phrase")
#         await speak_and_wait(call_sid, goodbye_msg, hangup=True)
#         return

#     if call_sid not in conversation_history:
#         conversation_history[call_sid] = []

#     conversation_context = ""
#     if conversation_history[call_sid]:
#         # Include last 3 items from conversation history (increased from 2)
#         recent_history = conversation_history[call_sid][-3:]
#         conversation_context = "\n\nPrevious exchange:\n"
#         for i in range(0, len(recent_history), 2):
#             if i + 1 < len(recent_history):
#                 conversation_context += f"User previously asked: {recent_history[i]}\n"
#                 conversation_context += f"You responded: {recent_history[i+1]}\n"

#     university_prompt = f"""
#     You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{translated_input}"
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

#     # Store original English response in conversation history
#     conversation_history[call_sid].append(user_input)
#     conversation_history[call_sid].append(response)

#     # Store only the last exchange (reduced from 10)
#     if len(conversation_history[call_sid]) > 4:
#         conversation_history[call_sid] = conversation_history[call_sid][-4:]

#     # Translate response back if needed

#     # // it is trnsalting the english response form gemini...if the detected or user language is non english thn it will convert it into that language and passed it to tts
#     if detected_lang != 'en':
#         try:
#             translator = GoogleTranslator(source='en', target=detected_lang)
#             translated_response = translator.translate(text=response)
#             print(f"🔄 Translated response to {detected_lang}: {translated_response}")
            
#         #     # For Hindi responses, ensure proper formatting
#         #     if detected_lang == 'hi':
#         #         # Make sure there are Hindi characters
#         #         if not any(0x0900 <= ord(c) <= 0x097F for c in translated_response):
#         #             # Try a different translation approach
#         #             hindi_common_responses = {
#         #                 "I'm sorry": "मुझे खेद है",
#         #                 "Hello": "नमस्ते",
#         #                 "Thank you": "धन्यवाद",
#         #                 "University": "विश्वविद्यालय",
#         #                 "Chitkara": "चितकारा"
#         #             }
#         #             # Add Hindi words
#         #             for eng, hin in hindi_common_responses.items():
#         #                 if eng.lower() in response.lower():
#         #                     translated_response = translated_response.replace(eng, hin)
                    
#         #             # Still add greeting if no Hindi characters
#         #             if not any(0x0900 <= ord(c) <= 0x097F for c in translated_response):
#         #                 translated_response = "नमस्ते! " + translated_response
#         #         print(f"🔄 Added Hindi greeting to ensure Hindi display")
#             response = translated_response
#         except Exception as e:
#             print(f"⚠️ Response translation error: {e}")
#     await speak_and_wait(call_sid, response)

#     # Translate follow-up question
#     follow_up = "Is there anything else you would like to know about Chitkara University?"
#     if detected_lang != 'en':
#         try:
#             translator = GoogleTranslator(source='en', target=detected_lang)
#             translated_follow_up = translator.translate(text=follow_up)
#             print(f"🔄 Translated follow-up to {detected_lang}: {translated_follow_up}")
            
#             # Add Hindi characters for Hindi responses
#             # if detected_lang == 'hi' and not any(0x0900 <= ord(c) <= 0x097F for c in translated_follow_up):
#             #     hindi_phrases = {
#             #         'hi': "क्या आप चितकारा विश्वविद्यालय के बारे में कुछ और जानना चाहेंगे?"
#             #     }
#             #     if detected_lang in hindi_phrases:
#             #         translated_follow_up = hindi_phrases[detected_lang]
#             #         print(f"🔄 Using hardcoded Hindi follow-up phrase")
            
#             follow_up = translated_follow_up
#         except Exception as e:
#             print(f"⚠️ Follow-up translation error: {e}")
    
#     await speak_and_wait(call_sid, follow_up)

#     if call_sid in call_states:
#         await asyncio.sleep(0.5)
#         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#         print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")

#     if call_sid in conversation_states:
#         conversation_states[call_sid]['conversation_count'] += 1
#         print(f"🔢 User has asked {conversation_states[call_sid]['conversation_count']} questions - unlimited conversation!")



#working fine before the data.py


# import asyncio
# from config import llm, GOOGLE_API_KEY
# from tts import speak_and_wait
# from config import conversation_history, conversation_states, call_states
# from deep_translator import GoogleTranslator
# from langdetect import detect
# from translator_utils import robust_translate, translate_to_english, translate_from_english, has_hindi_characters

# async def process_university_query(call_sid: str, user_input: str):
#     """Process user query with Gemini for Chitkara University information"""
#     print(f"🤖 Processing query for call {call_sid}: {user_input}")
    
#     # Simple approach: Let the user choose language with keywords
    
#     # Check for common English phrases first to avoid misdetection
#     try:
#             detected_lang = detect(user_input)
#             # Force English for anything other than Hindi
#             if detected_lang != 'hi':
#                 detected_lang = 'en'
#                 print(f"🌍 Detected language: {detected_lang}")
#             else: detected_lang='hi'
#     except:
#             detected_lang = 'en'
#             print(f"⚠️ Language detection failed, defaulting to English")

#     # Store the detected language in conversation state for TTS to use
#     if call_sid not in conversation_states:
#         conversation_states[call_sid] = {'conversation_count': 0, 'detected_lang': detected_lang}
#     else:
#         conversation_states[call_sid]['detected_lang'] = detected_lang
    
#     print(f"🔤 Stored language '{detected_lang}' in conversation state")
    
#     # Translate to English if not English

#     # // translated to english and passed further to gemini
#     translated_input = user_input
#     if detected_lang != 'en':
#         try:
#             # Use robust translation with timeout and retry
#             translated_input = await translate_to_english(user_input, detected_lang)
#             print(f"🔄 Translated to English: {translated_input}")
#         except Exception as e:
#             print(f"⚠️ Translation error: {e}")
#             print(f"🔄 Continuing with original input: {user_input}")
    
    
#     user_lower = translated_input.lower().strip()
#     user_clean = user_lower.rstrip('.,!?')

#     end_phrases = ["No","no", "no thank you", "nothing", "that's it", "nah", "bye", "goodbye", "no more questions", "no thanks", "nothing else", "that's all", "i'm done", "finished", "end call"]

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
#         goodbye_msg = "Thank you for calling Chitkara University. Have a great day!"
#         if detected_lang != 'en':
#             try:
#                 # Use robust translation with timeout and retry
#                 translated_goodbye = await translate_from_english(goodbye_msg, detected_lang)
#                 print(f"🔄 Translated goodbye to {detected_lang}: {translated_goodbye}")
                
#                 # Add Hindi characters for Hindi responses
#                 if detected_lang == 'hi' and not has_hindi_characters(translated_goodbye):
#                     hindi_phrases = {
#                         'hi': "चितकारा विश्वविद्यालय को कॉल करने के लिए धन्यवाद। आपका दिन शुभ हो!"
#                     }
#                     if detected_lang in hindi_phrases:
#                         translated_goodbye = hindi_phrases[detected_lang]
#                         print(f"🔄 Using hardcoded Hindi goodbye phrase")
#                 goodbye_msg = translated_goodbye
#             except Exception as e:
#                 print(f"⚠️ Goodbye translation error: {e}")
#                 # Fallback to hardcoded Hindi goodbye if translation fails
#                 if detected_lang == 'hi':
#                     goodbye_msg = "चितकारा विश्वविद्यालय को कॉल करने के लिए धन्यवाद। आपका दिन शुभ हो!"
#                     print(f"🔄 Using fallback Hindi goodbye phrase")
#         await speak_and_wait(call_sid, goodbye_msg, hangup=True)
#         return

#     if call_sid not in conversation_history:
#         conversation_history[call_sid] = []

#     conversation_context = ""
#     if conversation_history[call_sid]:
#         # Include last 3 items from conversation history (increased from 2)
#         recent_history = conversation_history[call_sid][-3:]
#         conversation_context = "\n\nPrevious exchange:\n"
#         for i in range(0, len(recent_history), 2):
#             if i + 1 < len(recent_history):
#                 conversation_context += f"User previously asked: {recent_history[i]}\n"
#                 conversation_context += f"You responded: {recent_history[i+1]}\n"

#     university_prompt = f"""
#     You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{translated_input}"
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

#     # Store original English response in conversation history
#     conversation_history[call_sid].append(user_input)
#     conversation_history[call_sid].append(response)

#     # Store only the last exchange (reduced from 10)
#     if len(conversation_history[call_sid]) > 4:
#         conversation_history[call_sid] = conversation_history[call_sid][-4:]

#     # Translate response back if needed

#     # // it is translating the english response from gemini...if the detected or user language is non english then it will convert it into that language and passed it to tts
#     if detected_lang != 'en':
#         try:
#             # Use robust translation with timeout and retry
#             translated_response = await translate_from_english(response, detected_lang)
#             print(f"🔄 Translated response to {detected_lang}: {translated_response}")
            
#         #     # For Hindi responses, ensure proper formatting
#         #     if detected_lang == 'hi':
#         #         # Make sure there are Hindi characters
#         #         if not has_hindi_characters(translated_response):
#         #             # Try a different translation approach
#         #             hindi_common_responses = {
#         #                 "I'm sorry": "मुझे खेद है",
#         #                 "Hello": "नमस्ते",
#         #                 "Thank you": "धन्यवाद",
#         #                 "University": "विश्वविद्यालय",
#         #                 "Chitkara": "चितकारा"
#         #             }
#         #             # Add Hindi words
#         #             for eng, hin in hindi_common_responses.items():
#         #                 if eng.lower() in response.lower():
#         #                     translated_response = translated_response.replace(eng, hin)
                    
#         #             # Still add greeting if no Hindi characters
#         #             if not has_hindi_characters(translated_response):
#         #                 translated_response = "नमस्ते! " + translated_response
#         #         print(f"🔄 Added Hindi greeting to ensure Hindi display")
#             response = translated_response
#         except Exception as e:
#             print(f"⚠️ Response translation error: {e}")
#     await speak_and_wait(call_sid, response)

#     # Translate follow-up question
#     follow_up = "Is there anything else you would like to know about Chitkara University?"
#     if detected_lang != 'en':
#         try:
#             # Use robust translation with timeout and retry
#             translated_follow_up = await translate_from_english(follow_up, detected_lang)
#             print(f"🔄 Translated follow-up to {detected_lang}: {translated_follow_up}")
            
#             # Add Hindi characters for Hindi responses
#             if detected_lang == 'hi' and not has_hindi_characters(translated_follow_up):
#                 hindi_phrases = {
#                     'hi': "क्या आप चितकारा विश्वविद्यालय के बारे में कुछ और जानना चाहेंगे?"
#                 }
#                 if detected_lang in hindi_phrases:
#                     translated_follow_up = hindi_phrases[detected_lang]
#                     print(f"🔄 Using hardcoded Hindi follow-up phrase")
            
#             follow_up = translated_follow_up
#         except Exception as e:
#             print(f"⚠️ Follow-up translation error: {e}")
    
#     await speak_and_wait(call_sid, follow_up)

#     if call_sid in call_states:
#         await asyncio.sleep(0.5)
#         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#         print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")

#     if call_sid in conversation_states:
#         conversation_states[call_sid]['conversation_count'] += 1
#         print(f"🔢 User has asked {conversation_states[call_sid]['conversation_count']} questions - unlimited conversation!")







# import asyncio
# from config import llm, GOOGLE_API_KEY
# from tts import speak_and_wait
# from config import conversation_history, conversation_states, call_states
# from deep_translator import GoogleTranslator
# from langdetect import detect
# from translator_utils import robust_translate, translate_to_english, translate_from_english, has_hindi_characters

# async def process_university_query(call_sid: str, user_input: str):
#     """Process user query with Gemini for Chitkara University information"""
#     print(f"🤖 Processing query for call {call_sid}: {user_input}")
    
#     # Simple approach: Let the user choose language with keywords
    
#     # Check for common English phrases first to avoid misdetection
#     try:
#             detected_lang = detect(user_input)
#             # Force English for anything other than Hindi
#             if detected_lang != 'hi':
#                 detected_lang = 'en'
#                 print(f"🌍 Detected language: {detected_lang}")
#             else: detected_lang='hi'
#     except:
#             detected_lang = 'en'
#             print(f"⚠️ Language detection failed, defaulting to English")

#     # Store the detected language in conversation state for TTS to use
#     if call_sid not in conversation_states:
#         conversation_states[call_sid] = {'conversation_count': 0, 'detected_lang': detected_lang}
#     else:
#         conversation_states[call_sid]['detected_lang'] = detected_lang
    
#     print(f"🔤 Stored language '{detected_lang}' in conversation state")
    
#     # Translate to English if not English

#     # // translated to english and passed further to gemini
#     translated_input = user_input
#     if detected_lang != 'en':
#         try:
#             # Use robust translation with timeout and retry
#             translated_input = await translate_to_english(user_input, detected_lang)    # the input has been converted into english

#             print(f"🔄 Translated to English: {translated_input}")
#         except Exception as e:
#             print(f"⚠️ Translation error: {e}")
#             print(f"🔄 Continuing with original input: {user_input}")
    
    
#     user_lower = translated_input.lower().strip()
#     user_clean = user_lower.rstrip('.,!?')

#     end_phrases = ["No","no", "no thank you", "nothing", "that's it", "nah", "bye", "goodbye", "no more questions", "no thanks", "nothing else", "that's all", "i'm done", "finished", "end call"]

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
#         goodbye_msg = "Thank you for calling Chitkara University. Have a great day!"
#         if detected_lang != 'en':
#             try:
#                 # Use robust translation with timeout and retry
#                 translated_goodbye = await translate_from_english(goodbye_msg, detected_lang)
#                 print(f"🔄 Translated goodbye to {detected_lang}: {translated_goodbye}")
                
#                 # Add Hindi characters for Hindi responses
#                 if detected_lang == 'hi' and not has_hindi_characters(translated_goodbye):
#                     hindi_phrases = {
#                         'hi': "चितकारा विश्वविद्यालय को कॉल करने के लिए धन्यवाद। आपका दिन शुभ हो!"
#                     }
#                     if detected_lang in hindi_phrases:
#                         translated_goodbye = hindi_phrases[detected_lang]
#                         print(f"🔄 Using hardcoded Hindi goodbye phrase")
#                 goodbye_msg = translated_goodbye
#             except Exception as e:
#                 print(f"⚠️ Goodbye translation error: {e}")
#                 # Fallback to hardcoded Hindi goodbye if translation fails
#                 if detected_lang == 'hi':
#                     goodbye_msg = "चितकारा विश्वविद्यालय को कॉल करने के लिए धन्यवाद। आपका दिन शुभ हो!"
#                     print(f"🔄 Using fallback Hindi goodbye phrase")
#         await speak_and_wait(call_sid, goodbye_msg, hangup=True)
#         return

#     if call_sid not in conversation_history:
#         conversation_history[call_sid] = []

#     conversation_context = ""
#     if conversation_history[call_sid]:
#         # Include last 3 items from conversation history (increased from 2)
#         recent_history = conversation_history[call_sid][-3:]
#         conversation_context = "\n\nPrevious exchange:\n"
#         for i in range(0, len(recent_history), 2):
#             if i + 1 < len(recent_history):
#                 conversation_context += f"User previously asked: {recent_history[i]}\n"
#                 conversation_context += f"You responded: {recent_history[i+1]}\n"

#     # Import query_llm_with_data from simple_rag.py here to avoid circular imports
#     try:
#         from simple_rag import query_llm_with_data
#         print(f"🔄 Using RAG-enhanced query system...")
        
#         # Use the simple_rag function to get a response based on document search
#         try:
#             response = await asyncio.wait_for(
#                 asyncio.to_thread(lambda: query_llm_with_data(translated_input, conversation_context)),
#                 timeout=20.0
#             )
#             print(f"🤖 RAG-enhanced response: {response}")
#         except asyncio.TimeoutError:
#             print(f"⏰ RAG query timeout after 20 econds")
#             response = "I'm having trouble processing your request right now. Could you please repeat your question?"
#         except Exception as e:
#             print(f"❌ RAG Error: {e}")
#             import traceback
#             traceback.print_exc()
#             response = "I'm having a little trouble right now. Could you please repeat your question?"
            
#     except ImportError:
#         # Fall back to direct LLM query if simple_rag is not available
#         print(f"⚠️ Simple RAG not available, falling back to direct query")
#         university_prompt = f"""
#         You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{translated_input}"
#         {conversation_context}
#         Provide a helpful, accurate, and concise response about Chitkara University. Use the conversation context to understand references like "it", "that course", "those documents", etc.
#         IMPORTANT: Keep your response very short - maximum 2 sentences only. Be direct and to the point.
#         """

#         try:
#             print(f"🔄 Calling Gemini API directly...")
#             response = await asyncio.wait_for(
#                 asyncio.to_thread(lambda: llm.invoke(university_prompt).content),
#                 timeout=15.0
#             )
#             print(f"🤖 Gemini response: {response}")
#         except asyncio.TimeoutError:
#             print(f"⏰ Gemini API timeout after 15 seconds")
#             response = "I'm having trouble processing your request right now. Could you please repeat your question?"
#         except Exception as e:
#             print(f"❌ Gemini Error: {e}")
#             import traceback
#             traceback.print_exc()
#             response = "I'm having a little trouble right now. Could you please repeat your question?"

#     # Store original English response in conversation history
#     conversation_history[call_sid].append(user_input)
#     conversation_history[call_sid].append(response)

#     # Store only the last exchange (reduced from 10)
#     if len(conversation_history[call_sid]) > 4:
#         conversation_history[call_sid] = conversation_history[call_sid][-4:]

#     # Translate response back if needed

#     # // it is translating the english response from gemini...if the detected or user language is non english then it will convert it into that language and passed it to tts
#     if detected_lang != 'en':
#         try:
#             # Use robust translation with timeout and retry
#             translated_response = await translate_from_english(response, detected_lang)
#             print(f"🔄 Translated response to {detected_lang}: {translated_response}")
            
#         #     # For Hindi responses, ensure proper formatting
#         #     if detected_lang == 'hi':
#         #         # Make sure there are Hindi characters
#         #         if not has_hindi_characters(translated_response):
#         #             # Try a different translation approach
#         #             hindi_common_responses = {
#         #                 "I'm sorry": "मुझे खेद है",
#         #                 "Hello": "नमस्ते",
#         #                 "Thank you": "धन्यवाद",
#         #                 "University": "विश्वविद्यालय",
#         #                 "Chitkara": "चितकारा"
#         #             }
#         #             # Add Hindi words
#         #             for eng, hin in hindi_common_responses.items():
#         #                 if eng.lower() in response.lower():
#         #                     translated_response = translated_response.replace(eng, hin)
                    
#         #             # Still add greeting if no Hindi characters
#         #             if not has_hindi_characters(translated_response):
#         #                 translated_response = "नमस्ते! " + translated_response
#         #         print(f"🔄 Added Hindi greeting to ensure Hindi display")
#             response = translated_response
#         except Exception as e:
#             print(f"⚠️ Response translation error: {e}")
#     await speak_and_wait(call_sid, response)

#     # Translate follow-up question
#     follow_up = "Is there anything else you would like to know about Chitkara University?"
#     if detected_lang != 'en':
#         try:
#             # Use robust translation with timeout and retry
#             translated_follow_up = await translate_from_english(follow_up, detected_lang)
#             print(f"🔄 Translated follow-up to {detected_lang}: {translated_follow_up}")
            
#             # Add Hindi characters for Hindi responses
#             if detected_lang == 'hi' and not has_hindi_characters(translated_follow_up):
#                 hindi_phrases = {
#                     'hi': "क्या आप चितकारा विश्वविद्यालय के बारे में कुछ और जानना चाहेंगे?"
#                 }
#                 if detected_lang in hindi_phrases:
#                     translated_follow_up = hindi_phrases[detected_lang]
#                     print(f"🔄 Using hardcoded Hindi follow-up phrase")
            
#             follow_up = translated_follow_up
#         except Exception as e:
#             print(f"⚠️ Follow-up translation error: {e}")
    
#     await speak_and_wait(call_sid, follow_up)

#     if call_sid in call_states:
#         await asyncio.sleep(0.5)
#         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#         print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")

#     if call_sid in conversation_states:
#         conversation_states[call_sid]['conversation_count'] += 1
#         print(f"🔢 User has asked {conversation_states[call_sid]['conversation_count']} questions - unlimited conversation!")






# import asyncio
# from config import llm, GOOGLE_API_KEY
# from tts import speak_and_wait
# from config import conversation_history, conversation_states, call_states
# from deep_translator import GoogleTranslator
# from langdetect import detect
# from translator_utils import robust_translate, translate_to_english, translate_from_english, has_hindi_characters

# async def process_university_query(call_sid: str, user_input: str):
#     """Process user query with Gemini for Chitkara University information"""
#     print(f"🤖 Processing query for call {call_sid}: {user_input}")
    
#     # Simple approach: Let the user choose language with keywords
    
#     # Check for common English phrases first to avoid misdetection
#     try:
#         detected_lang = detect(user_input)
#         # Force English for anything other than Hindi
#         if detected_lang != 'hi':
#             detected_lang = 'en'
#             print(f"🌍 Detected language: {detected_lang}")
#         else: detected_lang='hi'
#     except:
#         detected_lang = 'en'
#         print(f"⚠️ Language detection failed, defaulting to English")

#     # Store the detected language in conversation state for TTS to use
#     if call_sid not in conversation_states:
#         conversation_states[call_sid] = {'conversation_count': 0, 'detected_lang': detected_lang}
#     else:
#         conversation_states[call_sid]['detected_lang'] = detected_lang
    
#     print(f"🔤 Stored language '{detected_lang}' in conversation state")
    
#     # Translate to English if not English

#     # // translated to english and passed further to gemini
#     translated_input = user_input
#     if detected_lang != 'en':
#         try:
#             # Use robust translation with timeout and retry
#             translated_input = await translate_to_english(user_input, detected_lang)    # the input has been converted into english

#             print(f"🔄 Translated to English: {translated_input}")
#         except Exception as e:
#             print(f"⚠️ Translation error: {e}")
#             print(f"🔄 Continuing with original input: {user_input}")
    
    
#     user_lower = translated_input.lower().strip()
#     user_clean = user_lower.rstrip('.,!?')

#     end_phrases = ["No","no", "no thank you", "nothing", "that's it", "nah", "bye", "goodbye", "no more questions", "no thanks", "nothing else", "that's all", "i'm done", "finished", "end call"]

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
#         goodbye_msg = "Thank you for calling Chitkara University. Have a great day!"
#         if detected_lang != 'en':
#             try:
#                 # Use robust translation with timeout and retry
#                 translated_goodbye = await translate_from_english(goodbye_msg, detected_lang)
#                 print(f"🔄 Translated goodbye to {detected_lang}: {translated_goodbye}")
                
#                 # Add Hindi characters for Hindi responses
#                 if detected_lang == 'hi' and not has_hindi_characters(translated_goodbye):
#                     hindi_phrases = {
#                         'hi': "चितकारा विश्वविद्यालय को कॉल करने के लिए धन्यवाद। आपका दिन शुभ हो!"
#                     }
#                     if detected_lang in hindi_phrases:
#                         translated_goodbye = hindi_phrases[detected_lang]
#                         print(f"🔄 Using hardcoded Hindi goodbye phrase")
#                 goodbye_msg = translated_goodbye
#             except Exception as e:
#                 print(f"⚠️ Goodbye translation error: {e}")
#                 # Fallback to hardcoded Hindi goodbye if translation fails
#                 if detected_lang == 'hi':
#                     goodbye_msg = "चितकारा विश्वविद्यालय को कॉल करने के लिए धन्यवाद। आपका दिन शुभ हो!"
#                     print(f"🔄 Using fallback Hindi goodbye phrase")
#     # Check call status before goodbye
#         try:
#             from config import twilio_client
#             call_info = twilio_client.calls(call_sid).fetch()
#             if call_info.status not in ['in-progress', 'ringing']:
#                 print(f"⚠️ Call {call_sid} not active before goodbye TTS (status: {call_info.status}), skipping")
#                 return
#         except Exception as e:
#             print(f"❌ Error checking call status before goodbye: {e}")
#             return
        
#         await speak_and_wait(call_sid, goodbye_msg, hangup=True)
#         return

#     if call_sid not in conversation_history:
#         conversation_history[call_sid] = []

#     conversation_context = ""
#     if conversation_history[call_sid]:
#         # Include last 3 items from conversation history (increased from 2)
#         recent_history = conversation_history[call_sid][-3:]
#         conversation_context = "\n\nPrevious exchange:\n"
#         for i in range(0, len(recent_history), 2):
#             if i + 1 < len(recent_history):
#                 conversation_context += f"User previously asked: {recent_history[i]}\n"
#                 conversation_context += f"You responded: {recent_history[i+1]}\n"

#     # Import query_llm_with_data from simple_rag.py here to avoid circular imports
#     try:
#         from simple_rag import query_llm_with_data
#         print(f"🔄 Using RAG-enhanced query system...")
        
#         # Use the simple_rag function to get a response based on document search
#         try:
#             response = await asyncio.wait_for(
#                 asyncio.to_thread(lambda: query_llm_with_data(translated_input, conversation_context)),
#                 timeout=20.0
#             )
#             print(f"🤖 RAG-enhanced response: {response}")
#         except asyncio.TimeoutError:
#             print(f"⏰ RAG query timeout after 20 econds")
#             response = "I'm having trouble processing your request right now. Could you please repeat your question?"
#         except Exception as e:
#             print(f"❌ RAG Error: {e}")
#             import traceback
#             traceback.print_exc()
#             response = "I'm having a little trouble right now. Could you please repeat your question?"
            
#     except ImportError:
#         # Fall back to direct LLM query if simple_rag is not available
#         print(f"⚠️ Simple RAG not available, falling back to direct query")
#         university_prompt = f"""
#         You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{translated_input}"
#         {conversation_context}
#         Provide a helpful, accurate, and concise response about Chitkara University. Use the conversation context to understand references like "it", "that course", "those documents", etc.
#         IMPORTANT: Keep your response very short - maximum 2 sentences only. Be direct and to the point.
#         """

#         try:
#             print(f"🔄 Calling Gemini API directly...")
#             response = await asyncio.wait_for(
#                 asyncio.to_thread(lambda: llm.invoke(university_prompt).content),
#                 timeout=15.0
#             )
#             print(f"🤖 Gemini response: {response}")
#         except asyncio.TimeoutError:
#             print(f"⏰ Gemini API timeout after 15 seconds")
#             response = "I'm having trouble processing your request right now. Could you please repeat your question?"
#         except Exception as e:
#             print(f"❌ Gemini Error: {e}")
#             import traceback
#             traceback.print_exc()
#             response = "I'm having a little trouble right now. Could you please repeat your question?"

#     # Store original English response in conversation history
#     conversation_history[call_sid].append(user_input)
#     conversation_history[call_sid].append(response)

#     # Store only the last exchange (reduced from 10)
#     if len(conversation_history[call_sid]) > 4:
#         conversation_history[call_sid] = conversation_history[call_sid][-4:]

#     # Translate response back if needed

#     # // it is translating the english response from gemini...if the detected or user language is non english then it will convert it into that language and passed it to tts
#     if detected_lang != 'en':
#         try:
#             # Use robust translation with timeout and retry
#             translated_response = await translate_from_english(response, detected_lang)
#             print(f"🔄 Translated response to {detected_lang}: {translated_response}")
            
#             response = translated_response
#         except Exception as e:
#             print(f"⚠️ Response translation error: {e}")
#     # Check call status before speaking
#     try:
#         from config import twilio_client
#         call_info = twilio_client.calls(call_sid).fetch()
#         if call_info.status not in ['in-progress', 'ringing']:
#             print(f"⚠️ Call {call_sid} not active before response TTS (status: {call_info.status}), skipping")
#             return
#     except Exception as e:
#         print(f"❌ Error checking call status before response: {e}")
#         return
    
#     await speak_and_wait(call_sid, response)

#     # --- RACE CONDITION FIX ---
#     # After speaking, the user may have hung up. Check if the call still exists in our state.
#     if call_sid not in call_states:
#         print(f"🏃 Call {call_sid} ended during AI response. Aborting follow-up.")
#         return

#     # Translate follow-up question
#     follow_up = "Is there anything else you would like to know about Chitkara University?"
#     if detected_lang != 'en':
#         try:
#             # Use robust translation with timeout and retry
#             translated_follow_up = await translate_from_english(follow_up, detected_lang)
#             print(f"🔄 Translated follow-up to {detected_lang}: {translated_follow_up}")
            
#             # Add Hindi characters for Hindi responses
#             if detected_lang == 'hi' and not has_hindi_characters(translated_follow_up):
#                 hindi_phrases = {
#                     'hi': "क्या आप चितकारा विश्वविद्यालय के बारे में कुछ और जानना चाहेंगे?"
#                 }
#                 if detected_lang in hindi_phrases:
#                     translated_follow_up = hindi_phrases[detected_lang]
#                     print(f"🔄 Using hardcoded Hindi follow-up phrase")
            
#             follow_up = translated_follow_up
#         except Exception as e:
#             print(f"⚠️ Follow-up translation error: {e}")
    
#     # Check call status before follow-up
#     try:
#         from config import twilio_client
#         call_info = twilio_client.calls(call_sid).fetch()
#         if call_info.status not in ['in-progress', 'ringing']:
#             print(f"⚠️ Call {call_sid} not active before follow-up TTS (status: {call_info.status}), skipping")
#             return
#     except Exception as e:
#         print(f"❌ Error checking call status before follow-up: {e}")
#         return
    
#     await speak_and_wait(call_sid, follow_up)

#     # --- RACE CONDITION FIX ---
#     # Final check before updating state. If the call ended during the follow-up, do not proceed.
#     if call_sid in call_states:
#         await asyncio.sleep(0.5)
#         call_states[call_sid] = {'status': 'WAITING_INPUT', 'input_start_time': asyncio.get_event_loop().time()}
#         print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")

#         if call_sid in conversation_states:
#             conversation_states[call_sid]['conversation_count'] += 1
#             print(f"🔢 User has asked {conversation_states[call_sid]['conversation_count']} questions - unlimited conversation!")
#     else:
#         print(f"🏃 Call {call_sid} ended during follow-up prompt. State not updated.")













# 12/10/25


# //according to new state managemnet
#working fine with new state and is before new tts stream and lllm
import asyncio
from config import llm, GOOGLE_API_KEY, state_manager
from tts import speak_and_wait
from deep_translator import GoogleTranslator
from langdetect import detect
from translator_utils import robust_translate, translate_to_english, translate_from_english, has_hindi_characters

import asyncio
from config import llm, GOOGLE_API_KEY, state_manager
from tts import speak_and_wait
from langdetect import detect
from translator_utils import robust_translate, translate_to_english, translate_from_english, has_hindi_characters

async def process_university_query(call_sid: str, user_input: str):
    """Process user query with Gemini for Chitkara University information"""
    print(f"🤖 Processing query for call {call_sid}: {user_input}")
    
    # Check if the call still exists using state manager
    if not state_manager.is_call_active(call_sid):
        print(f"⚠️ Call {call_sid} no longer active, skipping LLM processing")
        return
        
    # Update call state to PROCESSING
    state_manager.update_call_state(call_sid, 'PROCESSING')     #here also state is updated
    
    # Simple approach: Let the user choose language with keywords
    
    # Check for common English phrases first to avoid misdetection
    # try:
    #     detected_lang = detect(user_input)
    #     # Force English for anything other than Hindi
    #     if detected_lang != 'hi':
    #         detected_lang = 'en'
    #         print(f"🌍 Detected language: {detected_lang}")
    #     else: detected_lang='hi'
    # except:
    #     detected_lang = 'en'
    #     print(f"⚠️ Language detection failed, defaulting to English")
    try:
        detected_lang = detect(user_input)
        # Only consider Hindi or English for simplicity
        if detected_lang != 'hi':
            detected_lang = 'en'
        print(f"🌍 Detected language using langdetect: {detected_lang}")
    except Exception:
        detected_lang = 'en'
        print("⚠️ Language detection failed, defaulting to English")

    # Store the detected language using state manager
    state_manager.update_language(call_sid, detected_lang)
    print(f"🔤 Stored language '{detected_lang}' in conversation state")
    
    # Translate to English if not English

    # // translated to english and passed further to gemini
    translated_input = user_input
    if detected_lang != 'en':
        try:
            # Use robust translation with timeout and retry
            translated_input = await translate_to_english(user_input, detected_lang)    # the input has been converted into english

            print(f"🔄 Translated to English: {translated_input}")
        except Exception as e:
            print(f"⚠️ Translation error: {e}")
            print(f"🔄 Continuing with original input: {user_input}")
    
    
    user_lower = translated_input.lower().strip()
    user_clean = user_lower.rstrip('.,!?')

    end_phrases = ["No","no", "no thank you", "nothing", "that's it", "nah", "bye", "goodbye", "no more questions", "no thanks", "nothing else", "that's all", "i'm done", "finished", "end call"]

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
                # Use robust translation with timeout and retry
                translated_goodbye = await translate_from_english(goodbye_msg, detected_lang)
                print(f"🔄 Translated goodbye to {detected_lang}: {translated_goodbye}")
                
                # Add Hindi characters for Hindi responses
                if detected_lang == 'hi' and not has_hindi_characters(translated_goodbye):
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
    # Check call status before goodbye
        try:
            from config import twilio_client
            call_info = twilio_client.calls(call_sid).fetch()
            if call_info.status not in ['in-progress', 'ringing']:
                print(f"⚠️ Call {call_sid} not active before goodbye TTS (status: {call_info.status}), skipping")
                return
        except Exception as e:
            print(f"❌ Error checking call status before goodbye: {e}")
            return
        
        await speak_and_wait(call_sid, goodbye_msg, hangup=True)
        return

    # Get conversation context from state manager
    conversation_context = state_manager.get_conversation_context(call_sid)
    
    # Debug the conversation context
    print(f"🔍 DEBUG - Formatted conversation context being used: {conversation_context}")

    # Import query_llm_with_data from simple_rag.py here to avoid circular imports
    try:
        from simple_rag import query_llm_with_data
        print(f"🔄 Using improved RAG-enhanced query system with SentenceSplitter...")
        
        # Use the simple_rag function to get a response based on document search
        try:            
            response = await asyncio.wait_for(
                asyncio.to_thread(lambda: query_llm_with_data(translated_input, conversation_context, call_sid=call_sid)),
                timeout=30.0
            )
            
            # Validate response
            if not response or response.strip() == "":
                response = "I'm sorry, I couldn't generate a proper response. Could you please repeat your question?"
            
            print(f"🤖 Improved RAG-enhanced response: {response}")
            
        except asyncio.TimeoutError:
            print(f"⏰ RAG query timeout after 20 seconds")
            response = "I'm having trouble processing your request right now. Could you please repeat your question?"
        except Exception as e:
            print(f"❌ RAG Error: {e}")
            import traceback
            traceback.print_exc()
            response = "I'm having a little trouble right now. Could you please repeat your question?"
            
    except ImportError:
        # Fall back to direct LLM query if simple_rag is not available
        print(f"⚠️ Simple RAG not available, falling back to direct query")
        university_prompt = f"""
        You are a helpful AI assistant for Chitkara University. A prospective student or parent has asked: "{translated_input}"
        {conversation_context}
        
        INSTRUCTIONS:
        1. Provide a helpful, accurate, and concise response about Chitkara University
        2. Use the conversation context to understand references like "it", "that course", etc.
        3. Your response MUST be EXTREMELY SHORT - max 2-3 lines, no more than 50 words total
        4. Be direct and to the point, focusing only on essential information
        5. Understand that the user's query may contain mispronunciations or errors - interpret their intent generously
        """

        try:
            print(f"🔄 Calling Gemini API directly...")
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

    # Store original English response in conversation history using state manager
    state_manager.add_to_conversation_history(call_sid, user_input, response)
    
    # Debug the updated conversation history
    print(f"🔍 DEBUG - Updated conversation history after adding new exchange")

    # Translate response back if needed (with corruption detection)
    if detected_lang != 'en':
        try:
            # Use robust translation with timeout and retry
            translated_response = await translate_from_english(response, detected_lang)
            print(f"🔄 Translated response to {detected_lang}: {translated_response}")
            
            # Validate translation - if it looks corrupted, use English
            if (len(translated_response) > len(response) * 3 or 
                'thaumak' in translated_response or 
                'kanak' in translated_response or
                'rabras' in translated_response):
                print(f"⚠️ Translation appears corrupted, using English response")
                response = response  # Keep original English
            else:
                response = translated_response
        except Exception as e:
            print(f"⚠️ Response translation error, using English: {e}")
    
    # Check call status before speaking
    try:
        from config import twilio_client
        call_info = twilio_client.calls(call_sid).fetch()
        if call_info.status not in ['in-progress', 'ringing']:
            print(f"⚠️ Call {call_sid} not active before response TTS (status: {call_info.status}), skipping")
            return
    except Exception as e:
        print(f"❌ Error checking call status before response: {e}")
        return
    
    await speak_and_wait(call_sid, response)

    # --- RACE CONDITION FIX ---
    # After speaking, the user may have hung up. Check if the call still exists in our state.
    if not state_manager.is_call_active(call_sid):
        print(f"🏃 Call {call_sid} ended during AI response. Aborting follow-up.")
        return

    # Translate follow-up question
    follow_up = "Is there anything else you would like to know about Chitkara University?"
    if detected_lang != 'en':
        try:
            # Use robust translation with timeout and retry
            translated_follow_up = await translate_from_english(follow_up, detected_lang)
            print(f"🔄 Translated follow-up to {detected_lang}: {translated_follow_up}")
            
            # Validate translation - if corrupted, use hardcoded Hindi or English
            if (len(translated_follow_up) > len(follow_up) * 3 or 
                'thaumak' in translated_follow_up or 
                'kanak' in translated_follow_up):
                print(f"⚠️ Follow-up translation corrupted, using fallback")
                if detected_lang == 'hi':
                    follow_up = "क्या आप चितकारा विश्वविद्यालय के बारे में कुछ और जानना चाहेंगे?"
                else:
                    follow_up = follow_up  # Keep English
            else:
                # Add Hindi characters for Hindi responses if missing
                if detected_lang == 'hi' and not has_hindi_characters(translated_follow_up):
                    follow_up = "क्या आप चितकारा विश्वविद्यालय के बारे में कुछ और जानना चाहेंगे?"
                    print(f"🔄 Using hardcoded Hindi follow-up phrase")
            
            follow_up = translated_follow_up
        except Exception as e:
            print(f"⚠️ Follow-up translation error: {e}")
    
    # Check call status before follow-up
    try:
        from config import twilio_client
        call_info = twilio_client.calls(call_sid).fetch()
        if call_info.status not in ['in-progress', 'ringing']:
            print(f"⚠️ Call {call_sid} not active before follow-up TTS (status: {call_info.status}), skipping")
            return
    except Exception as e:
        print(f"❌ Error checking call status before follow-up: {e}")
        return
    
    await speak_and_wait(call_sid, follow_up)

    # --- RACE CONDITION FIX ---
    # Final check before updating state. If the call ended during the follow-up, do not proceed.
    if state_manager.is_call_active(call_sid):
        # await asyncio.sleep(0.5)
        state_manager.set_call_state(call_sid, 'WAITING_INPUT')
        state_manager.set_input_start_time(call_sid, asyncio.get_event_loop().time())
        print(f"🎤 READY FOR IMMEDIATE INPUT - You can speak now!")

        state_manager.increment_conversation_count(call_sid)
        print(f"🔢 User has asked {state_manager.get_conversation_count(call_sid)} questions - unlimited conversation!")
    else:
        print(f"🏃 Call {call_sid} ended during follow-up prompt. State not updated.")

