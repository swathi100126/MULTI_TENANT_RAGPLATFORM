import os
from dotenv import load_dotenv

# Load environment variables from the root .env file
load_dotenv()

# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Groq configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")