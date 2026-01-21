# sheets_utils.py
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from decouple import config
from datetime import datetime
from asgiref.sync import sync_to_async

SERVICE_ACCOUNT_FILE = config("SERVICE_ACCOUNT_FILE")
SPREADSHEET_ID = config("SPREADSHEET_ID")
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]




def write_user_and_answers_sync(
    chat_id, full_name, age, region, phone,
    telegram_username, direction, user_answers
):
    creds = Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=SCOPES
    )

    service = build("sheets", "v4", credentials=creds)

    qa_str = " | ".join(
        f"{qa['question']} - {qa['answer']}" for qa in user_answers
    ) if user_answers else ""

    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    row = [[
        full_name,
        age,
        region,
        phone,
        telegram_username,
        direction,
        chat_id,
        now_str,
        qa_str
    ]]

    service.spreadsheets().values().append(
        spreadsheetId=SPREADSHEET_ID,
        range="Лист1!A1",
        valueInputOption="RAW",
        insertDataOption="INSERT_ROWS",
        body={"values": row}
    ).execute()


write_user_and_answers_bg = sync_to_async(
    write_user_and_answers_sync,
    thread_sensitive=True
)
