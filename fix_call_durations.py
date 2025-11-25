# """
# Fix Call Durations Script
# ==========================
# This script fixes calls that have unrealistic durations (thousands of minutes)
# by estimating a reasonable duration based on typical call length.

# Problem: Old stale calls have created_at from weeks ago but updated_at from today
# Solution: Set updated_at to a reasonable time after created_at
# """

# from pymongo import MongoClient
# from datetime import datetime, timedelta
# import os
# from dotenv import load_dotenv

# load_dotenv()

# MONGODB_URL = os.getenv("MONGODB_URL")
# DATABASE_NAME = os.getenv("DATABASE_NAME")

# def fix_call_durations(max_reasonable_minutes=60):
#     """
#     Fix calls with unrealistic durations
    
#     Args:
#         max_reasonable_minutes: Maximum reasonable call duration (default: 60 minutes)
#     """
    
#     try:
#         # Connect to MongoDB
#         print("🔌 Connecting to MongoDB...")
#         client = MongoClient(MONGODB_URL)
#         db = client[DATABASE_NAME]
#         calls_collection = db["calls"]
#         print("✅ Connected to database\n")
        
#         # Find all completed calls
#         print("🔍 Searching for calls with unrealistic durations...")
#         all_completed_calls = list(calls_collection.find({
#             "status": "completed",
#             "created_at": {"$exists": True},
#             "updated_at": {"$exists": True}
#         }))
        
#         calls_to_fix = []
        
#         for call in all_completed_calls:
#             created = datetime.fromisoformat(call['created_at'])
#             updated = datetime.fromisoformat(call['updated_at'])
#             duration_minutes = (updated - created).total_seconds() / 60
            
#             if duration_minutes > max_reasonable_minutes:
#                 calls_to_fix.append({
#                     'call': call,
#                     'current_duration_minutes': duration_minutes
#                 })
        
#         if not calls_to_fix:
#             print("✅ No calls with unrealistic durations found! All durations look good.")
#             return
        
#         # Display problematic calls
#         print(f"\n{'='*80}")
#         print(f"📋 Found {len(calls_to_fix)} call(s) with unrealistic durations:")
#         print(f"{'='*80}\n")
        
#         for i, item in enumerate(calls_to_fix[:10], 1):  # Show first 10
#             call = item['call']
#             duration = item['current_duration_minutes']
            
#             print(f"{i}. Caller: {call.get('caller_name', 'Unknown')}")
#             print(f"   Phone: {call.get('phone_number', 'N/A')}")
#             print(f"   Call ID: {call['call_sid']}")
#             print(f"   Created: {call['created_at']}")
#             print(f"   Current Duration: {int(duration)} minutes ({int(duration/60)} hours)")
#             print()
        
#         if len(calls_to_fix) > 10:
#             print(f"   ... and {len(calls_to_fix) - 10} more\n")
        
#         print(f"{'='*80}\n")
        
#         # Ask for confirmation
#         print("💡 Fix Strategy:")
#         print("   For each call, set updated_at = created_at + 5 minutes")
#         print("   (Assuming average call duration of 5 minutes)\n")
        
#         confirm = input(f"❓ Fix these {len(calls_to_fix)} call(s)? (yes/no): ")
        
#         if confirm.lower() not in ['yes', 'y']:
#             print("\n❌ Cancelled - No changes made to database")
#             return
        
#         # Fix each call
#         print("\n🔄 Fixing call durations...")
#         fixed_count = 0
        
#         for item in calls_to_fix:
#             call = item['call']
#             created = datetime.fromisoformat(call['created_at'])
            
#             # Set updated_at to 5 minutes after created_at (reasonable duration)
#             new_updated_at = (created + timedelta(minutes=5)).isoformat()
            
#             calls_collection.update_one(
#                 {"call_sid": call['call_sid']},
#                 {"$set": {"updated_at": new_updated_at}}
#             )
#             fixed_count += 1
        
#         print(f"\n✅ Successfully fixed {fixed_count} call(s)")
#         print("🔄 Refresh your Dashboard to see the corrected durations\n")
        
#     except Exception as e:
#         print(f"\n❌ Error occurred: {e}")
#         import traceback
#         traceback.print_exc()
#     finally:
#         if 'client' in locals():
#             client.close()
#             print("🔌 Disconnected from database")

# if __name__ == "__main__":
#     print("\n" + "="*80)
#     print("🔧 FIX CALL DURATIONS TOOL")
#     print("="*80)
#     print("\nThis tool fixes calls showing unrealistic durations (thousands of minutes).")
#     print("It sets a reasonable duration of ~5 minutes for old completed calls.\n")
    
#     # Fix calls with duration > 60 minutes
#     fix_call_durations(max_reasonable_minutes=60)
    
#     print("\n" + "="*80)
#     print("✨ Duration fix process complete!")
#     print("="*80 + "\n")
