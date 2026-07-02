from typing import Any, Dict
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from auth import get_credentials


def append_to_doc(doc_id: str, content: str) -> Dict[str, Any]:
    """
    Appends text content to the end of a Google Doc.
    
    Args:
        doc_id: The document ID (found in the Google Doc URL).
        content: The text string to append.
        
    Returns:
        A dictionary containing the API response from the batchUpdate call.
    """
    creds = get_credentials()
    service = build("docs", "v1", credentials=creds)
    
    try:
        # Retrieve document structure to find the valid insertion index
        doc = service.documents().get(documentId=doc_id).execute()
        body_content = doc.get("body", {}).get("content", [])
        
        # Every Google Doc has a trailing newline at the end that cannot be modified.
        # Thus, valid insertion index at the end of the document is (endIndex - 1)
        # of the last structural element.
        if body_content:
            last_element = body_content[-1]
            end_index = last_element.get("endIndex", 1) - 1
        else:
            end_index = 1
            
        if end_index < 1:
            end_index = 1
            
        requests = [
            {
                "insertText": {
                    "location": {
                        "index": end_index
                    },
                    "text": content
                }
            }
        ]
        
        result = service.documents().batchUpdate(
            documentId=doc_id,
            body={"requests": requests}
        ).execute()
        
        return {
            "status": "success",
            "documentId": doc_id,
            "insertedText": content,
            "insertionIndex": end_index,
            "apiResponse": result
        }
        
    except HttpError as error:
        return {
            "status": "error",
            "documentId": doc_id,
            "error": f"An HTTP error occurred: {error}"
        }
    except Exception as e:
        return {
            "status": "error",
            "documentId": doc_id,
            "error": str(e)
        }
