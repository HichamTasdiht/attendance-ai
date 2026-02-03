# Excel Handler Module for Attendance System
# Improved with fuzzy matching for names

import os
import re
import unicodedata
from difflib import SequenceMatcher
from openpyxl import load_workbook

def normalize_text(text):
    """
    Normalize text for matching:
    - Lowercase
    - Remove accents
    - Remove extra spaces
    - Remove punctuation
    """
    if not text:
        return ""
    
    text = str(text).lower().strip()
    
    # Remove accents (é -> e, è -> e, etc.)
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')
    
    # Remove punctuation
    text = re.sub(r'[^\w\s]', '', text)
    
    # Normalize whitespace
    text = ' '.join(text.split())
    
    return text

def extract_surname(full_name):
    """
    Extract the main surname from a professor name.
    "Mr. S. KRIOULLE" -> "krioulle"
    "M. S. KRIOUILE" -> "kriouile"
    "Mme. A. BENGHABRIT" -> "benghabrit"
    """
    name = normalize_text(full_name)
    
    # Remove common titles
    titles = ['mr', 'mme', 'mlle', 'prof', 'dr', 'professeur', 'docteur', 'm']
    words = name.split()
    
    # Filter out titles and single-letter initials
    significant_words = []
    for word in words:
        if word not in titles and len(word) > 1:
            significant_words.append(word)
    
    return significant_words

def similarity_score(str1, str2):
    """
    Calculate similarity between two strings using SequenceMatcher.
    Returns a value between 0 and 1.
    Handles variations like KRIOUILE vs KRIOULE (93% match).
    """
    if not str1 or not str2:
        return 0
    
    s1 = normalize_text(str1)
    s2 = normalize_text(str2)
    
    if s1 == s2:
        return 1.0
    
    # Use SequenceMatcher for proper fuzzy matching
    return SequenceMatcher(None, s1, s2).ratio()

def find_excel_file(niveau, base_dir="."):
    """
    Auto-detect Excel file based on extracted niveau.
    
    niveau examples: "1ere annee IISI", "4eme annee IISRT", "2eme annee MEG"
    Excel file examples: "1ère IISI.xlsx", "4éme IISI-IISRT.xlsx", "2eme IISI.xlsx"
    """
    niveau_norm = normalize_text(niveau)
    
    # Extract year number
    year_match = re.search(r'(\d+)', niveau_norm)
    year_num = year_match.group(1) if year_match else None
    
    # Find filière keywords
    filieres = ["iisi", "iisrt", "meg", "management", "informatique"]
    found_filieres = [f for f in filieres if f in niveau_norm]
    
    # List all Excel files
    try:
        excel_files = [f for f in os.listdir(base_dir) if f.endswith('.xlsx') and not f.startswith('~')]
    except Exception:
        return None
    
    best_match = None
    best_score = 0
    
    for excel_file in excel_files:
        file_norm = normalize_text(excel_file)
        score = 0
        
        # Check year match (high priority)
        if year_num:
            if year_num in file_norm:
                score += 3
            # Also check for written forms
            year_words = {
                '1': ['1ere', '1er', 'premiere', 'premier'],
                '2': ['2eme', '2e', 'deuxieme', 'second'],
                '3': ['3eme', '3e', 'troisieme'],
                '4': ['4eme', '4e', 'quatrieme'],
                '5': ['5eme', '5e', 'cinquieme']
            }
            if year_num in year_words:
                for variant in year_words[year_num]:
                    if variant in file_norm:
                        score += 2
                        break
        
        # Check filière match
        for filiere in found_filieres:
            if filiere in file_norm:
                score += 4
        
        if score > best_score:
            best_score = score
            best_match = excel_file
    
    if best_match and best_score >= 4:
        return os.path.join(base_dir, best_match)
    
    return None

def find_professor_sheet(workbook, professor_name):
    """
    Find the sheet matching the professor name using fuzzy matching.
    Returns (sheet_name, sheet) or (None, None) if not found.
    
    Handles variations like:
    - M. S. KRIOULLE vs Mr. S. KRIOUILE
    - Mme. BENGHABRIT vs Mme A. BENGHABRIT
    """
    # Extract significant words from professor name
    prof_words = extract_surname(professor_name)
    
    if not prof_words:
        return None, None
    
    best_match = None
    best_score = 0
    
    for sheet_name in workbook.sheetnames:
        # Skip summary sheets
        if sheet_name.lower() in ["bilan dabsence", "bilan d'absence", "summary", "resume"]:
            continue
        
        # Extract words from sheet name
        sheet_words = extract_surname(sheet_name)
        
        if not sheet_words:
            continue
        
        # Calculate match score
        score = 0
        for prof_word in prof_words:
            for sheet_word in sheet_words:
                # Exact match
                if prof_word == sheet_word:
                    score += 3
                # High similarity (handles typos)
                elif similarity_score(prof_word, sheet_word) > 0.7:
                    score += 2
                # Partial match (one contains the other)
                elif prof_word in sheet_word or sheet_word in prof_word:
                    score += 1
        
        if score > best_score:
            best_score = score
            best_match = sheet_name
    
    if best_match and best_score >= 1:
        return best_match, workbook[best_match]
    
    return None, None

def find_student_row(sheet, last_name, first_name, start_row=9):
    """
    Find student row with fuzzy name matching.
    Returns row number or None if not found.
    
    Handles:
    - Case differences
    - Accent variations
    - Minor typos
    """
    last_name_norm = normalize_text(last_name)
    first_name_norm = normalize_text(first_name)
    
    best_row = None
    best_score = 0
    
    for row_num in range(start_row, min(sheet.max_row + 1, start_row + 200)):
        cell_b = sheet.cell(row=row_num, column=2).value
        cell_c = sheet.cell(row=row_num, column=3).value
        
        if not cell_b:
            continue
        
        cell_b_norm = normalize_text(cell_b)
        cell_c_norm = normalize_text(cell_c) if cell_c else ""
        
        score = 0
        
        # Check last name
        if cell_b_norm == last_name_norm:
            score += 3
        elif similarity_score(cell_b_norm, last_name_norm) > 0.8:
            score += 2
        elif last_name_norm in cell_b_norm or cell_b_norm in last_name_norm:
            score += 1
        else:
            continue  # Last name must have some match
        
        # Check first name
        if cell_c_norm and first_name_norm:
            if cell_c_norm == first_name_norm:
                score += 2
            elif similarity_score(cell_c_norm, first_name_norm) > 0.7:
                score += 1.5
            elif first_name_norm.split()[0] in cell_c_norm or cell_c_norm.split()[0] in first_name_norm:
                score += 1
        
        if score > best_score:
            best_score = score
            best_row = row_num
    
    # Require minimum confidence
    if best_row and best_score >= 3:
        return best_row
    
    return None

def update_attendance(file_path, extracted_data):
    """
    Update Excel file with extracted attendance data.
    
    Returns dict with:
        - success: bool
        - message: str
        - errors: list of issues requiring manual intervention
        - updated_count: number of students updated
    """
    result = {
        "success": False,
        "message": "",
        "errors": [],
        "updated_count": 0,
        "warnings": []
    }
    
    # Try to open workbook
    try:
        workbook = load_workbook(file_path)
    except PermissionError:
        result["message"] = "Le fichier Excel est ouvert dans une autre application. Veuillez le fermer et réessayer."
        result["errors"].append({
            "type": "file_locked",
            "message": "Fichier Excel verrouillé - fermez Excel et réessayez",
            "requires_manual_intervention": True
        })
        return result
    except Exception as e:
        result["message"] = f"Erreur lors de l'ouverture du fichier Excel: {str(e)}"
        return result
    
    metadata = extracted_data.get("metadata", {})
    attendance = extracted_data.get("attendance", [])
    professor = metadata.get("enseignant", "")
    
    # Find professor sheet with fuzzy matching
    sheet_name, sheet = find_professor_sheet(workbook, professor)
    
    if not sheet:
        # List available sheets for debugging
        available = [s for s in workbook.sheetnames if s.lower() not in ["bilan dabsence", "bilan d'absence"]]
        result["errors"].append({
            "type": "sheet_not_found",
            "message": f"Feuille introuvable pour: {professor}. Feuilles disponibles: {', '.join(available[:5])}",
            "requires_manual_intervention": True
        })
        result["message"] = "Feuille du professeur introuvable"
        return result
    
    # Update each student's attendance
    week_columns = [4, 5, 6, 7, 8]  # Columns D, E, F, G, H for weeks 1-5
    not_found_students = []
    
    for student in attendance:
        last_name = student.get("Last_name", "")
        first_name = student.get("First_name", "")
        statuses = student.get("status", [])
        
        row = find_student_row(sheet, last_name, first_name)
        
        if row is None:
            not_found_students.append(f"{last_name} {first_name}")
            continue
        
        # Update attendance for each week
        for i, status in enumerate(statuses):
            if i < len(week_columns) and status is not None:
                col = week_columns[i]
                value = "P" if status == "Present" else "A"
                sheet.cell(row=row, column=col).value = value
        
        result["updated_count"] += 1
    
    # Add warnings for students not found (but don't block)
    if not_found_students:
        result["warnings"].append({
            "type": "students_not_found",
            "message": f"Étudiants non trouvés ({len(not_found_students)}): {', '.join(not_found_students[:5])}" + 
                      (f" et {len(not_found_students) - 5} autres" if len(not_found_students) > 5 else ""),
            "count": len(not_found_students)
        })
    
    # Save workbook
    try:
        workbook.save(file_path)
        result["success"] = True
        result["message"] = f"Mis à jour {result['updated_count']}/{len(attendance)} étudiants dans '{sheet_name}'"
    except PermissionError:
        result["message"] = "Le fichier Excel est verrouillé. Fermez Excel et réessayez."
        result["errors"].append({
            "type": "file_locked",
            "message": "Impossible de sauvegarder - fichier verrouillé",
            "requires_manual_intervention": True
        })
    except Exception as e:
        result["message"] = f"Erreur de sauvegarde: {str(e)}"
    
    return result
