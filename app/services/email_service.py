# app/services/email_service.py
import base64
from email.mime.text import MIMEText
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
import os
import json
from dotenv import load_dotenv

load_dotenv()
GMAIL_TOKEN_PATH = os.getenv("GMAIL_TOKEN_PATH", "./config/token.json")
GMAIL_CREDENTIALS_PATH = os.getenv("GMAIL_CREDENTIALS_PATH", "./config/gmail_credentials.json")
SENDER_EMAIL = os.getenv("SENDER_EMAIL")

SCOPES = ['https://www.googleapis.com/auth/gmail.send']

def load_credentials():
    creds = None
    if os.path.exists(GMAIL_TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(GMAIL_TOKEN_PATH, SCOPES)
    # no auto-refresh here; gmail_auth.py handles first auth. If expired, user will need to re-auth.
    return creds

def build_service():
    creds = load_credentials()
    if not creds or not creds.valid:
        raise RuntimeError("Gmail credentials not found or invalid. Run scripts/gmail_auth.py to create token.json")
    service = build('gmail', 'v1', credentials=creds)
    return service

def create_message(to_email, subject, body_text):
    message = MIMEText(body_text,"plain")     # i changed to ``` "_charset="utf-8" to "plain" ``` part. 
    message['to'] = to_email
    message['from'] = SENDER_EMAIL
    message['subject'] = subject
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    return {'raw': raw}

def send_email(to_email, subject, body_text):
    service = build_service()
    message = create_message(to_email, subject, body_text)
    sent = service.users().messages().send(userId='me', body=message).execute()
    return sent
