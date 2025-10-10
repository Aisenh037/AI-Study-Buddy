import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

# Use the provided URI
DATABASE_URL = "postgresql://postgres:#Supabase$25@db.tkdzmxtedaqgsbkzmmch.supabase.co:5432/postgres"

try:
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id TEXT NOT NULL,
            transcript TEXT,
            notes TEXT,
            created_at TIMESTAMPTZ DEFAULT NOW()
        );
    """)
    conn.commit()
    cur.close()
    conn.close()
    print("Table 'notes' created successfully.")
except Exception as e:
    print(f"Error creating table: {e}")
