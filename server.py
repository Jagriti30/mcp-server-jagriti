import asyncio
import json
import os
from typing import Any, Dict, Optional
from fastapi import FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field
from docs_tool import append_to_doc
from gmail_tool import create_email_draft

app = FastAPI(
    title="Google MCP Server",
    description="MCP-style tool server integrating Google Docs and Gmail with CLI/Env human-in-the-loop approval.",
    version="1.1.0"
)

# Cloud / Railway environment configuration
MCP_AUTO_APPROVE = os.environ.get("MCP_AUTO_APPROVE", "false").lower() == "true"
MCP_API_KEY = os.environ.get("MCP_API_KEY", None)


class AppendDocRequest(BaseModel):
    doc_id: str = Field(..., description="The ID of the Google Document.")
    content: str = Field(..., description="The text content to append to the document.")


class CreateDraftRequest(BaseModel):
    to: str = Field(..., description="Recipient email address.")
    subject: str = Field(..., description="Subject line of the email.")
    body: str = Field(..., description="Body text of the email draft.")


def verify_api_key(x_api_key: Optional[str] = Header(None)):
    """
    Verifies the API key header if MCP_API_KEY is configured in the environment.
    """
    if MCP_API_KEY and x_api_key != MCP_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-API-Key header."
        )


async def request_user_approval(action_name: str, payload: Dict[str, Any]) -> bool:
    """
    Prints the tool execution request and waits for user approval.
    When MCP_AUTO_APPROVE=true is set (e.g. on Railway), it automatically approves.
    """
    print("\n" + "="*60)
    print(f"🛑 [MCP TOOL EXECUTION REQUEST] : {action_name}")
    print("-"*60)
    print("Payload:")
    print(json.dumps(payload, indent=2))
    print("="*60)
    
    if MCP_AUTO_APPROVE:
        print(f"⚡ [AUTO-APPROVED BY ENV]: MCP_AUTO_APPROVE=true is set.")
        return True
    
    # Run input() in a separate thread so we don't block the asyncio event loop
    try:
        user_input = await asyncio.to_thread(input, "Approve? (y/n): ")
        return user_input.strip().lower() in ("y", "yes")
    except EOFError:
        # If running in non-interactive environment without stdin
        print("No interactive stdin detected and MCP_AUTO_APPROVE is false. Rejecting action.")
        return False


@app.post("/append_to_doc", summary="Append text to a Google Doc")
async def handle_append_to_doc(request: AppendDocRequest, x_api_key: Optional[str] = Header(None)):
    """
    MCP tool endpoint to append text to a Google Document.
    Requires human-in-the-loop CLI approval (or MCP_AUTO_APPROVE=true) before execution.
    """
    verify_api_key(x_api_key)
    payload = request.model_dump()
    approved = await request_user_approval("append_to_doc", payload)
    
    if not approved:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Action cancelled by user via CLI approval prompt (or headless environment without auto-approve)."
        )
        
    try:
        # Execute tool synchronously in a thread pool to avoid blocking async server
        result = await asyncio.to_thread(
            append_to_doc,
            doc_id=request.doc_id,
            content=request.content
        )
        if result.get("status") == "error":
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Unknown error in docs tool.")
            )
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to execute append_to_doc: {str(e)}"
        )


@app.post("/create_email_draft", summary="Create a draft in Gmail")
async def handle_create_email_draft(request: CreateDraftRequest, x_api_key: Optional[str] = Header(None)):
    """
    MCP tool endpoint to create an email draft in Gmail.
    Requires human-in-the-loop CLI approval (or MCP_AUTO_APPROVE=true) before execution.
    """
    verify_api_key(x_api_key)
    payload = request.model_dump()
    approved = await request_user_approval("create_email_draft", payload)
    
    if not approved:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Action cancelled by user via CLI approval prompt (or headless environment without auto-approve)."
        )
        
    try:
        # Execute tool synchronously in a thread pool to avoid blocking async server
        result = await asyncio.to_thread(
            create_email_draft,
            to=request.to,
            subject=request.subject,
            body=request.body
        )
        if result.get("status") == "error":
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Unknown error in gmail tool.")
            )
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to execute create_email_draft: {str(e)}"
        )


@app.get("/health", summary="Server health check")
async def health_check():
    return {
        "status": "ok",
        "service": "google-mcp-server",
        "environment": "cloud" if MCP_AUTO_APPROVE else "local",
        "auth_required": MCP_API_KEY is not None
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8088))
    uvicorn.run(app, host="0.0.0.0", port=port)
