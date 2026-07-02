import base64
from email.message import EmailMessage
from typing import Any, Dict
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from auth import get_credentials


def create_email_draft(to: str, subject: str, body: str) -> Dict[str, Any]:
    """
    Creates an email draft in Gmail.
    
    Args:
        to: Recipient email address.
        subject: Email subject line.
        body: Plain text email body.
        
    Returns:
        A dictionary containing the draft ID and API response details.
    """
    creds = get_credentials()
    service = build("gmail", "v1", credentials=creds)
    
    try:
        message = EmailMessage()
        message.set_content(body)
        message["To"] = to
        message["Subject"] = subject
        
        # Encode message in base64url format as required by Gmail API
        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        
        create_message_body = {
            "message": {
                "raw": encoded_message
            }
        }
        
        draft = service.users().drafts().create(
            userId="me",
            body=create_message_body
        ).execute()
        
        return {
            "status": "success",
            "draftId": draft.get("id"),
            "messageId": draft.get("message", {}).get("id"),
            "to": to,
            "subject": subject,
            "apiResponse": draft
        }
        
    except HttpError as error:
        return {
            "status": "error",
            "to": to,
            "error": f"An HTTP error occurred: {error}"
        }
    except Exception as e:
        return {
            "status": "error",
            "to": to,
            "error": str(e)
        }
