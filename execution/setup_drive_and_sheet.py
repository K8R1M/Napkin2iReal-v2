import pickle
import os
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
import gspread

# Configuration
TOKEN_PATH = '../token.pickle'
ROOT_FOLDER_ID = '1C01PgpOoPRaTN5G2tIMRL9J-SV_AYVyG'

def get_creds():
    if os.path.exists(TOKEN_PATH):
        with open(TOKEN_PATH, 'rb') as token:
            creds = pickle.load(token)
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        return creds
    else:
        raise FileNotFoundError(f"Token not found at {TOKEN_PATH}")

def setup_structure():
    creds = get_creds()
    drive_service = build('drive', 'v3', credentials=creds)
    
    # 1. Create/Check "Napkin2iReal" inside Root
    query = f"name = 'Napkin2iReal' and '{ROOT_FOLDER_ID}' in parents and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
    results = drive_service.files().list(q=query, fields="files(id, name)").execute()
    folders = results.get('files', [])
    
    if folders:
        project_root_id = folders[0]['id']
        print(f"Project Root exists: {project_root_id}")
    else:
        file_metadata = {
            'name': 'Napkin2iReal',
            'parents': [ROOT_FOLDER_ID],
            'mimeType': 'application/vnd.google-apps.folder'
        }
        folder = drive_service.files().create(body=file_metadata, fields='id').execute()
        project_root_id = folder.get('id')
        print(f"Created Project Root: {project_root_id}")

    # 2. Create "Napkin2iReal_Lab_Agentic_Workflow" inside Project Root
    query = f"name = 'Napkin2iReal_Lab_Agentic_Workflow' and '{project_root_id}' in parents and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
    results = drive_service.files().list(q=query, fields="files(id, name)").execute()
    sub_folders = results.get('files', [])
    
    if sub_folders:
        workflow_folder_id = sub_folders[0]['id']
        print(f"Workflow Folder exists: {workflow_folder_id}")
    else:
        file_metadata = {
            'name': 'Napkin2iReal_Lab_Agentic_Workflow',
            'parents': [project_root_id],
            'mimeType': 'application/vnd.google-apps.folder'
        }
        folder = drive_service.files().create(body=file_metadata, fields='id').execute()
        workflow_folder_id = folder.get('id')
        print(f"Created Workflow Folder: {workflow_folder_id}")

    # 3. Create "Napkin2iReal_Lab_Logs" inside Workflow Folder
    query = f"name = 'Napkin2iReal_Lab_Logs' and '{workflow_folder_id}' in parents and mimeType = 'application/vnd.google-apps.spreadsheet' and trashed = false"
    results = drive_service.files().list(q=query, fields="files(id, name)").execute()
    sheets = results.get('files', [])
    
    if sheets:
        sheet_id = sheets[0]['id']
        print(f"Logs Sheet exists: {sheet_id}")
    else:
        file_metadata = {
            'name': 'Napkin2iReal_Lab_Logs',
            'parents': [workflow_folder_id],
            'mimeType': 'application/vnd.google-apps.spreadsheet'
        }
        file = drive_service.files().create(body=file_metadata, fields='id').execute()
        sheet_id = file.get('id')
        print(f"Created Logs Sheet: {sheet_id}")
        
        # Initialize Headers
        gc = gspread.authorize(creds)
        sh = gc.open_by_key(sheet_id)
        wks = sh.get_worksheet(0)
        headers = ["Timestamp", "User ID", "Image Name", "Model Used", "Prompt Tokens", "Candidate Tokens", "Total Tokens", "Title", "Composer", "iReal Link", "Error Message"]
        wks.append_row(headers)
        print("Initialized Headers.")

    print("\n--- IDs FOR .env ---")
    print(f"GOOGLE_DRIVE_FOLDER_ID={workflow_folder_id}")
    print(f"GOOGLE_SHEET_ID={sheet_id}")

if __name__ == "__main__":
    setup_structure()
