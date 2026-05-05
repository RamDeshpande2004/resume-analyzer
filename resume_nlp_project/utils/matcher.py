"""
Resume Matcher Module
Matches resume against job descriptions and calculates match score
"""

import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


class ResumeMatcher:
    """
    Matches resume text against job descriptions and calculates match score
    """
    
    def __init__(self):
        """
        Initialize the matcher
        """
        self.vectorizer = TfidfVectorizer(
            max_features=200,
            stop_words='english',
            ngram_range=(1, 2)
        )
    
    def calculate_match_score(self, resume_text, job_description):
        """
        Calculate match score between resume and job description
        Calculates how well a resume matches a job description
        
        Args:
            resume_text (str): Resume text
            job_description (str): Job description text
            
        Returns:
            dict: Match score and detailed metrics
        """
        # Vectorize both texts
        combined_text = [resume_text, job_description]
        tfidf_matrix = self.vectorizer.fit_transform(combined_text)
        
        # Calculate cosine similarity
        similarity_score = cosine_similarity(
            tfidf_matrix[0:1],  # Resume vector
            tfidf_matrix[1:2]   # Job description vector
        )[0][0]
        
        # Convert to percentage (0-100)
        match_percentage = round(similarity_score * 100, 2)
        
        # Get feature names and their importance
        feature_names = self.vectorizer.get_feature_names_out()
        resume_vector = tfidf_matrix[0].toarray()[0]
        job_vector = tfidf_matrix[1].toarray()[0]
        
        # Find common high-value terms
        common_terms = []
        for i, feature in enumerate(feature_names):
            if resume_vector[i] > 0 and job_vector[i] > 0:
                common_terms.append({
                    'term': feature,
                    'resume_weight': round(resume_vector[i], 3),
                    'job_weight': round(job_vector[i], 3)
                })
        
        # Sort by combined weight
        common_terms = sorted(
            common_terms,
            key=lambda x: (x['resume_weight'] + x['job_weight']),
            reverse=True
        )[:10]  # Top 10 common terms
        
        # Categorize match strength
        if match_percentage >= 80:
            match_level = 'Excellent'
        elif match_percentage >= 60:
            match_level = 'Good'
        elif match_percentage >= 40:
            match_level = 'Moderate'
        elif match_percentage >= 20:
            match_level = 'Fair'
        else:
            match_level = 'Poor'
        
        return {
            'match_percentage': match_percentage,
            'match_level': match_level,
            'common_terms': common_terms,
            'similarity_score': round(similarity_score, 3)
        }
    
    def extract_missing_keywords(self, resume_text, job_description):
        """
        Extract keywords from job description that are missing from resume
        
        Args:
            resume_text (str): Resume text
            job_description (str): Job description
            
        Returns:
            list: Missing important keywords
        """
        resume_lower = resume_text.lower()
        job_lower = job_description.lower()
        
        # Extract words from job description
        job_words = set(re.findall(r'\b\w+\b', job_lower))
        resume_words = set(re.findall(r'\b\w+\b', resume_lower))
        
        # Common stop words to exclude
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'be', 'are', 'was', 'were',
            'we', 'you', 'they', 'he', 'she', 'it', 'this', 'that', 'these', 'those'
        }
        
        # Find missing keywords (important terms in job but not in resume)
        missing_keywords = []
        
        # Tokenize job description into terms (including multi-word terms)
        job_terms = re.findall(r'\b[\w\-]+(?:\s+[\w\-]+){0,2}\b', job_lower)
        
        for term in job_terms:
            term_words = set(term.split())
            
            # Skip if contains mainly stop words
            if not term_words - stop_words:
                continue
            
            # Check if term or any of its words is in resume
            if term not in resume_lower and not any(w in resume_lower for w in term_words if w not in stop_words):
                missing_keywords.append(term)
        
        # Get unique and sort by frequency
        missing_keywords = list(set(missing_keywords))
        
        # Filter to keep meaningful terms (length > 2, not all numbers)
        missing_keywords = [
            k for k in missing_keywords 
            if len(k) > 2 and not k.isdigit()
        ]
        
        # Sort by word count (longer phrases first)
        missing_keywords = sorted(
            missing_keywords,
            key=lambda x: len(x.split()),
            reverse=True
        )
        
        return missing_keywords[:15]  # Top 15 missing keywords
    
    def extract_matching_keywords(self, resume_text, job_description):
        """
        Extract keywords that appear in both resume and job description
        
        Args:
            resume_text (str): Resume text
            job_description (str): Job description
            
        Returns:
            list: Matching keywords
        """
        resume_lower = resume_text.lower()
        job_lower = job_description.lower()
        
        # Extract multi-word terms from job description
        job_terms = re.findall(r'\b[\w\-]+(?:\s+[\w\-]+){0,2}\b', job_lower)
        
        matching = []
        for term in job_terms:
            if term in resume_lower and len(term) > 2:
                matching.append(term)
        
        # Remove duplicates and sort by length (longer = more specific)
        matching = list(set(matching))
        matching = sorted(matching, key=len, reverse=True)
        
        return matching[:20]  # Top 20 matching keywords


def get_job_description_template():
    """
    Return a sample job description for demonstration
    
    Returns:
        str: Sample job description
    """
    return """
    Position: Senior Software Developer
    
    We are looking for an experienced Senior Software Developer with a strong background in 
    building scalable web applications and distributed systems.
    
    Required Skills:
    - 5+ years of experience in software development
    - Expertise in Python, Java, or C++
    - Strong knowledge of database design (SQL, NoSQL)
    - Experience with REST APIs and microservices architecture
    - Proficiency with Git and version control
    - Experience with cloud platforms (AWS, Azure, or GCP)
    - Understanding of design patterns and SOLID principles
    - Strong problem-solving and analytical skills
    
    Preferred Skills:
    - Docker and Kubernetes experience
    - Experience with CI/CD pipelines
    - Machine learning or data science background
    - Knowledge of system design and scalability
    - Agile development experience
    
    Responsibilities:
    - Design and develop robust backend systems
    - Optimize application performance
    - Conduct code reviews and mentor junior developers
    - Collaborate with cross-functional teams
    - Implement testing and quality assurance practices
    
    Education:
    - Bachelor's degree in Computer Science or related field
    - Advanced degree or relevant certifications preferred
    """
