"""
Quick script to query the events table from Supabase
"""
from supabase import create_client
import json

SUPABASE_URL = "https://kdsotejbzsztbfnwrhei.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imtkc290ZWpienN6dGJmbndyaGVpIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTk0NzY2NjksImV4cCI6MjA3NTA1MjY2OX0.PH7CKP8TRQMHAHdmNeQHolR_b7HTccpTMtnPkG47mNs"

client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Query events table
print("=== Querying Events Table ===\n")

try:
    # Get table structure by querying with limit
    response = client.table("events").select("*").limit(10).execute()

    print(f"Total records fetched: {len(response.data)}\n")

    if response.data:
        # Show first record to understand structure
        print("=== Sample Event Record ===")
        print(json.dumps(response.data[0], indent=2, default=str))
        print("\n")

        # Show all column names
        print("=== Available Columns ===")
        for key in response.data[0].keys():
            print(f"  - {key}")
        print("\n")

        # Show all records
        print("=== All Events ===")
        for i, event in enumerate(response.data, 1):
            print(f"\n{i}. {event.get('event_name', 'Unnamed Event')}")
            print(f"   Date: {event.get('event_date', 'N/A')}")
            print(f"   Location: {event.get('location', 'N/A')}")
            print(f"   Screened: {event.get('total_screened', 0)}")
    else:
        print("No events found in the table.")

    # Get total count
    count_response = client.table("events").select("*", count="exact").execute()
    print(f"\n=== Total Events in Database: {count_response.count} ===")

except Exception as e:
    print(f"Error querying events table: {e}")
    print(f"Error type: {type(e).__name__}")
