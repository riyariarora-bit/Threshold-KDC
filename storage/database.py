# import os
# from dotenv import load_dotenv
# from supabase import create_client, Client

# # Load environment variables from .env file
# load_dotenv()

# SUPABASE_URL = os.getenv("SUPABASE_URL")
# SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# if not SUPABASE_URL or not SUPABASE_KEY:
#     raise ValueError("Missing SUPABASE_URL or SUPABASE_KEY in .env file")

# # Initialize the global Supabase client
# supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# def get_supabase() -> Client:
#     """Returns the initialized Supabase client."""
#     return supabase
# print("Loaded URL:", repr(SUPABASE_URL))
# print("Contains /rest/v1:", "/rest/v1" in SUPABASE_URL)
import os
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client, Client

# Locate the .env file in the main KDC project folder
ENV_PATH = Path(__file__).resolve().parents[1] / ".env"

print("Loading .env from:", ENV_PATH)
print("File exists:", ENV_PATH.exists())

# Explicitly load this file and override existing environment variables
load_dotenv(dotenv_path=ENV_PATH, override=True)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Missing Supabase credentials")

# print("Loaded URL:", repr(SUPABASE_URL))
# print("Contains /rest/v1:", "/rest/v1" in SUPABASE_URL)

supabase: Client = create_client(
    SUPABASE_URL.strip().rstrip("/"),
    SUPABASE_KEY.strip()
)

def get_supabase() -> Client:
    return supabase