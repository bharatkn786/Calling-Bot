import asyncio

def estimate_speech_duration(text: str, wpm=150) -> float:
    word_count = len(text.split())
    # Reduced buffer from +4.0 seconds to +2.0 seconds
    return (word_count / wpm) * 60 + 2.0

async def cleanup_after_delay(clean_all_state):
    # Reduced sleep time from 3 to 1 second
    # await asyncio.sleep(1)
    clean_all_state()
# def estimate_speech_duration(text: str, wpm=150, buffer_ratio: float = 0.02) -> float:
#     word_count = len(text.split())
#     base_time = (word_count / wpm) * 60
#     return base_time * (1 + buffer_ratio)

# async def cleanup_after_delay(clean_all_state):
#     await asyncio.sleep(3)
#     clean_all_state()