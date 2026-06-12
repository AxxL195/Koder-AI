import os
from dotenv import load_dotenv

load_dotenv()

GWS_SECRET = os.getenv("GITHUB_WEBHOOK_SECRET")
API_KEY= os.getenv('API_GEMINI')