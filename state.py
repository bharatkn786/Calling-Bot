# import asyncio
# from config import call_states, conversation_states, conversation_history, active_websockets

# cleanup_in_progress = False

# def clean_all_state():
#     """Clean up all global state"""
#     global cleanup_in_progress
#     if cleanup_in_progress:
#         return

#     cleanup_in_progress = True
#     call_states.clear()
#     conversation_states.clear()
#     conversation_history.clear()
#     active_websockets.clear()
#     print("=" * 60)
#     print("🧹 CALL ENDED - ALL STATE CLEANED UP")
#     print("🔄 SERVER RESET COMPLETE")
#     print("📞 READY FOR NEW CALLS!")
#     print("=" * 60)
#     cleanup_in_progress = False

# async def cleanup_after_delay():
#     """Wait a moment then clean up all state"""
#     await asyncio.sleep(3)
#     clean_all_state()


# def estimate_speech_duration(text: str, wpm=150) -> float:
#     """Estimate how long it takes to speak the text"""
#     word_count = len(text.split())
#     return (word_count / wpm) * 60 + 3.0



# //according to new state managemnet
import asyncio
from config import state_manager

# Maintaining these functions for compatibility with existing code
# but they now use the state manager internally

def clean_all_state():
    """Clean up all global state"""
    # Not actually needed - state manager handles cleanup per-call
    # This is retained for backward compatibility
    print("=" * 60)
    print("🧹 CLEAN ALL STATE REQUESTED - NOW HANDLED BY STATE MANAGER")
    print("📞 READY FOR NEW CALLS!")
    print("=" * 60)

async def cleanup_after_delay():
    """Wait a moment then clean up all state"""
    # Not needed - retained for compatibility
    await asyncio.sleep(3)
    # No action needed - state manager handles cleanup

def estimate_speech_duration(text: str, wpm=150) -> float:
    """Estimate how long it takes to speak the text"""
    word_count = len(text.split())
    return (word_count / wpm) * 60 + 3.0


