import os
from dotenv import load_dotenv

load_dotenv()

GWS_SECRET = os.getenv("GITHUB_WEBHOOK_SECRET")
API_KEY= os.getenv('API_GEMINI')
GITHUB_APP_ID = os.getenv('GITHUB_APP_ID')
GITHUB_PRIVATE_KEY_PATH = os.getenv('GITHUB_PRIVATE_KEY_PATH')