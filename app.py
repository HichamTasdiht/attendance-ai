# Flask Web Application for Student Attendance Management

import os
import json
import tempfile
from dotenv import load_dotenv
from flask import Flask, request, jsonify, render_template, send_from_directory
from werkzeug.utils import secure_filename
from brain.processor import process_attendance_dynamic
from brain.excel_handler import find_excel_file, update_attendance

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# API Key from environment
API_KEY = os.getenv("GEMINI_API_KEY")

ALLOWED_EXTENSIONS = {'pdf'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Serve the main web UI."""
    return render_template('index.html')

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle PDF upload and process with AI."""
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF files are allowed"}), 400
    
    try:
        # Save to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
            file.save(tmp.name)
            tmp_path = tmp.name
        
        # Process with AI
        result = process_attendance_dynamic(tmp_path, API_KEY)
        
        # Clean up temp file
        os.unlink(tmp_path)
        
        # Try to find matching Excel file
        niveau = result.get("metadata", {}).get("niveau", "")
        excel_file = find_excel_file(niveau)
        
        response = {
            "success": True,
            "data": result,
            "excel_file": excel_file,
            "excel_detected": excel_file is not None
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/excel-files', methods=['GET'])
def list_excel_files():
    """List all available Excel files."""
    excel_files = [f for f in os.listdir('.') if f.endswith('.xlsx') and not f.startswith('~')]
    return jsonify({"files": excel_files})

@app.route('/api/update-excel', methods=['POST'])
def update_excel():
    """Update Excel file with extracted attendance data."""
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    excel_file = data.get("excel_file")
    extracted_data = data.get("extracted_data")
    
    if not excel_file or not extracted_data:
        return jsonify({"error": "Missing excel_file or extracted_data"}), 400
    
    if not os.path.exists(excel_file):
        return jsonify({"error": f"Excel file not found: {excel_file}"}), 404
    
    result = update_attendance(excel_file, extracted_data)
    
    return jsonify(result)

if __name__ == '__main__':
    print("=" * 50)
    print("Student Attendance Management System")
    print("Open http://localhost:5000 in your browser")
    print("=" * 50)
    app.run(debug=True, port=5000)
