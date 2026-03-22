import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")

if not BOT_TOKEN:
    raise ValueError("Missing BOT_TOKEN in environment")
if not ADMIN_CHAT_ID:
    raise ValueError("Missing ADMIN_CHAT_ID in environment")
