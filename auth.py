import json
import os
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

# Scopes required for Google Docs and Gmail integration
SCOPES = [
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/gmail.compose",
]

# Resolve paths relative to this script's directory
BASE_DIR = Path(__file__).parent.resolve()
CREDENTIALS_PATH = BASE_DIR / "credentials.json"
TOKEN_PATH = BASE_DIR / "token.json"


def get_credentials() -> Credentials:
    """
    Retrieves Google OAuth 2.0 credentials.
    
    Supports stateless cloud execution (Railway) by first checking for the
    'GOOGLE_TOKEN_JSON' environment variable. If not found, it falls back to
    loading from token.json or initiating the OAuth 2.0 InstalledAppFlow using
    credentials.json or 'GOOGLE_CREDENTIALS_JSON' env var.
    """
    creds = None
    
    # 1. Try loading from Railway / Cloud Environment Variable
    token_json_env = os.environ.get("GOOGLE_TOKEN_JSON")
    if token_json_env:
        try:
            token_data = json.loads(token_json_env)
            creds = Credentials.from_authorized_user_info(token_data, SCOPES)
        except Exception as e:
            print(f"Error parsing GOOGLE_TOKEN_JSON from env: {e}")
            
    # 2. Fallback: If token.json exists on disk, load it directly
    if not creds and TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
        
    # 3. If there are no valid credentials available, refresh or log in
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Failed to refresh token: {e}. Initiating new login flow...")
                creds = None
                
        if not creds:
            # Check if we have credentials.json in env var or on disk
            creds_env = os.environ.get("GOOGLE_CREDENTIALS_JSON")
            if creds_env and not CREDENTIALS_PATH.exists():
                try:
                    with open(CREDENTIALS_PATH, "w", encoding="utf-8") as f:
                        f.write(creds_env)
                except Exception as e:
                    print(f"Could not write GOOGLE_CREDENTIALS_JSON to disk: {e}")
                    
            if not CREDENTIALS_PATH.exists():
                raise FileNotFoundError(
                    f"OAuth client secrets file not found at '{CREDENTIALS_PATH}' and "
                    "GOOGLE_CREDENTIALS_JSON env var is not set. Please provide credentials."
                )
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_PATH), SCOPES
            )
            creds = flow.run_local_server(port=0)
            
        # Save the token to token.json for future local executions if possible
        try:
            with open(TOKEN_PATH, "w", encoding="utf-8") as token_file:
                token_file.write(creds.to_json())
        except Exception as e:
            print(f"Note: Could not write token.json to disk (read-only filesystem?): {e}")
            
    return creds


if __name__ == "__main__":
    try:
        print("Testing Google OAuth flow...")
        credentials = get_credentials()
        print("Authentication successful! Token saved or verified.")
    except Exception as err:
        print(f"Authentication error: {err}")
