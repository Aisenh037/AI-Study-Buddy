import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_ANON_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("Supabase credentials not found in .env")
    exit(1)

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# Create the notes table
try:
    # Note: This is a simple way, but in production, use migrations
    # For now, assume the table is created manually or via dashboard
    # But to create via API, Supabase doesn't allow creating tables via client SDK
    # So, this script is for reference; create table manually in Supabase dashboard

    print("Please create the 'notes' table in Supabase dashboard with columns:")
    print("- id (uuid, primary key, default gen_random_uuid())")
    print("- user_id (text)")
    print("- transcript (text)")
    print("- notes (text)")
    print("- created_at (timestamptz, default now())")

    # Test connection
    resp = supabase.table("notes").select("*").limit(1).execute()
    print("Table exists and accessible.")
except Exception as e:
    print(f"Error: {e}")
    print("Table may not exist. Please create it in Supabase dashboard.")
