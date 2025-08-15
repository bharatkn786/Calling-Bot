from googletrans import Translator

def test_translation():
    """Test the translation functionality"""
    translator = Translator()
    
    # Test different languages
    test_inputs = [
        ("Hello, how are you?", "en"),  # English
        ("Hola, ¿cómo estás?", "es"),   # Spanish
        ("नमस्ते, आप कैसे हैं?", "hi"),  # Hindi
        ("こんにちは、お元気ですか？", "ja"),  # Japanese
        ("Bonjour, comment ça va?", "fr")  # French
    ]
    
    print("Testing language detection and translation...")
    
    for text, expected_lang in test_inputs:
        try:
            # Detect language
            detected = translator.detect(text)
            detected_lang = detected.lang
            
            # Translate to English
            english = translator.translate(text, dest='en').text
            
            # Translate back to original
            back_translation = translator.translate(english, dest=detected_lang).text
            
            print(f"\nInput ({expected_lang}): {text}")
            print(f"Detected: {detected_lang} ({detected.confidence:.2f} confidence)")
            print(f"English: {english}")
            print(f"Back to {detected_lang}: {back_translation}")
            print("-" * 50)
            
        except Exception as e:
            print(f"Error with '{text}': {e}")
    
    print("\nTranslation test complete!")

if __name__ == "__main__":
    test_translation()
