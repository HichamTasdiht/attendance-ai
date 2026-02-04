import os
import json
from dotenv import load_dotenv
from brain.processor import process_attendance_dynamic

# Load environment variables from .env file
load_dotenv()

def main():
    API_KEY = os.getenv("GEMINI_API_KEY")
    if not API_KEY:
        print("--- ERROR: GEMINI_API_KEY not found in .env file! ---")
        return
        
    INPUT_FILE = "attendance_scan.pdf"
    OUTPUT_FILE = "results.json"

    if not os.path.exists(INPUT_FILE):
        print(f"--- ERROR: {INPUT_FILE} not found! ---")
        return

    try:
        results = process_attendance_dynamic(INPUT_FILE, API_KEY)
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=4, ensure_ascii=False)
            
        print("--- [SYSTEM] SUCCESS! ---")
        print(f"File saved: {OUTPUT_FILE}")
        
    except Exception as e:
        print(f"--- [SYSTEM] CRITICAL ERROR: {str(e)} ---")

if __name__ == "__main__":
    main()