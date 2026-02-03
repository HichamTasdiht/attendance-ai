# 📋 AttendanceAI

**Système Intelligent de Gestion des Présences** - An AI-powered student attendance management system for universities.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)
![Gemini](https://img.shields.io/badge/Gemini-2.5--Flash-orange.svg)

## ✨ Features

- **📤 PDF Upload** - Drag-and-drop scanned attendance sheets
- **🤖 AI Extraction** - Gemini 2.5 Flash extracts student names and attendance
- **📊 Smart Matching** - Fuzzy matching handles typos and name variations
- **📁 Auto-Detection** - Automatically finds the correct Excel file based on class level
- **💾 Excel Update** - Updates attendance records with P/A values

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/yourusername/attendance-ai.git
cd attendance-ai
pip install -r requirements.txt
```

### 2. Configure API Key

```bash
cp .env.example .env
```

Edit `.env` and add your Gemini API key:
```
GEMINI_API_KEY=your_api_key_here
```

Get a free key from [Google AI Studio](https://aistudio.google.com/apikey)

### 3. Run

```bash
python app.py
```

Open http://localhost:5000 in your browser.

## 📁 Project Structure

```
attendance-ai/
├── app.py                 # Flask web server
├── main.py                # CLI entry point
├── brain/
│   ├── processor.py       # Gemini AI processing
│   └── excel_handler.py   # Excel operations with fuzzy matching
├── templates/
│   └── index.html         # Web UI
├── static/
│   ├── style.css          # Dark glassmorphism theme
│   └── app.js             # Frontend logic
└── *.xlsx                 # Excel database files
```

## 🎯 How It Works

1. **Upload** a scanned PDF attendance sheet
2. **AI extracts** metadata (class, subject, professor, month) and student attendance
3. **Auto-detects** the matching Excel file based on class level
4. **Updates** the Excel file with attendance data (P = Present, A = Absent)

## 📝 Excel File Format

Each Excel file should have:
- **Summary sheet** (`Bilan dabsence`) - Overview
- **Professor sheets** (e.g., `Mr. S. KRIOUILE`) - Per-subject attendance

Professor sheets should have:
- Student names in columns B (Last Name) and C (First Name)
- Week columns in D, E, F, G, H for weeks 1-5
- Starting from row 10

## ⚙️ Configuration

| Variable | Description |
|----------|-------------|
| `GEMINI_API_KEY` | Your Google Gemini API key |

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

---

Made with ❤️ for SupMTI Meknès
