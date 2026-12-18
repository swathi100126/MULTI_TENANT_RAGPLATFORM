import os
from dotenv import load_dotenv

# Load environment variables from the root .env file
load_dotenv()

# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY")

# Groq configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
WOODNEST_ORGANIZATION_ID = os.getenv("WOODNEST_ORGANIZATION_ID")
WOODNEST_CHATBOT_ID = os.getenv("WOODNEST_CHATBOT_ID")