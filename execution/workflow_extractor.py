import os
import time
import json
import vertexai
from vertexai.generative_models import GenerativeModel, Part
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration (Relative to root Napkin2iReal-App folder)
CLIENT_SECRETS_FILE = "client_secrets.json"
SCOPES = [
    'https://www.googleapis.com/auth/cloud-platform',
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]
TOKEN_FILE = "token.pickle"

class GridExtractor:
    """
    Workflow A: The Extractor.
    Extracts structured music grid data from an image using Gemini 2.5 Flash models on Vertex AI.
    """

    def __init__(self):
        self.project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
        
        # Fallback to parsing client_secrets.json
        if not self.project_id and os.path.exists(CLIENT_SECRETS_FILE):
             with open(CLIENT_SECRETS_FILE, 'r') as f:
                 data = json.load(f)
                 key = list(data.keys())[0]
                 self.project_id = data[key].get('project_id')
                 
        self.location = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
        self.creds = self._authenticate()
        
        vertexai.init(project=self.project_id, location=self.location, credentials=self.creds)
        
        # Model (using only gemini-2.5-flash for consistency)
        self.model_flash_2_5 = GenerativeModel("gemini-2.5-flash")

    def _authenticate(self):
        import pickle
        creds = None
        
        # 1. Try token.json (Modern)
        if os.path.exists("token.json"):
            try:
                # Load WITHOUT explicit scopes to avoid mismatch
                creds = Credentials.from_authorized_user_file("token.json")
                if creds and creds.valid:
                    return creds
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                    return creds
            except Exception as e:
                print(f"Error loading token.json: {e}")
                creds = None # Reset to force fallback

        # 2. Try token.pickle (Legacy)
        if os.path.exists(TOKEN_FILE):
            with open(TOKEN_FILE, 'rb') as token:
                creds = pickle.load(token)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_FILE, SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save to pickle for consistency if needed, or just rely on json next time?
            # Let's save to pickle as fallback
            with open(TOKEN_FILE, 'wb') as token:
                pickle.dump(creds, token)
        return creds

    def extract_grid(self, image_path: str) -> Dict[str, Any]:
        """
        Extracts grid data using gemini-2.5-flash only (for consistency).
        """
        print(f"--- Starting Extraction for {image_path} ---")
        print("Using gemini-2.5-flash...")
        
        try:
            return self._call_gemini(self.model_flash_2_5, image_path, "gemini-2.5-flash")
        except Exception as e:
            print(f"Extraction failed: {e}")
            return {"error": str(e), "status": "failed"}

    def _call_gemini(self, model, image_path: str, model_name: str) -> Dict[str, Any]:
        with open(image_path, "rb") as f:
            image_bytes = f.read()
            
        image_part = Part.from_data(data=image_bytes, mime_type="image/jpeg") # Adjust mime-type as needed
        
        # Load prompt from external JSON file
        prompt_file = os.path.join(os.path.dirname(__file__), "extraction_prompt.json")
        with open(prompt_file, "r", encoding="utf-8") as f:
            prompt_data = json.load(f)
            prompt = prompt_data["prompt"]


        response = model.generate_content(
            [image_part, prompt],
            generation_config={"response_mime_type": "application/json", "temperature": 0}
        )
        
        try:
            data = json.loads(response.text)
            
            # Metadata & Token Logging
            usage = response.usage_metadata
            data["metadata"] = {
                "model_used": model_name,
                "timestamp": time.time(),
                "usage": {
                    "prompt_tokens": usage.prompt_token_count,
                    "candidate_tokens": usage.candidates_token_count,
                    "total_tokens": usage.total_token_count
                }
            }
            return data
        except json.JSONDecodeError:
            raise ValueError(f"Failed to parse JSON from {model_name} response")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python workflow_extractor.py <image_path>")
    else:
        extractor = GridExtractor()
        result = extractor.extract_grid(sys.argv[1])
        print(json.dumps(result, indent=2))
