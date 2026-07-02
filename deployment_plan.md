# Railway Deployment Plan: Google Docs & Gmail MCP Server

This deployment plan provides an end-to-end guide for deploying your **Google Docs & Gmail MCP Server** to **Railway** (`railway.app`). 

Because cloud containers run headlessly without a web browser or an interactive terminal stdin, our codebase has been optimized to run statelessly using Railway Environment Variables and configuration files.

---

## 🏗️ Architectural Overview & Adaptations

When running locally, your MCP server relies on desktop web browser prompts for OAuth login and terminal stdin input (`input("Approve? (y/n): ")`) for human-in-the-loop tool execution. In a Railway cloud container, those mechanisms are adapted as follows:

1. **Stateless OAuth (`GOOGLE_TOKEN_JSON`)**: Instead of opening a browser on Railway, `auth.py` reads your pre-authorized tokens directly from the `GOOGLE_TOKEN_JSON` environment variable.
2. **Headless Auto-Approval (`MCP_AUTO_APPROVE`)**: To prevent container `EOFError` crashes when prompting stdin, `server.py` checks `MCP_AUTO_APPROVE=true`, automatically approving authorized requests in cloud production.
3. **API Key Security (`MCP_API_KEY`)**: Because public Railway URLs can be accessed by anyone, all tool endpoints require an `X-API-Key` security header when configured.
4. **Dynamic Port Binding (`PORT`, `Procfile` & `railway.toml`)**: Uvicorn dynamically binds to Railway's assigned `$PORT` environment variable via `railway.toml` and `Procfile`.

---

## 📋 Pre-Deployment Checklist (Files Ready in Folder)

Ensure the following files exist inside `google-mcp-server/`:
- [x] **`railway.toml`**: Explicitly configures Railway's Nixpacks builder and sets startCommand to `uvicorn server:app --host 0.0.0.0 --port $PORT`.
- [x] **`Procfile`**: Fallback configuration containing `web: uvicorn server:app --host 0.0.0.0 --port $PORT`.
- [x] **`.python-version`** & **`runtime.txt`**: Specifies Python 3.11 for reliable cloud buildpacks.
- [x] **`requirements.txt`**: Contains all required Python packages (`fastapi`, `uvicorn`, `pydantic`, `google-auth`, `google-auth-oauthlib`, and `google-api-python-client`).
- [x] **`.gitignore`**: Contains `credentials.json` and `token.json` so sensitive secrets are NEVER committed to Git.
- [x] **`token.json`**: Pre-generated locally by running `python auth.py` and authorizing in your browser.

---

## ⚙️ Railway Environment Variables Reference

When setting up your project on Railway, configure the following variables under the **Variables** tab:

| Variable Name | Required? | Value Description & Instructions |
| :--- | :--- | :--- |
| `GOOGLE_TOKEN_JSON` | **Yes** | Open your local `token.json` file in a text editor, copy the **entire JSON string**, and paste it here. |
| `GOOGLE_CREDENTIALS_JSON` | **Yes** | Open your local `credentials.json` file, copy the entire JSON string, and paste it here. |
| `MCP_AUTO_APPROVE` | **Yes** | Set to **`true`**. This enables headless execution without terminal stdin prompts. |
| `MCP_API_KEY` | Recommended | Set to a strong random secret (e.g. `mcp-secret-key-998877`) to protect your endpoints. |

---

## 🚀 Step-by-Step Deployment Guide

### Step 1: Push Project to GitHub
1. Open your terminal inside the project directory:
   ```bash
   cd "d:/mcp server/google-mcp-server"
   ```
2. Initialize Git, stage all files (confirming `.gitignore` excludes secrets), and commit:
   ```bash
   git init
   git add .
   git commit -m "Ready for Railway deployment with railway.toml"
   ```
3. Create a new repository on [GitHub](https://github.com/) and push your branch:
   ```bash
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/google-mcp-server.git
   git push -u origin main
   ```

### Step 2: Create Project on Railway
1. Log into [Railway.app](https://railway.app/) and click **+ New Project**.
2. Select **Deploy from GitHub repo** and select your `google-mcp-server` repository.
3. Railway will automatically detect `railway.toml` and Nixpacks, and begin an initial build.

### Step 3: Configure Variables & Secrets
1. Click on your newly deployed service card in the Railway dashboard.
2. Navigate to the **Variables** tab.
3. Add `GOOGLE_TOKEN_JSON`, `GOOGLE_CREDENTIALS_JSON`, `MCP_AUTO_APPROVE`, and `MCP_API_KEY` as documented in the table above.
4. Railway will automatically trigger a redeploy with the new environment variables.

### Step 4: Generate a Public Domain
1. In your Railway service dashboard, navigate to the **Settings** tab.
2. Scroll down to **Networking** and click **Generate Domain** (e.g., `google-mcp-server-production.up.railway.app`).
3. Your MCP server is now live and accessible across the internet!

---

## 🧪 Testing Your Live Cloud MCP Server

Once deployed, verify your server's functionality using `curl` or Postman against your new Railway domain:

### 1. Server Health & Environment Check
```bash
curl -X GET https://YOUR-APP-NAME.up.railway.app/health
```
**Expected Response:**
```json
{
  "status": "ok",
  "service": "google-mcp-server",
  "environment": "cloud",
  "auth_required": true
}
```

### 2. Test Append to Google Doc (Protected by API Key)
```bash
curl -X POST https://YOUR-APP-NAME.up.railway.app/append_to_doc \
  -H "Content-Type: application/json" \
  -H "X-API-Key: YOUR_SECRET_API_KEY" \
  -d '{
    "doc_id": "YOUR_GOOGLE_DOC_ID_HERE",
    "content": "\nSuccessfully appended from Railway Cloud Container!"
  }'
```

### 3. Test Create Gmail Draft (Protected by API Key)
```bash
curl -X POST https://YOUR-APP-NAME.up.railway.app/create_email_draft \
  -H "Content-Type: application/json" \
  -H "X-API-Key: YOUR_SECRET_API_KEY" \
  -d '{
    "to": "recipient@example.com",
    "subject": "Railway Cloud MCP Test",
    "body": "Hello! This email draft was generated via an MCP tool deployed on Railway."
  }'
```

---

## 🔐 Maintenance & Token Renewal

Google OAuth refresh tokens for external desktop apps can occasionally expire or be revoked if unused for 6 months. If authentication ever fails in cloud production:
1. Run `python auth.py` locally on your machine to re-login and generate a fresh `token.json`.
2. Copy the new contents of `token.json` and update the `GOOGLE_TOKEN_JSON` variable in your Railway dashboard.
