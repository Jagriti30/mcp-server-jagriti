# Google MCP Server (Docs & Gmail)

A Model Context Protocol (MCP) style tool server built with **FastAPI** and **Python** that provides integrated capabilities for **Google Docs** and **Gmail**. 

To ensure safety and human-in-the-loop control, all tool actions trigger an **interactive CLI approval prompt** in the terminal running the server before executing any mutations against Google Workspace.

---

## 📁 Project Structure

```
google-mcp-server/
├── server.py          → FastAPI application with MCP tool endpoints and CLI approval
├── auth.py            → Google OAuth 2.0 authentication and token management
├── docs_tool.py       → Google Docs tool implementation (append content to docs)
├── gmail_tool.py      → Gmail tool implementation (create email drafts)
├── requirements.txt   → Python package dependencies
├── README.md          → Setup, installation, and usage guide
├── credentials.json   → (NOT committed — downloaded from Google Cloud Console)
└── token.json         → (NOT committed — auto-generated after first OAuth login)
```

---

## 🚀 Prerequisites & Google Cloud Setup

Before running the server, you must set up OAuth credentials in Google Cloud:

1. **Create a Google Cloud Project**: Go to the [Google Cloud Console](https://console.cloud.google.com/) and create a new project.
2. **Enable APIs**: Navigate to **APIs & Services > Library** and enable:
   - **Google Docs API**
   - **Gmail API**
3. **Configure OAuth Consent Screen**:
   - Set User Type to **External** (or Internal for Google Workspace domains).
   - Add the following OAuth scopes:
     - `https://www.googleapis.com/auth/documents`
     - `https://www.googleapis.com/auth/gmail.compose`
   - Add your test Google account under **Test Users**.
4. **Create OAuth Client ID**:
   - Go to **APIs & Services > Credentials > Create Credentials > OAuth client ID**.
   - Application type: **Desktop app**.
   - Click **Create** and download the JSON file.
   - Rename the downloaded file to `credentials.json` and place it inside this `google-mcp-server/` directory.

---

## 📦 Installation

1. Make sure you have Python 3.9+ installed.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

---

## 🖥️ Running the Server

Start the FastAPI server using `uvicorn` or directly via Python:

```bash
# Run directly
python server.py

# Or via uvicorn
uvicorn server:app --host 0.0.0.0 --port 8088 --reload
```

When you first execute a tool endpoint requiring authentication, a browser window will open automatically asking you to log into your Google account and grant permissions. Upon completion, a `token.json` file will be generated in the directory to store your tokens for future offline reuse.

---

## 🛑 Interactive CLI Approval Flow

Whenever an external client or AI agent makes a POST request to execute a tool, the FastAPI server will pause execution and display a warning block in your terminal:

```
============================================================
🛑 [MCP TOOL EXECUTION REQUEST] : append_to_doc
------------------------------------------------------------
Payload:
{
  "doc_id": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms",
  "content": "Hello from MCP Server!\n"
}
============================================================
Approve? (y/n): 
```

- Type **`y`** (or `yes`) and press Enter to approve and execute the tool against Google's API.
- Type **`n`** (or `no`) to reject the request. The endpoint will immediately return an `HTTP 403 Forbidden` response to the caller: `"Action cancelled by user via CLI approval prompt."`

---

## 🔌 API Usage Examples

### 1. Health Check
```bash
curl -X GET http://localhost:8088/health
```

### 2. Append Text to a Google Doc
Appends text to the end of an existing Google Document.

```bash
curl -X POST http://localhost:8088/append_to_doc \
  -H "Content-Type: application/json" \
  -d '{
    "doc_id": "YOUR_DOCUMENT_ID_HERE",
    "content": "\nNew paragraph appended via MCP tool!"
  }'
```

### 3. Create a Gmail Draft
Creates a new draft message in your Gmail account.

```bash
curl -X POST http://localhost:8000/create_email_draft \
  -H "Content-Type: application/json" \
  -d '{
    "to": "recipient@example.com",
    "subject": "Project Update Draft",
    "body": "Hi there,\n\nHere is the latest draft created via the Gmail MCP tool.\n\nBest,\nAntigravity"
  }'
```
