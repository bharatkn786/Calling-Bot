import os
from dotenv import load_dotenv
import sys

print("Checking Deepgram API key...")

# Force reload of environment variables
print("Loading .env file...")
result = load_dotenv(override=True)
print(f"Load .env result: {result}")

# Check Deepgram API Key
print("Checking for DEEPGRAM_API_KEY...")
deepgram_key = os.getenv("DEEPGRAM_API_KEY")
print(f"Got key: {deepgram_key is not None}")

if not deepgram_key:
    print("❌ DEEPGRAM_API_KEY is not set in environment variables")
else:
    # Only show first few and last few characters to protect the key
    masked_key = deepgram_key[:4] + "..." + deepgram_key[-4:] if len(deepgram_key) > 8 else "Key too short"
    print(f"✅ DEEPGRAM_API_KEY found: {masked_key}")
    print(f"   Key length: {len(deepgram_key)} characters")
    
    # Check for common issues
    if deepgram_key.startswith(" ") or deepgram_key.endswith(" "):
        print("⚠️ WARNING: Your API key has leading or trailing spaces, which may cause authentication issues")
    
    # Check if it looks like a valid Deepgram key (typically starts with specific pattern)
    if not (deepgram_key.startswith("") and len(deepgram_key) > 20):
        print("⚠️ WARNING: Your API key may not be in the expected format")

print("\nTo verify your key's validity, you can also run a direct test with the Deepgram API...")