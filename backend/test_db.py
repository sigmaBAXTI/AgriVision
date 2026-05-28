import psycopg2
import os
from dotenv import load_dotenv

load_dotenv("backend/.env")

url = os.getenv("DATABASE_URL")
if not url:
    print("DATABASE_URL is still None. Checking file existence...")
    print(f"File exists: {os.path.exists('backend/.env')}")
print(f"Testing connection to: {url}")

try:
    conn = psycopg2.connect(url)
    print("Successfully connected!")
    conn.close()
except Exception as e:
    print(f"Connection failed: {e}")
