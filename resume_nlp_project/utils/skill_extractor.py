"""
Skill Extractor Module
Extracts technical and professional skills from resumes using AI analysis
"""

import re
import spacy
from collections import Counter

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Warning: spaCy model not found. Installing...")
    import os
    os.system("python -m spacy download en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")


# Comprehensive skill database
TECHNICAL_SKILLS = {
    # Programming Languages
    'Python': ['python', 'py', 'flask', 'django', 'pandas', 'numpy', 'scipy'],
    'Java': ['java', 'spring', 'maven', 'junit'],
    'JavaScript': ['javascript', 'js', 'nodejs', 'node', 'react', 'vue', 'angular'],
    'C++': ['c++', 'cpp', 'c\+\+'],
    'C#': ['c#', 'csharp', 'dotnet', '.net'],
    'PHP': ['php', 'laravel', 'symfony'],
    'Ruby': ['ruby', 'rails', 'ror'],
    'Go': ['golang', 'go'],
    'Rust': ['rust'],
    'TypeScript': ['typescript', 'ts'],
    'Kotlin': ['kotlin'],
    'Swift': ['swift'],
    'R': ['\\br\\b', 'rstudio', 'shiny'],
    
    # Web Technologies
    'HTML': ['html', 'html5'],
    'CSS': ['css', 'sass', 'scss', 'less'],
    'React': ['react', 'reactjs', 'react.js'],
    'Angular': ['angular', 'angularjs'],
    'Vue': ['vue', 'vuejs', 'vue.js'],
    
    # Databases
    'SQL': ['sql', 'mysql', 'postgresql', 'mssql', 'tsql', 't-sql'],
    'MongoDB': ['mongodb', 'mongo'],
    'PostgreSQL': ['postgresql', 'postgres', 'psql'],
    'MySQL': ['mysql'],
    'Oracle': ['oracle'],
    'Redis': ['redis'],
    'Elasticsearch': ['elasticsearch', 'elastic'],
    
    # Cloud & DevOps
    'AWS': ['aws', 'amazon', 'ec2', 's3', 'lambda', 'rds'],
    'Azure': ['azure', 'microsoft azure', 'cosmosdb'],
    'GCP': ['gcp', 'google cloud', 'bigquery'],
    'Docker': ['docker', 'containerization'],
    'Kubernetes': ['kubernetes', 'k8s'],
    'Jenkins': ['jenkins', 'ci/cd'],
    'GitLab': ['gitlab'],
    'GitHub': ['github'],
    'Terraform': ['terraform'],
    
    # Data Science & ML
    'Machine Learning': ['machine learning', 'ml', 'ml/ai'],
    'AI': ['artificial intelligence', 'ai'],
    'Deep Learning': ['deep learning', 'neural network', 'cnn', 'rnn', 'lstm'],
    'TensorFlow': ['tensorflow'],
    'PyTorch': ['pytorch', 'torch'],
    'Scikit-learn': ['scikit-learn', 'sklearn'],
    'Data Analysis': ['data analysis', 'analytics'],
    'Data Science': ['data science'],
    'NLP': ['nlp', 'natural language processing'],
    'Computer Vision': ['computer vision', 'cv', 'image processing'],
    
    # Big Data
    'Hadoop': ['hadoop'],
    'Spark': ['spark', 'apache spark'],
    'Kafka': ['kafka'],
    'Hive': ['hive'],
    
    # Version Control & Collaboration
    'Git': ['git', 'github', 'gitlab', 'bitbucket'],
    'SVN': ['svn', 'subversion'],
    
    # Testing & QA
    'Selenium': ['selenium'],
    'JUnit': ['junit', 'testng'],
    'pytest': ['pytest'],
    'QA': ['qa', 'quality assurance', 'testing'],
    
    # Other Tools
    'Linux': ['linux', 'ubuntu'],
    'Unix': ['unix'],
    'Windows': ['windows'],
    'Agile': ['agile', 'scrum', 'kanban'],
    'REST': ['rest', 'rest api', 'restful'],
    'GraphQL': ['graphql'],
    'JSON': ['json'],
    'XML': ['xml'],
}

# Soft skills and certifications
SOFT_SKILLS = {
    'Communication': ['communication', 'communicative', 'verbal', 'presentation'],
    'Leadership': ['leadership', 'leader', 'team lead', 'mentor'],
    'Problem Solving': ['problem solving', 'analytical', 'critical thinking'],
    'Teamwork': ['teamwork', 'collaboration', 'team', 'collaborative'],
    'Project Management': ['project management', 'pm', 'pmp'],
    'Attention to Detail': ['attention to detail', 'meticulous', 'detail-oriented'],
    'Time Management': ['time management', 'deadline', 'punctual'],
}

# Education Keywords
EDUCATION_KEYWORDS = {
    'Bachelor': ['bachelor', 'b.s.', 'b.tech', 'b.e.', 'bsc', 'undergraduate'],
    'Master': ['master', 'm.s.', 'm.tech', 'msc', 'graduate'],
    'PhD': ['phd', 'doctorate', 'ph.d'],
    'Diploma': ['diploma', 'associate'],
}


def extract_entities(text):
    """
    Extract important information from resume
    - Person names only (NER-based)
    
    Note: Organizations extraction removed entirely due to NER false positives.
    Users should rely on skills extraction instead.
    
    Args:
        text (str): Resume text
        
    Returns:
        dict: Extracted information (PERSON names only)
    """
    doc = nlp(text)
    
    entities = {
        'PERSON': []
    }
    
    # ONLY extract PERSON entities (names)
    for ent in doc.ents:
        if ent.label_ == 'PERSON':
            entities['PERSON'].append(ent.text)
    
    # Remove duplicates while preserving order
    entities['PERSON'] = list(dict.fromkeys(entities['PERSON']))
    
    return entities


def extract_person_name(text):
    """
    Extract person name from resume using NER
    
    Args:
        text (str): Resume text
        
    Returns:
        str: Extracted person name or empty string
    """
    doc = nlp(text)
    
    # First, check beginning of resume (names usually appear at top)
    for ent in doc.ents[:20]:  # Check first 20 entities
        if ent.label_ == "PERSON":
            return ent.text
    
    # If not found at top, search entire document
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text
    
    return ""


def extract_technical_skills(text):
    """
    Extract technical skills using pattern matching
    
    Args:
        text (str): Resume text
        
    Returns:
        dict: Skills found with frequency count
    """
    text_lower = text.lower()
    found_skills = {}
    
    for skill_name, keywords in TECHNICAL_SKILLS.items():
        for keyword in keywords:
            # Use word boundaries to match whole words
            pattern = r'\b' + keyword + r'\b'
            matches = len(re.findall(pattern, text_lower, re.IGNORECASE))
            
            if matches > 0:
                if skill_name not in found_skills:
                    found_skills[skill_name] = 0
                found_skills[skill_name] += matches
    
    # Sort by frequency (descending)
    sorted_skills = dict(sorted(found_skills.items(), 
                                key=lambda x: x[1], reverse=True))
    return sorted_skills


def extract_soft_skills(text):
    """
    Extract soft skills from resume
    
    Args:
        text (str): Resume text
        
    Returns:
        list: Soft skills found
    """
    text_lower = text.lower()
    found_soft_skills = []
    
    for skill_name, keywords in SOFT_SKILLS.items():
        for keyword in keywords:
            pattern = r'\b' + keyword + r'\b'
            if re.search(pattern, text_lower, re.IGNORECASE):
                found_soft_skills.append(skill_name)
                break  # Avoid duplicates
    
    return list(set(found_soft_skills))  # Remove any duplicates


def extract_education(text):
    """
    Extract education details
    
    Args:
        text (str): Resume text
        
    Returns:
        dict: Education details found
    """
    education = {
        'degrees': [],
        'keywords_found': []
    }
    
    text_lower = text.lower()
    
    # Extract education keywords
    for degree_name, keywords in EDUCATION_KEYWORDS.items():
        for keyword in keywords:
            pattern = r'\b' + keyword + r'\b'
            if re.search(pattern, text_lower, re.IGNORECASE):
                education['keywords_found'].append(degree_name)
    
    # Extract common degree mentions (Bachelor of, Master of, etc.)
    degree_pattern = r'(bachelor|master|phd|diploma|associate).{0,50}in\s+([a-z\s]+)'
    matches = re.findall(degree_pattern, text_lower, re.IGNORECASE)
    for match in matches:
        degree_info = f"{match[0]} in {match[1]}"
        if degree_info not in education['degrees']:
            education['degrees'].append(degree_info)
    
    return education


def extract_experience_keywords(text):
    """
    Extract experience-related keywords (years, roles, etc.)
    
    Returns:
        dict: Experience metrics
    """
    text_lower = text.lower()
    experience = {
        'years_mentioned': [],
        'roles': []
    }
    
    # Extract years of experience
    year_pattern = r'(\d+)\s*(?:year|yr)s?\s+of\s+(?:experience|exp)'
    matches = re.findall(year_pattern, text_lower, re.IGNORECASE)
    experience['years_mentioned'] = matches
    
    # Common job roles
    role_keywords = ['developer', 'engineer', 'analyst', 'architect', 'manager', 
                     'designer', 'scientist', 'specialist', 'lead', 'consultant']
    
    for role in role_keywords:
        pattern = r'\b' + role + r'\b'
        if re.search(pattern, text_lower):
            experience['roles'].append(role)
    
    return experience


def get_skills_summary(text):
    """
    Get comprehensive skills summary
    
    Args:
        text (str): Resume text
        
    Returns:
        dict: Complete skills breakdown
    """
    return {
        'technical_skills': extract_technical_skills(text),
        'soft_skills': extract_soft_skills(text),
        'education': extract_education(text),
        'experience': extract_experience_keywords(text)
    }
