"""
Utils package for Resume AI
Contains all NLP processing modules
"""

from .parser import (
    extract_text_from_pdf,
    preprocess_resume,
    clean_text,
    tokenize_text,
    remove_stopwords,
    lemmatize_text
)

from .skill_extractor import (
    extract_technical_skills,
    extract_soft_skills,
    extract_education,
    extract_entities,
    extract_person_name,
    get_skills_summary
)

from .summarizer import (
    extract_keywords_tfidf,
    generate_summary,
    extract_important_keywords,
    generate_detailed_summary
)

from .classifier import (
    ResumeClassifier,
    get_classifier,
    JOB_CATEGORIES
)

from .matcher import (
    ResumeMatcher,
    get_job_description_template
)

__all__ = [
    'extract_text_from_pdf',
    'preprocess_resume',
    'extract_technical_skills',
    'extract_soft_skills',
    'extract_education',
    'extract_entities',
    'extract_person_name',
    'get_skills_summary',
    'extract_keywords_tfidf',
    'generate_summary',
    'extract_important_keywords',
    'generate_detailed_summary',
    'ResumeClassifier',
    'get_classifier',
    'JOB_CATEGORIES',
    'ResumeMatcher',
    'get_job_description_template'
]
