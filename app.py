import os
import json
from flask import Flask, request, render_template, jsonify, send_file, flash, redirect, url_for
from werkzeug.utils import secure_filename
import PyPDF2
import pdfplumber
from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO
import tempfile

from gemini import analyze_resume_ats, optimize_resume_for_job, extract_resume_data

app = Flask(__name__)
app.secret_key = os.environ.get('SESSION_SECRET', 'dev-key-change-in-production')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Allowed file extensions (only .docx supported, not legacy .doc)
ALLOWED_EXTENSIONS = {'pdf', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(file_path):
    """Extract text from PDF file"""
    try:
        with pdfplumber.open(file_path) as pdf:
            text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:  # Guard against None returns
                    text += page_text + "\n"
        
        if text.strip():  # Return text if we got something
            return text
            
        # If pdfplumber didn't extract text, try PyPDF2
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:  # Guard against None returns
                    text += page_text + "\n"
        
        return text if text.strip() else "Unable to extract readable text from this PDF file."
        
    except Exception as e:
        return f"Error extracting PDF text: {str(e)}"

def extract_text_from_docx(file_path):
    """Extract text from Word document (.docx only)"""
    try:
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            if paragraph.text:  # Guard against None/empty paragraphs
                text += paragraph.text + "\n"
        return text if text.strip() else "Unable to extract readable text from this DOCX file."
    except Exception as e:
        return f"Error extracting Word document text: {str(e)}"

def create_pdf_resume(resume_data, filename="optimized_resume.pdf"):
    """Create a PDF resume from structured data"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    story.append(Paragraph("Resume", styles['Title']))
    story.append(Spacer(1, 12))
    
    # Personal Info
    if 'personal_info' in resume_data:
        personal = resume_data['personal_info']
        if isinstance(personal, dict):
            for key, value in personal.items():
                if value:
                    story.append(Paragraph(f"<b>{key.title()}:</b> {value}", styles['Normal']))
        story.append(Spacer(1, 12))
    
    # Summary
    if 'summary' in resume_data and resume_data['summary']:
        story.append(Paragraph("<b>Professional Summary</b>", styles['Heading2']))
        story.append(Paragraph(str(resume_data['summary']), styles['Normal']))
        story.append(Spacer(1, 12))
    
    # Experience
    if 'experience' in resume_data and resume_data['experience']:
        story.append(Paragraph("<b>Work Experience</b>", styles['Heading2']))
        if isinstance(resume_data['experience'], list):
            for exp in resume_data['experience']:
                if isinstance(exp, dict):
                    story.append(Paragraph(f"<b>{exp.get('position', 'Position')}</b> at {exp.get('company', 'Company')}", styles['Normal']))
                    if exp.get('duration'):
                        story.append(Paragraph(f"Duration: {exp['duration']}", styles['Normal']))
                    if exp.get('responsibilities'):
                        story.append(Paragraph(f"Responsibilities: {exp['responsibilities']}", styles['Normal']))
                    story.append(Spacer(1, 6))
        story.append(Spacer(1, 12))
    
    # Education
    if 'education' in resume_data and resume_data['education']:
        story.append(Paragraph("<b>Education</b>", styles['Heading2']))
        if isinstance(resume_data['education'], list):
            for edu in resume_data['education']:
                if isinstance(edu, dict):
                    story.append(Paragraph(f"{edu.get('degree', 'Degree')} - {edu.get('institution', 'Institution')}", styles['Normal']))
                    if edu.get('year'):
                        story.append(Paragraph(f"Year: {edu['year']}", styles['Normal']))
        elif isinstance(resume_data['education'], str):
            story.append(Paragraph(resume_data['education'], styles['Normal']))
        story.append(Spacer(1, 12))
    
    # Skills
    if 'skills' in resume_data and resume_data['skills']:
        story.append(Paragraph("<b>Skills</b>", styles['Heading2']))
        if isinstance(resume_data['skills'], list):
            skills_text = ", ".join(resume_data['skills'])
        else:
            skills_text = str(resume_data['skills'])
        story.append(Paragraph(skills_text, styles['Normal']))
    
    doc.build(story)
    buffer.seek(0)
    
    # Save to file
    with open(f"static/{filename}", "wb") as f:
        f.write(buffer.getvalue())
    
    return f"static/{filename}"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/builder')
def builder():
    return render_template('builder.html')

@app.route('/analyzer')
def analyzer():
    return render_template('analyzer.html')

@app.route('/optimizer')
def optimizer():
    return render_template('optimizer.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and file.filename and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Extract text from file
        if filename.lower().endswith('.pdf'):
            text = extract_text_from_pdf(filepath)
        elif filename.lower().endswith('.docx'):
            text = extract_text_from_docx(filepath)
        else:
            # Clean up uploaded file
            os.remove(filepath)
            return jsonify({'error': 'Unsupported file format. Please upload PDF or DOCX files.'}), 400
        
        # Clean up uploaded file
        os.remove(filepath)
        
        # Check if text extraction failed
        if text.startswith('Error extracting') or text.startswith('Unable to extract') or text.startswith('No readable text'):
            return jsonify({'error': text}), 400
        
        if not text.strip():
            return jsonify({'error': 'No readable text found in the uploaded file.'}), 400
        
        return jsonify({
            'success': True,
            'text': text,
            'filename': filename
        })
    
    return jsonify({'error': 'Invalid file format. Please upload PDF or Word documents.'}), 400

@app.route('/analyze', methods=['POST'])
def analyze_resume():
    data = request.get_json()
    resume_text = data.get('resume_text', '')
    
    if not resume_text:
        return jsonify({'error': 'No resume text provided'}), 400
    
    # Analyze with Gemini AI
    analysis = analyze_resume_ats(resume_text)
    
    return jsonify(analysis)

@app.route('/optimize', methods=['POST'])
def optimize_resume():
    data = request.get_json()
    resume_text = data.get('resume_text', '')
    job_description = data.get('job_description', '')
    
    if not resume_text or not job_description:
        return jsonify({'error': 'Both resume text and job description are required'}), 400
    
    # Optimize with Gemini AI
    optimization = optimize_resume_for_job(resume_text, job_description)
    
    return jsonify(optimization)

@app.route('/extract', methods=['POST'])
def extract_data():
    data = request.get_json()
    resume_text = data.get('resume_text', '')
    
    if not resume_text:
        return jsonify({'error': 'No resume text provided'}), 400
    
    # Extract structured data with Gemini AI
    extracted_data = extract_resume_data(resume_text)
    
    return jsonify(extracted_data)

@app.route('/build', methods=['POST'])
def build_resume():
    data = request.get_json()
    
    # Create PDF resume from provided data
    filename = f"resume_{hash(str(data)) % 10000}.pdf"
    filepath = create_pdf_resume(data, filename)
    
    return jsonify({
        'success': True,
        'download_url': f'/download/{filename}'
    })

@app.route('/download/<filename>')
def download_file(filename):
    try:
        return send_file(f"static/{filename}", as_attachment=True)
    except Exception as e:
        return jsonify({'error': 'File not found'}), 404

if __name__ == '__main__':
    # Create static directory if it doesn't exist
    if not os.path.exists('static'):
        os.makedirs('static')
    
    app.run(host='0.0.0.0', port=5000, debug=True)