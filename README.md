<<<<<<< HEAD
Automatically create personalised Gmail drafts from a Google Sheet, triggered via a Telegram bot. Built to run 24/7 on [PythonAnywhere](https://www.pythonanywhere.com/).

---

## What It Does

- Reads recipient data from a Google Sheet you create.
- Generates a personalised email body for each row.
- Creates a Gmail **draft** (not send — you review before sending) with your resume attached as both PDF and DOCX.
- A Telegram bot lets you trigger the automation remotely with `/run`.

---

## File Structure

```
├── main.py              # Core automation logic
├── webbot.py            # Flask app + Telegram webhook handler
├── wsgi.py              # WSGI entry point for PythonAnywhere
├── credentials.json     # Google OAuth credentials (you generate this — never commit it)
├── token.pickle         # Auto-generated after first auth run (never commit this)
├── YOUR_NAME.pdf        # Your resume (PDF)
└── YOUR_NAME.docx       # Your resume (DOCX)
```

---

## Setup Guide

### 1. Clone the Repo

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
```

### 2. Install Dependencies

```bash
pip install flask google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client pandas requests
```

---

### 3. Create Your Google Sheet

Create a Google Sheet with the following columns (you can rename them — just update `main.py` accordingly):

| Firm | Practice area | Partner's name | Partner's mail | Office | Email Status | Gender |
|------|---------------|----------------|----------------|--------|--------------|--------|

- **Firm** — Name of the organisation / firm.
- **Practice area** — Team or department to address.
- **Partner's name** — Recipient's name (used for logging).
- **Partner's mail** — Recipient's email address.
- **Office** — Office location.
- **Email Status** — Set to `pending` for rows you want drafts created for. Any other value (e.g. `done`, `skip`) will be ignored.
- **Gender** — `male` → "Dear Sir,", `female` → "Dear Ma'am,", anything else → "Dear Sir/Ma'am,".

> **Merged cells in the Firm column:** If you merge cells vertically for the same firm name, the script will forward-fill those automatically.

Copy the **Spreadsheet ID** from the URL:
```
https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit
```
Paste it into `main.py` at:
```python
SPREADSHEET_ID = "YOUR_SPREADSHEET_ID"
```

---

### 4. Set Up Google Cloud & Generate `credentials.json`

1. Go to [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project (or use an existing one).
3. Go to **APIs & Services → Library** and enable:
   - **Gmail API**
   - **Google Sheets API**
4. Go to **APIs & Services → OAuth consent screen**:
   - Choose **External**.
   - Fill in the app name and your email.
   - Under **Scopes**, add:
     - `https://www.googleapis.com/auth/gmail.compose`
     - `https://www.googleapis.com/auth/spreadsheets.readonly`
   - Add your Gmail address as a **Test user**.
5. Go to **APIs & Services → Credentials**:
   - Click **Create Credentials → OAuth 2.0 Client ID**.
   - Application type: **Desktop app**.
   - Download the JSON file and rename it to `credentials.json`.
   - Place it in the project root directory.

---

### 5. Generate `token.pickle` (First-Time Auth)

Run the script **locally** (not on PythonAnywhere) for the first time:

```bash
python main.py
```

A browser window will open asking you to log in with Google and grant permissions. After you approve, `token.pickle` will be created automatically. This file stores your OAuth token so you don't need to log in again.

> **Important:** Upload both `credentials.json` and `token.pickle` to your PythonAnywhere directory. Do **not** commit either file to GitHub — add them to `.gitignore`.

---

### 6. Customise `main.py`

Open `main.py` and update the following:

#### a. Spreadsheet ID and sheet name
```python
SPREADSHEET_ID = "YOUR_SPREADSHEET_ID"
RANGE_NAME = "Sheet1"   # Change if your tab is named differently
```

#### b. Column headers (must exactly match your sheet's header row)
```python
firm_name       = str(row.get("Firm", "")).strip()
Team_name       = str(row.get("Practice area", "")).strip()
partner_name    = str(row.get("Partner's name", "")).strip()
recipient_email = str(row.get("Partner's mail", "")).strip()
office_location = str(row.get("Office", "")).strip()
email_status    = str(row.get("Email Status", "")).strip().lower()
gender          = str(row.get("Gender", "")).strip().lower()
```

If your column is named `"Company"` instead of `"Firm"`, change `"Firm"` to `"Company"`, and so on.

#### c. Resume filenames
```python
pdf_filename  = "YOUR_NAME.pdf"
docx_filename = "YOUR_NAME.docx"
```

#### d. Email subject
```python
subject = "YOUR EMAIL SUBJECT HERE"
```

#### e. Email body
Write your email body inside the `body = f"""..."""` block. You can use any variable from your sheet columns:
```python
body = f"""
{greeting}

I hope this email finds you well.

Greetings to the team at {firm_name}.

[Your personalised content here, referencing {Team_name}, {office_location}, etc.]

Yours sincerely,
YOUR NAME
...
LinkedIn
"""
```

#### f. LinkedIn URL
```python
html_body = body.replace(
    "LinkedIn",
    '<a href="YOUR_LINKEDIN_PROFILE_URL">LinkedIn</a>'
)
```

---

### 7. Set Up the Telegram Bot

1. Open Telegram and message [@BotFather](https://t.me/BotFather).
2. Send `/newbot` and follow the prompts to create a bot.
3. Copy the **Bot Token** you receive.
4. Find your **Chat ID**:
   - Message your bot once.
   - Visit: `https://api.telegram.org/botYOUR_BOT_TOKEN/getUpdates`
   - Look for `"chat": {"id": YOUR_CHAT_ID}` in the response.
5. Open `webbot.py` and update:
```python
BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
AUTHORIZED_CHAT_IDS = [YOUR_CHAT_ID]   # Add more IDs separated by commas for multiple users
```

---

### 8. Deploy on PythonAnywhere

1. Sign up at [pythonanywhere.com](https://www.pythonanywhere.com/) and open a **Bash console**.
2. Clone your repo:
   ```bash
   git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   ```
3. Upload `credentials.json`, `token.pickle`, and your resume files (PDF + DOCX) via the **Files** tab.
4. Install dependencies in the console:
   ```bash
   pip install --user flask google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client pandas requests
   ```
5. Go to **Web → Add a new web app**:
   - Choose **Manual configuration**.
   - Choose your Python version (3.10 recommended).
6. Under **WSGI configuration file**, click the link to edit it. Replace all contents with:

```python
import sys

path = '/home/YOUR_PYTHONANYWHERE_USERNAME/YOUR_REPO_NAME'
if path not in sys.path:
    sys.path.append(path)

from webbot import app as application
```

Replace `YOUR_PYTHONANYWHERE_USERNAME` and `YOUR_REPO_NAME` with your actual values.

7. Click **Reload** on the Web tab. Your app is now live at:
   ```
   https://YOUR_PYTHONANYWHERE_USERNAME.pythonanywhere.com
   ```

---

### 9. Register the Telegram Webhook

Run this URL in your browser (or use curl), replacing the placeholders:

```
https://api.telegram.org/botYOUR_BOT_TOKEN/setWebhook?url=https://YOUR_PYTHONANYWHERE_USERNAME.pythonanywhere.com/telegram
```

You should get: `{"ok":true,"result":true,"description":"Webhook was set"}`

---

### 10. Run the Automation

1. Open Telegram and send `/run` to your bot.
2. The bot will reply `🚀 Automation started`, run `main.py`, and reply `✅ Automation finished`.
3. Check your Gmail **Drafts** folder — one draft per `pending` row will be waiting for your review.

---

## `.gitignore`

Add this to your `.gitignore` to avoid committing sensitive files:

```
credentials.json
token.pickle
*.pdf
*.docx
```

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `credentials.json not found` | Make sure the file is in the project root directory. |
| `token.pickle` not working on PythonAnywhere | Regenerate it locally and re-upload. |
| Webhook not receiving messages | Double-check the webhook URL is correct and the web app is running. |
| Column data missing | Ensure column headers in `main.py` exactly match your sheet headers (case-sensitive). |
| Drafts not created | Check that the **Email Status** column says `pending` (lowercase) and the email address is not `N/A`. |

---

## License

MIT
=======
# EmailAuto
>>>>>>> b3e22994edbb4d50655e3388b1db5275616ea434
