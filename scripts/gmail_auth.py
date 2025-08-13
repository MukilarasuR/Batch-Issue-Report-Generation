# scripts/gmail_auth.py
import os
from google_auth_oauthlib.flow import InstalledAppFlow
import json

SCOPES = ['https://www.googleapis.com/auth/gmail.send']
CREDS_PATH = os.getenv("GMAIL_CREDENTIALS_PATH", "./config/gmail_credentials.json")
TOKEN_PATH = os.getenv("GMAIL_TOKEN_PATH", "./config/token.json")

if __name__ == "__main__":
    if not os.path.exists(CREDS_PATH):
        raise RuntimeError(f"Place Gmail OAuth client json at {CREDS_PATH}")
    flow = InstalledAppFlow.from_client_secrets_file(CREDS_PATH, SCOPES)
    creds = flow.run_local_server(port=0)
    with open(TOKEN_PATH, "w") as f:
        f.write(creds.to_json())
    print("Saved token to", TOKEN_PATH)
