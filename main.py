import os
import base64
import pickle
import pandas as pd
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from email.mime.base import MIMEBase
from email import encoders

# ================= CONFIG =================
SPREADSHEET_ID = "YOUR_SPREADSHEET_ID"         # e.g. "1Cc-RkBgbpoFj4Hj97CeDzOynYkz1fkOHLqIQfRoZtJE"
RANGE_NAME = "Sheet1"                           # Change if your sheet tab has a different name

SCOPES = [
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/spreadsheets.readonly",
]
# ==========================================


# ================= AUTH =================
def get_services():
    creds = None

    if os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.pickle", "wb") as token:
            pickle.dump(creds, token)

    gmail_service = build("gmail", "v1", credentials=creds)
    sheets_service = build("sheets", "v4", credentials=creds)

    return gmail_service, sheets_service


# ================= CREATE DRAFT =================

def create_gmail_draft(service, subject, body, to_email):

    # ---------- MAKE LINKEDIN CLICKABLE ----------
    # Replace "LinkedIn" text with your actual LinkedIn profile URL
    html_body = body.replace(
        "LinkedIn",
        '<a href="YOUR_LINKEDIN_PROFILE_URL">LinkedIn</a>'
    )

    lines = html_body.split("\n")

    formatted_html = ""
    signature_mode = False

    for line in lines:
        stripped = line.strip()

        if stripped == "":
            continue

        # Change "Yours sincerely" if your sign-off phrase is different
        if stripped.startswith("Yours sincerely"):
            signature_mode = True

        if signature_mode:
            formatted_html += stripped + "<br>"
        else:
            formatted_html += f'<p style="margin: 0 0 12px 0;">{stripped}</p>'

    html_body = f"""
    <html>
      <body style="font-family: Georgia, serif; font-size: 13px; line-height: 1.6;">
        {formatted_html}
      </body>
    </html>
    """

    # ---------- CREATE MAIN MESSAGE ----------
    message = MIMEMultipart("mixed")
    message["to"] = to_email
    message["subject"] = subject

    # Alternative part (plain + html)
    alternative_part = MIMEMultipart("alternative")

    plain_version = (
        body.replace("<b>", "")
            .replace("</b>", "")
            .replace("<u>", "")
            .replace("</u>", "")
            .replace("<i>", "")
            .replace("</i>", "")
    )

    alternative_part.attach(MIMEText(plain_version, "plain"))
    alternative_part.attach(MIMEText(html_body, "html"))

    message.attach(alternative_part)

    # ---------- ATTACH PDF ----------
    # Replace with your actual PDF resume filename
    pdf_filename = "YOUR_NAME.pdf"

    with open(pdf_filename, "rb") as f:
        part = MIMEBase("application", "pdf")
        part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header(
            "Content-Disposition",
            f'attachment; filename="{pdf_filename}"',
        )
        message.attach(part)

    # ---------- ATTACH DOCX ----------
    # Replace with your actual DOCX resume filename
    docx_filename = "YOUR_NAME.docx"

    with open(docx_filename, "rb") as f:
        part = MIMEBase(
            "application",
            "vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
        part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header(
            "Content-Disposition",
            f'attachment; filename="{docx_filename}"',
        )
        message.attach(part)

    # ---------- ENCODE & CREATE DRAFT ----------
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

    draft_body = {"message": {"raw": raw}}

    service.users().drafts().create(
        userId="me",
        body=draft_body
    ).execute()


# ================= READ SHEET =================
def get_sheet_dataframe(sheets_service):
    result = sheets_service.spreadsheets().values().get(
        spreadsheetId=SPREADSHEET_ID,
        range=RANGE_NAME
    ).execute()

    values = result.get("values", [])

    if not values:
        print("No data found in sheet.")
        return None

    df = pd.DataFrame(values[1:], columns=values[0])
    df.columns = df.columns.str.strip()

    # Fix merged firm cells — change "Firm" to match your column header
    df["Firm"] = df["Firm"].replace("", pd.NA).ffill()

    return df


# ================= MAIN =================
def main():
    gmail_service, sheets_service = get_services()

    df = get_sheet_dataframe(sheets_service)

    if df is None:
        return

    print("Creating Gmail drafts...\n")

    for index, row in df.iterrows():

        # ---- MAP THESE TO YOUR OWN SPREADSHEET COLUMN HEADERS ----
        firm_name        = str(row.get("Firm", "")).strip()
        Team_name        = str(row.get("Practice area", "")).strip()
        partner_name     = str(row.get("Partner's name", "")).strip()
        recipient_email  = str(row.get("Partner's mail", "")).strip()
        office_location  = str(row.get("Office", "")).strip()
        email_status     = str(row.get("Email Status", "")).strip().lower()
        gender           = str(row.get("Gender", "")).strip().lower()
        # -----------------------------------------------------------

        if gender == "male":
            greeting = "Dear Sir,"
        elif gender == "female":
            greeting = "Dear Ma'am,"
        else:
            greeting = "Dear Sir/Ma'am,"

        # Only process rows marked "pending" in the Email Status column
        if email_status != "pending":
            continue

        if not recipient_email or recipient_email.upper() == "N/A":
            continue

        # ---- CUSTOMISE YOUR EMAIL SUBJECT ----
        subject = "YOUR EMAIL SUBJECT HERE"
        # --------------------------------------

        # ---- CUSTOMISE YOUR EMAIL BODY ----
        body = f"""
{greeting}

I hope this email finds you well.

Greetings to you and the entire team of {firm_name}.

[Write your email body here. You can use {firm_name}, {Team_name}, {office_location}, and other
variables from your spreadsheet columns anywhere in the body.]

Yours sincerely,
YOUR NAME
YOUR DESIGNATION / YEAR / COURSE
YOUR INSTITUTION
Telephone: YOUR PHONE NUMBER
LinkedIn
"""
        # -----------------------------------

        try:
            create_gmail_draft(gmail_service, subject, body, recipient_email)
            print(f"Draft created for {firm_name} - {partner_name}")

        except Exception as e:
            print(f"Error for {firm_name} - {partner_name}: {e}")

    print("\nAll drafts processed.")


if __name__ == "__main__":
    main()