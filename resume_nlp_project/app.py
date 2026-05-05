"""
Resume AI - Main Flask Application
Web application for analyzing resumes using advanced AI
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_cors import CORS
import os
import secrets
from werkzeug.utils import secure_filename
from pathlib import Path

# Import utility modules
from utils.parser import extract_text_from_pdf, preprocess_resume
from utils.skill_extractor import (
    extract_technical_skills, 
    extract_soft_skills, 
    extract_education, 
    extract_entities,
    extract_person_name,
    get_skills_summary
)
from utils.summarizer import (
    extract_keywords_tfidf,
    generate_summary,
    extract_important_keywords,
    generate_detailed_summary
)
from utils.classifier import get_classifier, JOB_CATEGORIES
from utils.matcher import ResumeMatcher
from utils.job_descriptions import get_job_description, get_all_job_descriptions, get_job_list


# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['SECRET_KEY'] = secrets.token_hex(16)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'pdf'}

# Initialize classifier and matcher
classifier = get_classifier()
matcher = ResumeMatcher()

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


def allowed_file(filename):
    """
    Check if file extension is allowed
    
    Args:
        filename (str): Name of the file
        
    Returns:
        bool: True if file is allowed, False otherwise
    """
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """
    Home page - resume upload
    
    Returns:
        Rendered HTML template
    """
    return render_template('index.html')


@app.route('/get-jobs', methods=['GET'])
def get_jobs():
    """
    Get list of all available job positions (titles only)

    Returns:
        JSON response with job list
    """
    jobs = get_job_list()
    return jsonify({
        'status': 'success',
        'jobs': jobs
    }), 200


@app.route('/get-job-details', methods=['GET'])
def get_job_details():
    """
    Get all job positions with full descriptions for preview cards

    Returns:
        JSON response with jobs including description text
    """
    all_jobs = get_all_job_descriptions()
    jobs = [
        {'id': jid, 'title': jdata['title'], 'description': jdata['description']}
        for jid, jdata in all_jobs.items()
    ]
    return jsonify({'status': 'success', 'jobs': jobs}), 200


@app.route('/results')
def results():
    """
    Results page - displays analysis results
    Results are loaded from sessionStorage on client side
    
    Returns:
        Rendered HTML template
    """
    return render_template('results.html')


@app.route('/analyze', methods=['POST'])
def analyze_resume():
    """
    Main endpoint for resume analysis
    Receives PDF file and job ID, returns analysis results
    
    Returns:
        JSON response with analysis results
    """
    try:
        # Check if file is in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        job_id = request.form.get('job_id', '1')  # Default to first job
        
        # Check if file is selected
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Check if file type is allowed
        if not allowed_file(file.filename):
            return jsonify({'error': 'Only PDF files are allowed'}), 400
        
        # Get selected job description
        selected_job = get_job_description(job_id)
        if not selected_job:
            return jsonify({'error': 'Invalid job ID selected'}), 400
        
        # Save file with secure name
        filename = secure_filename(file.filename)
        filename = f"{secrets.token_hex(8)}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Extract text from PDF
        resume_text = extract_text_from_pdf(filepath)
        
        if not resume_text.strip():
            os.remove(filepath)  # Clean up
            return jsonify({'error': 'Could not extract text from PDF'}), 400
        
        # Preprocess resume
        preprocessed = preprocess_resume(resume_text)
        
        # Extract entities (person name, organizations, locations)
        entities = extract_entities(resume_text)
        person_name = extract_person_name(resume_text)
        
        # Extract skills
        technical_skills = extract_technical_skills(resume_text)
        soft_skills = extract_soft_skills(resume_text)
        education = extract_education(resume_text)
        
        # Generate summary
        summary = generate_summary(resume_text, num_sentences=3)
        detailed_summary = generate_detailed_summary(resume_text, person_name)
        
        # Extract keywords
        keywords_data = extract_important_keywords(resume_text, top_n=15)
        
        # Classify resume
        classification = classifier.predict_with_keywords(resume_text, technical_skills)
        
        # Match against selected job description
        job_description = selected_job['description']
        match_result = matcher.calculate_match_score(resume_text, job_description)
        missing_keywords = matcher.extract_missing_keywords(resume_text, job_description)
        matching_keywords = matcher.extract_matching_keywords(resume_text, job_description)
        
        # Prepare comprehensive analysis result
        analysis_result = {
            'status': 'success',
            'candidate_info': {
                'name': person_name if person_name else 'Not found'
            },
            'skills': {
                'technical': technical_skills,
                'soft': soft_skills,
                'education': education
            },
            'classification': {
                'category': classification['predicted_category'],
                'confidence': f"{classification['confidence']*100:.2f}%",
                'all_categories': classification['category_scores']
            },
            'summary': {
                'brief': summary,
                'detailed': detailed_summary
            },
            'keywords': {
                'top_keywords': keywords_data['top_keywords'],
                'noun_phrases': keywords_data['noun_phrases'],
                'entities': keywords_data['named_entities']
            },
            'job_match': {
                'match_percentage': match_result['match_percentage'],
                'match_level': match_result['match_level'],
                'common_terms': match_result['common_terms'],
                'missing_keywords': missing_keywords[:10],
                'matching_keywords': matching_keywords[:10],
                'job_description_sample': job_description[:500] + "..."
            },
            'statistics': {
                'word_count': len(preprocessed['tokens']),
                'unique_words': len(set(preprocessed['tokens'])),
                'technical_skill_count': len(technical_skills),
                'soft_skill_count': len(soft_skills)
            }
        }
        
        # Clean up uploaded file
        os.remove(filepath)
        
        return jsonify(analysis_result), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': f'Analysis failed: {str(e)}'
        }), 500


@app.route('/health')
def health_check():
    """
    Health check endpoint
    
    Returns:
        JSON response indicating app is running
    """
    return jsonify({
        'status': 'running',
        'categories': JOB_CATEGORIES
    }), 200


@app.route('/sample')
def get_sample_analysis():
    """
    Return sample analysis result for demonstration
    
    Returns:
        JSON with sample data
    """
    sample_result = {
        'status': 'success',
        'candidate_info': {
            'name': 'John Doe'
        },
        'skills': {
            'technical': {
                'Python': 5,
                'Java': 4,
                'SQL': 4,
                'AWS': 3,
                'Docker': 2
            },
            'soft': ['Leadership', 'Communication', 'Problem Solving'],
            'education': {
                'degrees': ['Bachelor in Computer Science'],
                'keywords_found': ['Bachelor']
            }
        },
        'classification': {
            'category': 'Software Developer',
            'confidence': '92.45%',
            'all_categories': {
                'Software Developer': 0.9245,
                'Data Scientist': 0.0455,
                'Web Developer': 0.0200,
                'DevOps Engineer': 0.0100,
                'UI/UX Designer': 0.0000
            }
        },
        'summary': {
            'brief': 'Experienced software engineer with strong background in backend development and cloud technologies.',
            'detailed': {
                'candidate_name': 'John Doe',
                'profile_summary': 'Professional software developer specializing in full-stack development.',
                'education_info': {'degrees': [], 'keywords_found': ['Bachelor']},
                'experience_info': {'years_mentioned': ['10'], 'roles': ['developer', 'architect']},
                'key_sections': {},
                'important_keywords': {
                    'top_keywords': [('python', 15), ('java', 12), ('sql', 10)],
                    'noun_phrases': [('software development', 8), ('cloud computing', 6)],
                    'named_entities': []
                }
            }
        },
        'keywords': {
            'top_keywords': [('python', 15), ('java', 12), ('sql', 10), ('aws', 8)],
            'noun_phrases': [('software development', 8), ('cloud computing', 6)],
            'entities': []
        },
        'job_match': {
            'match_percentage': 75.5,
            'match_level': 'Good',
            'common_terms': [
                {'term': 'python', 'resume_weight': 0.05, 'job_weight': 0.03},
                {'term': 'database', 'resume_weight': 0.04, 'job_weight': 0.02}
            ],
            'missing_keywords': ['kubernetes', 'microservices', 'agile'],
            'matching_keywords': ['python', 'java', 'rest api', 'aws']
        },
        'statistics': {
            'word_count': 1250,
            'unique_words': 450,
            'technical_skill_count': 12,
            'soft_skill_count': 5
        }
    }
    
    return jsonify(sample_result), 200


@app.errorhandler(413)
def request_entity_too_large(error):
    """
    Handle file too large error
    
    Returns:
        JSON error response
    """
    return jsonify({'error': 'File is too large. Maximum size is 16MB.'}), 413


@app.errorhandler(500)
def internal_error(error):
    """
    Handle internal server error
    
    Returns:
        JSON error response
    """
    return jsonify({'error': 'Internal server error occurred.'}), 500


if __name__ == '__main__':
    # Run Flask app
    # Use debug=False in production
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
