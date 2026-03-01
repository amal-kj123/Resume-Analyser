# Resume AI Agent 🤖

An intelligent resume analyzer and career roadmap generator that helps job seekers understand their skills, identify gaps, and create personalized learning paths to achieve their career goals.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-2.3.2-orange.svg)
![spaCy](https://img.shields.io/badge/spaCy-3.6.1-green.svg)

## 🚀 Features

### Resume Analysis
- **PDF & DOCX Support**: Upload resumes in PDF or Word format
- **Skill Extraction**: Automatically identifies technical skills, soft skills, frameworks, databases, cloud platforms, and more
- **Experience Parsing**: Extracts years of experience, companies, roles, and education details
- **Role Matching**: Compares your resume against target job roles

### Career Roadmap Generation
- **Skill Gap Analysis**: Identifies missing skills for your target role
- **Match Percentage**: Shows how well your current skills match the required skills
- **Learning Phases**: Structured learning paths organized by priority
- **Project Suggestions**: Hands-on project ideas to practice new skills
- **Timeline Estimation**: Realistic time estimates for completing the roadmap
- **Resource Recommendations**: Curated courses, platforms, and certifications

### Supported Roles
- Frontend Developer/Engineer
- Backend Developer/Engineer
- Full Stack Developer/Engineer
- Data Scientist
- Data Analyst
- ML Engineer
- DevOps Engineer
- Site Reliability Engineer
- Cloud Engineer
- Mobile Developer (iOS/Android)
- Security Engineer
- QA Engineer
- And more...

## 🛠️ Tech Stack

### Backend
- **Framework**: Flask 2.3.2
- **Language**: Python 3.8+
- **NLP**: spaCy 3.6.1
- **Machine Learning**: scikit-learn 1.3.0
- **PDF Processing**: PyPDF2
- **DOCX Processing**: python-docx

### Frontend
- **HTML5**
- **CSS3**
- **JavaScript** (Vanilla)
- **Fetch API** for HTTP requests

## 📁 Project Structure

```
resume-ai-agent/
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── ai_agent.py            # Resume analysis & roadmap generation
│   ├── utils.py               # Utility functions (PDF/DOCX parsing)
│   ├── requirements.txt       # Python dependencies
│   ├── frontend/
│   │   ├── index.html         # Main HTML page
│   │   ├── script.js          # Frontend JavaScript
│   │   ├── styles.css         # CSS styles
│   │   └── assets/            # Static assets
│   └── uploads/               # Uploaded resumes storage
└── README.md                  # This file
```

## ⚡ Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Steps

1. **Clone the repository**
   
```
bash
cd resume-ai-agent
```

2. **Create a virtual environment** (recommended)

```
bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**

```
bash
cd backend
pip install -r requirements.txt
```

4. **Download spaCy model** (IMPORTANT - this is required for the app to work!)

```
bash
python -m spacy download en_core_web_sm
```

Or use the setup script:

```
bash
python backend/setup_spacy.py
```

5. **Run the application**

```
bash
cd backend
python app.py
```

6. **Open in browser**
   Navigate to: `http://localhost:5000`

## ⚠️ Troubleshooting

### Error: "Failed to analyze resume. Please try again"

This usually happens because the spaCy language model is not installed. Run:

```
bash
python -m spacy download en_core_web_sm
```

### Error: "Could not extract text from the uploaded file"

- Make sure the PDF/DOCX file is not corrupted or password-protected
- Try converting the file to a different format
- Ensure the file contains text (scanned images are not supported)

### Error: "ModuleNotFoundError"

Make sure all dependencies are installed:

```
bash
pip install -r backend/requirements.txt
```

### Other Issues

- Make sure port 5000 is not in use
- Check that you're running Python 3.8 or higher: `python --version`
- Verify the spaCy model is installed: `python -c "import spacy; spacy.load('en_core_web_sm')"`

## 📖 Usage

### Using the Web Interface

1. **Upload Resume**: Click "Choose File" and select your resume (PDF or DOCX)
2. **Enter Target Role**: Type the job role you're targeting (e.g., "Frontend Developer")
3. **Analyze**: Click "Analyze Resume" to get your results
4. **View Roadmap**: See your skill analysis, match percentage, and personalized career roadmap

### Using the API

#### Analyze Resume Endpoint
```bash
curl -X POST http://localhost:5000/analyze-resume \
  -F "resume=@path/to/resume.pdf" \
  -F "target_role=Frontend Developer"
```

#### Generate Roadmap Endpoint
```
bash
curl -X POST http://localhost:5000/generate-roadmap \
  -H "Content-Type: application/json" \
  -d '{
    "current_skills": ["python", "javascript", "react"],
    "target_role": "full_stack_developer",
    "experience_level": "mid"
  }'
```

#### Health Check
```
bash
curl http://localhost:5000/health
```

##  API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Serve the frontend |
| `/health` | GET | Health check endpoint |
| `/analyze-resume` | POST | Analyze a resume file |
| `/generate-roadmap` | POST | Generate career roadmap from skills |

## 🔍 How It Works

### Resume Analysis Pipeline

1. **Text Extraction**: Extract text from PDF or DOCX files
2. **NLP Processing**: Use spaCy for named entity recognition
3. **Skill Matching**: Match resume text against comprehensive skill patterns
4. **Experience Extraction**: Parse experience years, companies, and education
5. **Role Comparison**: Compare against target role requirements

### Roadmap Generation

1. **Skill Gap Analysis**: Identify missing skills for target role
2. **Priority Sorting**: Order skills by importance (languages → frameworks → databases → cloud)
3. **Resource Allocation**: Match skills to learning resources
4. **Timeline Calculation**: Estimate time to complete each phase

## 🎯 Example Output

```
json
{
  "success": true,
  "analysis": {
    "current_skills": {
      "programming_languages": ["python", "javascript"],
      "frameworks": ["react", "flask"]
    },
    "experience": {
      "years": 3,
      "companies": ["Tech Corp", "Startup Inc"]
    },
    "match_percentage": 65.5,
    "target_role": "full_stack_developer"
  },
  "roadmap": {
    "target_role": "full_stack_developer",
    "current_match": 65.5,
    "phases": [
      {
        "phase": 1,
        "category": "Programming Languages",
        "skills": ["typescript"],
        "duration": "2-3 months"
      }
    ],
    "timeline": {
      "total_timeline": "6 months",
      "total_weeks": 24
    }
  }
}
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is for educational purposes.

## 🙏 Acknowledgments

- [spaCy](https://spacy.io/) for NLP processing
- [scikit-learn](https://scikit-learn.org/) for ML algorithms
- [Flask](https://flask.palletsprojects.com/) for the web framework

---

Made with ❤️ for job seekers everywhere
