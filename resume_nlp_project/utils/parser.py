"""
Resume Parser Module
Handles PDF extraction and text preprocessing
"""

import re
import string
import nltk
from nltk.corpus import stopwords
import spacy
from pathlib import Path

# Download required NLTK resources (first time setup)
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('corpora/averaged_perceptron_tagger')
except LookupError:
    nltk.download('averaged_perceptron_tagger')

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Warning: spaCy model not found. Installing...")
    import os
    os.system("python -m spacy download en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")


def extract_text_from_pdf(pdf_path):
    """
    Extract text from PDF file using pdfplumber
    
    Args:
        pdf_path (str): Path to the PDF file
        
    Returns:
        str: Extracted text from PDF
    """
    import pdfplumber
    
    text = ""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text
    except Exception as e:
        raise Exception(f"Error extracting text from PDF: {str(e)}")


def clean_text(text):
    """
    Basic text cleaning
    - Remove URLs
    - Remove email addresses
    - Remove special characters but keep spaces
    """
    # Remove URLs
    text = re.sub(r'http\S+|www\S+', '', text)
    
    # Remove email addresses
    text = re.sub(r'\S+@\S+', '', text)
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()


def tokenize_text(text):
    """
    Tokenize text into words
    
    Returns:
        list: List of tokens (words)
    """
    # Simple tokenization - split by spaces and punctuation
    tokens = re.findall(r'\b\w+\b', text.lower())
    return tokens


def remove_stopwords(tokens):
    """
    Remove stopwords from token list
    
    Args:
        tokens (list): List of tokens
        
    Returns:
        list: Filtered tokens without stopwords
    """
    stop_words = set(stopwords.words('english'))
    filtered_tokens = [token for token in tokens if token not in stop_words]
    return filtered_tokens


def lemmatize_text(text):
    """
    Convert words to their base form for better analysis
    Example: 'running' -> 'run', 'walked' -> 'walk'
    
    Args:
        text (str): Raw text
        
    Returns:
        list: Normalized tokens
    """
    doc = nlp(text.lower())
    lemmatized = [token.lemma_ for token in doc if not token.is_punct]
    return lemmatized


def preprocess_resume(text):
    """
    Complete preprocessing pipeline
    
    Args:
        text (str): Raw resume text
        
    Returns:
        dict: Contains various preprocessed versions
    """
    # Clean the text
    cleaned_text = clean_text(text)
    
    # Tokenize
    tokens = tokenize_text(cleaned_text)
    
    # Remove stopwords
    tokens_no_stop = remove_stopwords(tokens)
    
    # Lemmatize
    lemmatized = lemmatize_text(cleaned_text)
    lemmatized_no_stop = remove_stopwords(lemmatized)
    
    return {
        'original': text,
        'cleaned': cleaned_text,
        'tokens': tokens,
        'tokens_no_stopwords': tokens_no_stop,
        'lemmatized': lemmatized,
        'lemmatized_no_stopwords': lemmatized_no_stop
    }


def extract_sentences(text):
    """
    Extract sentences from text
    
    Args:
        text (str): Raw text
        
    Returns:
        list: List of sentences
    """
    # Split on common sentence delimiters
    sentences = re.split(r'[.!?]\s+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    return sentences


def get_text_statistics(text):
    """
    Calculate basic text statistics
    
    Returns:
        dict: Statistics about the text
    """
    cleaned = clean_text(text)
    tokens = tokenize_text(cleaned)
    sentences = extract_sentences(text)
    
    return {
        'character_count': len(text),
        'word_count': len(tokens),
        'sentence_count': len(sentences),
        'average_word_length': sum(len(t) for t in tokens) / len(tokens) if tokens else 0,
        'unique_words': len(set(tokens))
    }
