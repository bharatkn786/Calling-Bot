# """
# Cleanup Stale Calls Script
# ===========================
# This script finds and fixes calls that are stuck in active statuses 
# (calling, in-progress, ringing, etc.) but are actually disconnected.

# What it does:
# 1. Connects to your MongoDB database
# 2. Finds calls older than 1 hour that still show as "active" 
# 3. Shows you the list of stale calls
# 4. Marks them as "completed" so they don't clutter your dashboard

# Why you need this:
# - When calls end abruptly (network issues, crashes, errors)
# - When Twilio webhooks fail to update the status
# - When your app restarts before updating the database
# - These calls stay stuck as "calling" or "in-progress" forever

# Run this whenever you see old calls stuck in active status!
# """

# from pymongo import MongoClient
# from datetime import datetime, timedelta
# import os
# from dotenv import load_dotenv

# load_dotenv()

# MONGODB_URL = os.getenv("MONGODB_URL")
# DATABASE_NAME = os.getenv("DATABASE_NAME")

# def cleanup_stale_calls(hours_old=1):
#     """
#     Mark old calls stuck in active status as completed
    
#     Args:
#         hours_old: How many hours old a call must be to be considered stale (default: 1)
#     """
    
#     try:
#         # Connect to MongoDB
#         print("🔌 Connecting to MongoDB...")
#         client = MongoClient(MONGODB_URL)
#         db = client[DATABASE_NAME]
#         calls_collection = db["calls"]
#         print("✅ Connected to database\n")
        
#         # Calculate cutoff time
#         cutoff_time = (datetime.now() - timedelta(hours=hours_old)).isoformat()
        
#         # Statuses that should be considered "active"
#         stale_statuses = ["calling", "in-progress", "ringing", "queued", "initiated"]
        
#         # Find stale calls
#         print(f"🔍 Searching for calls older than {hours_old} hour(s) with active status...")
#         stale_calls = list(calls_collection.find({
#             "status": {"$in": stale_statuses},
#             "created_at": {"$lt": cutoff_time}
#         }))
        
#         if not stale_calls:
#             print("✅ No stale calls found! Your database is clean.")
#             return
        
#         # Display stale calls
#         print(f"\n{'='*80}")
#         print(f"📋 Found {len(stale_calls)} stale call(s):")
#         print(f"{'='*80}\n")
        
#         for i, call in enumerate(stale_calls, 1):
#             created = datetime.fromisoformat(call['created_at'])
#             age_minutes = int((datetime.now() - created).total_seconds() / 60)
            
#             print(f"{i}. Caller: {call.get('caller_name', 'Unknown')}")
#             print(f"   Phone: {call.get('phone_number', 'N/A')}")
#             print(f"   Status: {call['status']}")
#             print(f"   Call ID: {call['call_sid']}")
#             print(f"   Created: {call['created_at']}")
#             print(f"   Age: {age_minutes} minutes ago")
#             print()
        
#         print(f"{'='*80}\n")
        
#         # Ask for confirmation
#         confirm = input(f"❓ Mark these {len(stale_calls)} call(s) as 'completed'? (yes/no): ")
        
#         if confirm.lower() not in ['yes', 'y']:
#             print("\n❌ Cancelled - No changes made to database")
#             return
        
#         # Update all stale calls to completed
#         print("\n🔄 Updating calls...")
#         result = calls_collection.update_many(
#             {
#                 "status": {"$in": stale_statuses},
#                 "created_at": {"$lt": cutoff_time}
#             },
#             {
#                 "$set": {
#                     "status": "completed",
#                     "updated_at": datetime.now().isoformat()
#                 }
#             }
#         )
        
#         print(f"\n✅ Successfully updated {result.modified_count} call(s) to 'completed'")
#         print("🔄 Refresh your Dashboard to see the changes\n")
        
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
#     print("🧹 STALE CALLS CLEANUP TOOL")
#     print("="*80)
#     print("\nThis tool fixes calls stuck in active status that are actually disconnected.")
#     print("It will mark old calls as 'completed' to clean up your dashboard.\n")
    
#     # You can change this value to clean calls older than X hours
#     cleanup_stale_calls(hours_old=1)
    
#     print("\n" + "="*80)
#     print("✨ Cleanup process complete!")
#     print("="*80 + "\n")
