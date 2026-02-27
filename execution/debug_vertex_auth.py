import os
import json
import vertexai
from vertexai.generative_models import GenerativeModel
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

# Configuration
CLIENT_SECRETS_FILE = "../client_secrets.json" # Adjust path relative to where script runs
SCOPES = ['https://www.googleapis.com/auth/cloud-platform']
TOKEN_FILE = "../token.json" # Save token here so we don't re-auth every time

def authenticate():
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                CLIENT_SECRETS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save the credentials for the next run
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
            
    return creds

def test_vertex_connection(model_name="gemini-2.5-flash"):
    try:
        print("1. Authenticating...")
        creds = authenticate()
        
        # We need to extract Project ID from the credentials or client_secrets if possible,
        # or rely on environment variable. 
        # For OAuth flow, project ID is usually in the client_secrets or associated with the project.
        # Let's try to load the client_secrets to get the project_id if configured there,
        # otherwise we might need the user to set GOOGLE_CLOUD_PROJECT in .env.
        
        # Often simpler: just set it in .env
        project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
        
        if not project_id:
             # Try to parse it from client_secrets.json "project_id" field if it exists
             with open(CLIENT_SECRETS_FILE, 'r') as f:
                 data = json.load(f)
                 # It's usually nested under installed or web
                 key = list(data.keys())[0]
                 project_id = data[key].get('project_id')
        
        print(f"2. Initializing Vertex AI for project: {project_id}...")
        vertexai.init(project=project_id, location="us-central1", credentials=creds)
        
        print(f"3. Loading Models ({model_name})...")
        model_flash_2_5 = GenerativeModel("gemini-2.5-flash")
        model_flash_2_5_lite = GenerativeModel("gemini-2.5-flash-lite")
        
        # Test current selection
        current_model = model_flash_2_5 if model_name == "gemini-2.5-flash" else model_flash_2_5_lite
        
        print(f"4. Generating Content with {model_name}...")
        response = current_model.generate_content("Hello! Are you working?")
        
        print("\n--- RESPONSE ---")
        print(response.text)
        print("----------------")
        
        # Token Logging
        if response.usage_metadata:
            print(f"Prompt Tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Candidate Tokens: {response.usage_metadata.candidates_token_count}")
            print(f"Total Tokens: {response.usage_metadata.total_token_count}")
            
        print(f"SUCCESS: Vertex AI is connected and working with {model_name}.")
        
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    import sys
    model_to_test = "gemini-2.5-flash"
    if len(sys.argv) > 1:
        model_to_test = sys.argv[1]
    
    test_vertex_connection(model_to_test)
