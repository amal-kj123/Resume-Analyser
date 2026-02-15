from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from ai_agent import ResumeAnalyzer, CareerRoadmapGenerator
from utils import extract_text_from_pdf, extract_text_from_docx
import os
from werkzeug.utils import secure_filename

app = Flask(__name__, static_folder='frontend', static_url_path='')
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Serve frontend files
@app.route('/')
def serve_index():
    return send_from_directory('frontend', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    if path and os.path.exists(os.path.join('frontend', path)):
        return send_from_directory('frontend', path)
    return send_from_directory('frontend', 'index.html')

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "message": "Resume AI Agent is running"})

@app.route('/analyze-resume', methods=['POST'])
def analyze_resume():
    try:
        if 'resume' not in request.files:
            return jsonify({"error": "No file uploaded"}), 400
        
        file = request.files['resume']
        target_role = request.form.get('target_role', '')
        
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Extract text from resume
            if filename.endswith('.pdf'):
                resume_text = extract_text_from_pdf(filepath)
            else:
                resume_text = extract_text_from_docx(filepath)
            
            # Analyze resume using AI agent
            analyzer = ResumeAnalyzer()
            analysis_result = analyzer.analyze(resume_text, target_role)
            
            # Generate career roadmap
            roadmap_generator = CareerRoadmapGenerator()
            roadmap = roadmap_generator.generate_roadmap(analysis_result, target_role)
            
            # Clean up uploaded file
            os.remove(filepath)
            
            return jsonify({
                "success": True,
                "analysis": analysis_result,
                "roadmap": roadmap
            })
        else:
            return jsonify({"error": "File type not allowed"}), 400
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/generate-roadmap', methods=['POST'])
def generate_roadmap():
    try:
        data = request.json
        current_skills = data.get('current_skills', [])
        target_role = data.get('target_role', '')
        experience_level = data.get('experience_level', 'entry')
        
        roadmap_generator = CareerRoadmapGenerator()
        roadmap = roadmap_generator.generate_roadmap_from_skills(
            current_skills, target_role, experience_level
        )
        
        return jsonify({
            "success": True,
            "roadmap": roadmap
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)