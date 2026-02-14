import os
from supabase import create_client, Client
from dotenv import load_dotenv
import pathlib

# Try loading from various locations
current_dir = pathlib.Path(__file__).parent
project_root = current_dir.parent
parent_root = project_root.parent

# Load from backend/.env, project/.env, or parent/.env
load_dotenv(current_dir / ".env")
load_dotenv(project_root / ".env")
load_dotenv(parent_root / ".env")

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")

if not url or not key:
    raise ValueError("Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY environment variables")

supabase: Client = create_client(url, key)

def get_supabase_client() -> Client:
    return supabase
