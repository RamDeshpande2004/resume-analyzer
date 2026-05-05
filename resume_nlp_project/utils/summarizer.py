"""
Resume Summarizer Module
Generates resume summaries and extracts important keywords
"""

from collections import Counter
import re
import spacy

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Warning: spaCy model not found. Installing...")
    import os
    os.system("python -m spacy download en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

from .parser import remove_stopwords, tokenize_text, extract_sentences


def extract_keywords_tfidf(text, top_n=15):
    """
    Extract top keywords from resume text
    Keywords are weighted by frequency and importance
    
    Args:
        text (str): Resume text
        top_n (int): Number of top keywords to return
        
    Returns:
        list: Top keywords as tuples (keyword, frequency)
    """
    # Tokenize and clean
    tokens = tokenize_text(text.lower())
    tokens = remove_stopwords(tokens)
    
    # Calculate frequency
    word_freq = Counter(tokens)
    
    # Boost frequency for technical/important terms
    boosted_freq = {}
    technical_boost = 1.5  # Words appearing multiple times get boosted
    
    for word, freq in word_freq.items():
        # Give higher weight to longer technical terms (likely more meaningful)
        if len(word) >= 5:
            boosted_freq[word] = freq * technical_boost
        else:
            boosted_freq[word] = freq
    
    # Sort and return top N
    top_keywords = sorted(boosted_freq.items(), key=lambda x: x[1], reverse=True)
    return top_keywords[:top_n]


def extract_noun_phrases(text, top_n=10):
    """
    Extract important noun phrases using spaCy
    These often represent key concepts in resumes
    
    Args:
        text (str): Resume text
        top_n (int): Number of top phrases to return
        
    Returns:
        list: Top noun phrases
    """
    doc = nlp(text)
    
    # Extract noun chunks (multi-word noun phrases)
    noun_phrases = []
    for chunk in doc.noun_chunks:
        # Filter out very short or very long phrases
        if 1 < len(chunk.text.split()) < 5:
            noun_phrases.append(chunk.text.lower())
    
    # Get frequency of phrases
    phrase_freq = Counter(noun_phrases)
    
    # Return top phrases
    top_phrases = phrase_freq.most_common(top_n)
    return [(phrase, count) for phrase, count in top_phrases]


def generate_summary(text, num_sentences=3):
    """
    Generate a summary of the resume using extractive summarization
    - Extracts most important sentences based on keyword frequency
    
    Args:
        text (str): Resume text
        num_sentences (int): Number of sentences to include in summary
        
    Returns:
        str: Generated summary
    """
    # Extract sentences
    sentences = extract_sentences(text)
    
    if len(sentences) <= num_sentences:
        return ' '.join(sentences)
    
    # Calculate sentence scores based on keyword frequency
    tokens = remove_stopwords(tokenize_text(text.lower()))
    word_freq = Counter(tokens)
    
    sentence_scores = {}
    for i, sentence in enumerate(sentences):
        sentence_tokens = tokenize_text(sentence.lower())
        
        # Score = sum of word frequencies in the sentence
        score = sum(word_freq.get(token, 0) for token in sentence_tokens)
        sentence_scores[i] = score
    
    # Get top N sentences by score (but maintain original order)
    top_sentence_indices = sorted(
        sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)[:num_sentences],
        key=lambda x: x[0]
    )
    
    top_indices = [idx for idx, _ in top_sentence_indices]
    
    # Reconstruct summary maintaining original order
    summary_sentences = [sentences[i] for i in top_indices]
    summary = ' '.join(summary_sentences)
    
    return summary


def generate_profile_summary(name, technical_skills, soft_skills, years_exp=None):
    """
    Generate a professional profile summary based on extracted information
    
    Args:
        name (str): Candidate name
        technical_skills (dict): Technical skills dictionary
        soft_skills (list): List of soft skills
        years_exp (str): Years of experience
        
    Returns:
        str: Generated profile summary
    """
    summary = f"Professional: {name}" if name else "Professional: "
    
    if technical_skills:
        # Get top 3 technical skills
        top_skills = list(technical_skills.keys())[:3]
        skills_str = ', '.join(top_skills)
        summary += f"\nSpecializing in: {skills_str}"
    
    if soft_skills:
        soft_skills_str = ', '.join(soft_skills[:3])
        summary += f"\nStrengths: {soft_skills_str}"
    
    if years_exp:
        summary += f"\nExperience: {years_exp} years"
    
    return summary


def extract_important_keywords(text, top_n=20):
    """
    Extract all types of important keywords from resume
    
    Args:
        text (str): Resume text
        top_n (int): Number of keywords to return
        
    Returns:
        dict: Different types of keywords
    """
    keywords_data = {
        'top_keywords': extract_keywords_tfidf(text, top_n),
        'noun_phrases': extract_noun_phrases(text, top_n),
        'named_entities': []
    }
    
    # Extract named entities (organizations, locations, etc.)
    doc = nlp(text)
    entities = {}
    for ent in doc.ents:
        if ent.label_ in ['ORG', 'GPE', 'PRODUCT']:
            if ent.label_ not in entities:
                entities[ent.label_] = []
            entities[ent.label_].append(ent.text)
    
    # Remove duplicates and convert to lists
    for label, ents in entities.items():
        keywords_data['named_entities'].append({
            'type': label,
            'values': list(set(ents))[:5]  # Top 5 per type
        })
    
    return keywords_data


def calculate_keyword_frequency(text, keywords_list):
    """
    Calculate frequency of specific keywords in text
    
    Args:
        text (str): Resume text
        keywords_list (list): Keywords to search for
        
    Returns:
        dict: Keyword frequencies
    """
    text_lower = text.lower()
    frequencies = {}
    
    for keyword in keywords_list:
        # Count occurrences (whole word matching)
        pattern = r'\b' + re.escape(keyword) + r'\b'
        count = len(re.findall(pattern, text_lower, re.IGNORECASE))
        frequencies[keyword] = count
    
    return sorted(frequencies.items(), key=lambda x: x[1], reverse=True)


def extract_text_sections(text):
    """
    Attempt to identify and extract different resume sections
    (Experience, Education, Skills, etc.)
    
    Args:
        text (str): Resume text
        
    Returns:
        dict: Identified sections and their content
    """
    sections = {
        'summary': '',
        'experience': '',
        'education': '',
        'skills': '',
        'other': ''
    }
    
    # Common section headers
    section_patterns = {
        'summary': r'(professional\s+summary|objective|profile|about)[\s\n]+(.+?)(?=\n(?:experience|education|skills)|$)',
        'experience': r'(experience|employment|work\s+history)[\s\n]+(.+?)(?=\n(?:education|skills|projects)|$)',
        'education': r'(education|academic)[\s\n]+(.+?)(?=\n(?:skills|projects|experience)|$)',
        'skills': r'(skills|technical\s+skills|competencies)[\s\n]+(.+?)(?=\n(?:projects|experience|education)|$)',
    }
    
    for section_name, pattern in section_patterns.items():
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            sections[section_name] = match.group(2).strip()[:500]  # Limit to 500 chars
    
    return sections


def generate_detailed_summary(text, name=""):
    """
    Generate a comprehensive multi-part summary
    
    Returns:
        dict: Detailed summary information
    """
    from .skill_extractor import extract_experience_keywords, extract_education
    
    return {
        'candidate_name': name if name else "Unknown",
        'profile_summary': generate_summary(text, num_sentences=2),
        'education_info': extract_education(text),
        'experience_info': extract_experience_keywords(text),
        'key_sections': extract_text_sections(text),
        'important_keywords': extract_important_keywords(text, top_n=15),
    }
