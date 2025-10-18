import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# ME-CLI API Configuration
BASE_API_URL = os.getenv("BASE_API_URL")
BASE_CIAM_URL = os.getenv("BASE_CIAM_URL")
BASIC_AUTH = os.getenv("BASIC_AUTH")
AX_DEVICE_ID = os.getenv("AX_DEVICE_ID")
AX_FP = os.getenv("AX_FP")
UA = os.getenv("UA")
AES_KEY_ASCII = os.getenv("AES_KEY_ASCII")

# Database Configuration
DATABASE_PATH = os.getenv("DATABASE_PATH", "./data/users.db")

# Validate required environment variables
required_vars = [
    "TELEGRAM_BOT_TOKEN",
    "BASE_API_URL",
    "BASE_CIAM_URL",
    "BASIC_AUTH",
    "AX_DEVICE_ID",
    "AX_FP",
    "UA",
    "AES_KEY_ASCII"
]

missing_vars = [var for var in required_vars if not os.getenv(var)]
if missing_vars:
    raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")