import asyncio

def estimate_speech_duration(text: str, wpm=150) -> float:
    word_count = len(text.split())
    return (word_count / wpm) * 60 + 1.0

async def cleanup_after_delay(clean_all_state):
    await asyncio.sleep(3)
    clean_all_state()
