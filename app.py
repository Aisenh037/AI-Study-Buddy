import os
import sys
from dotenv import load_dotenv

load_dotenv()

# Validate required environment variables
required_env_vars = ["SUPABASE_URL", "SUPABASE_ANON_KEY", "GOOGLE_API_KEY"]
missing_vars = [var for var in required_env_vars if not os.getenv(var)]
if missing_vars:
    print(f"Error: Missing required environment variables: {', '.join(missing_vars)}")
    print("Please set them in your .env file or environment.")
    sys.exit(1)

from core.ui import run_streamlit

if __name__ == "__main__":
    run_streamlit()

