from google import genai
from google.genai import types
import json
import time
import fitz

def process_attendance_dynamic(file_path, api_key):
    
    
    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(api_version='v1')
    )
    
    print("--- [BRAIN] Preparing document image... ---")
    try:
        # Open the PDF using fitz
        pdf_document = fitz.open(file_path)
        page = pdf_document[0]  # Get the first page
        
        # Render page to a pixmap (image)
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2)) # Matrix(2,2) ensures high quality
        img_bytes = pix.tobytes("jpeg")
        
        pdf_document.close()
    except Exception as e:
        raise Exception(f"Poppler Error: {e}")

    print("--- [BRAIN] Analyzing with Smart Logic (Blank vs Null)... ---")
    
    # NEW PROMPT LOGIC
    prompt_instructions = """
    Task: Extract student attendance from this sheet into strict JSON.
    
    1. EXTRACT METADATA:
       - annee_scolaire: The school year (e.g., 2024-2025).
       - niveau: The class level (e.g., 1ere annee IISI, 2eme annee MEG, etc.).
       - matiere: The subject name.
       - enseignant: The name of the professor.
       - mois: The month and year (e.g., Mars 2025).
       - nombre_etudiants: Count the total number of students listed in the table.

    2. ATTENDANCE LOGIC (Weeks 1-5):
       - If a column is COMPLETELY EMPTY, set status to null.
       - If a column has ANY mark (P, A, e, etc.), treat blank cells in that column as 'Absent'.
       - Mapping: 'P', 'e', '९', 'PP' = 'Present'. 'A' = 'Absent'.

    3. JSON STRUCTURE:
    {
      "metadata": {
        "annee_scolaire": "",
        "niveau": "",
        "matiere": "",
        "enseignant": "",
        "mois": "",
        "nombre_etudiants": 0
      },
      "attendance": [
        {"id": "1", "Last_name": "Nom", "First_name" : "Prenom","status": ["Present", null, ...]}
      ]
    }
    """

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[
                    prompt_instructions,
                    genai.types.Part.from_bytes(data=img_bytes, mime_type="image/jpeg")
                ]
            )
            
            text = response.text.strip()
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            
            return json.loads(text)
            
        except Exception as e:
            if "429" in str(e):
                print(f"--- [BRAIN] Busy. Sleeping 75s (Attempt {attempt+1}/3)... ---")
                time.sleep(75)
            else:
                raise e
    
    raise Exception("Failed after multiple attempts.")