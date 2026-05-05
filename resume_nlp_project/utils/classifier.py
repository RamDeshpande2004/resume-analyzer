"""
Resume Classifier Module
Analyzes resumes and categorizes them into career paths
- Software Developer
- Data Scientist
- Web Developer
- DevOps Engineer
- UI/UX Designer
"""

import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import numpy as np

from .parser import preprocess_resume


# Define job categories
JOB_CATEGORIES = [
    'Software Developer',
    'Data Scientist', 
    'Web Developer',
    'DevOps Engineer',
    'UI/UX Designer'
]

# Generate training data for classifier
TRAINING_SAMPLES = {
    'Software Developer': [
        "Experienced software developer with expertise in Java, Python, and C++. Developed multiple applications using design patterns and OOP. Strong background in algorithms and data structures. Proficient in version control systems like Git.",
        "Software engineer with 5 years of experience in backend development. Skilled in microservices architecture, REST APIs, and database design. Experienced with Spring Boot and Django frameworks.",
        "Full-stack developer with expertise in multiple programming languages. Experience with software testing, debugging, and performance optimization. Strong computer science fundamentals.",
    ],
    'Data Scientist': [
        "Data scientist with expertise in machine learning and statistical analysis. Proficient in Python, R, and SQL. Experience with TensorFlow, PyTorch, and scikit-learn. Strong background in data preprocessing and feature engineering.",
        "Experienced in building predictive models using deep learning and traditional ML algorithms. Skilled in data visualization and exploratory data analysis. Knowledge of big data technologies like Spark and Hadoop.",
        "Machine learning engineer with expertise in NLP and computer vision. Experience with data mining and business intelligence. Strong statistical knowledge and experiment design.",
    ],
    'Web Developer': [
        "Web developer with expertise in HTML, CSS, and JavaScript. Proficient in React, Vue, and Angular frameworks. Experience with responsive design and front-end optimization. Familiar with Node.js and Express.",
        "Full-stack web developer with skills in both frontend and backend technologies. Experience with web servers, databases, and API development. Expertise in web design principles and user experience.",
        "Frontend developer with strong JavaScript skills. Experience with React, Bootstrap, and modern web development tools. Knowledge of web performance optimization and browser compatibility.",
    ],
    'DevOps Engineer': [
        "DevOps engineer with expertise in Docker, Kubernetes, and cloud platforms. Experience with CI/CD pipelines using Jenkins and GitLab. Proficient in Linux administration and infrastructure automation with Terraform.",
        "Infrastructure specialist with skills in AWS, Azure, and GCP. Experience with containerization and container orchestration. Knowledge of monitoring, logging, and alerting systems.",
        "System engineer focused on deployment automation and infrastructure management. Proficient in scripting languages like Python and Bash. Experience with version control and release management.",
    ],
    'UI/UX Designer': [
        "UX/UI designer with expertise in Figma and Adobe Creative Suite. Experience in user research, wireframing, and prototyping. Strong understanding of design principles and user-centered design. Knowledge of web accessibility standards.",
        "UI designer with skills in visual design and interaction design. Experience with mobile and web interface design. Proficient in design tools and software. Strong portfolio of design projects.",
        "Product designer with background in user experience research and design thinking. Experience with usability testing and user feedback. Skills in information architecture and interaction design.",
    ]
}


class ResumeClassifier:
    """
    ML classifier for categorizing resumes into job categories
    """
    
    def __init__(self, model_path='model/resume_classifier.pkl'):
        """
        Initialize classifier
        
        Args:
            model_path (str): Path to save/load the trained model
        """
        self.model_path = model_path
        self.classifier = None
        self.vectorizer = None
        
        # Try to load existing model, otherwise train new one
        if os.path.exists(model_path):
            self.load_model()
        else:
            self.train_model()
    
    def train_model(self):
        """
        Train the classifier using AI analysis
        """
        # Prepare training data
        texts = []
        labels = []
        
        for category, samples in TRAINING_SAMPLES.items():
            texts.extend(samples)
            labels.extend([category] * len(samples))
        
        # Create AI analysis pipeline
        self.classifier = Pipeline([
            ('vectorizer', TfidfVectorizer(max_features=100, stop_words='english', ngram_range=(1, 2))),
            ('clf', MultinomialNB())
        ])
        
        # Train the model
        self.classifier.fit(texts, labels)
        
        # Save the model
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.classifier, f)
        
        print(f"Model trained and saved to {self.model_path}")
    
    def load_model(self):
        """
        Load pre-trained model from disk
        """
        with open(self.model_path, 'rb') as f:
            self.classifier = pickle.load(f)
        print(f"Model loaded from {self.model_path}")
    
    def predict_category(self, resume_text):
        """
        Predict the job category for a resume
        
        Args:
            resume_text (str): Resume text
            
        Returns:
            dict: Predicted category and confidence scores
        """
        if self.classifier is None:
            raise Exception("Classifier not initialized")
        
        # Make prediction
        predicted_category = self.classifier.predict([resume_text])[0]
        
        # Get probability scores for all categories
        probabilities = self.classifier.predict_proba([resume_text])[0]
        
        # Create result dictionary
        result = {
            'predicted_category': predicted_category,
            'confidence': float(probabilities.max()),
            'category_scores': {}
        }
        
        # Get scores for each category
        for category, prob in zip(self.classifier.classes_, probabilities):
            result['category_scores'][category] = float(prob)
        
        # Sort by probability
        result['category_scores'] = dict(
            sorted(result['category_scores'].items(), 
                   key=lambda x: x[1], reverse=True)
        )
        
        return result
    
    def predict_with_keywords(self, resume_text, technical_skills=None):
        """
        Predict category with keyword boosting
        Takes into account technical skills extracted from resume
        
        Args:
            resume_text (str): Resume text
            technical_skills (dict): Extracted technical skills
            
        Returns:
            dict: Prediction results
        """
        # Get base prediction
        prediction = self.predict_category(resume_text)
        
        # Boost prediction if relevant keywords found
        if technical_skills:
            # Keywords associated with each category
            category_keywords = {
                'Software Developer': ['java', 'python', 'c++', 'design patterns', 'oop', 'algorithms'],
                'Data Scientist': ['machine learning', 'python', 'tensorflow', 'pytorch', 'data analysis', 'ml'],
                'Web Developer': ['html', 'css', 'javascript', 'react', 'nodejs', 'web'],
                'DevOps Engineer': ['docker', 'kubernetes', 'aws', 'jenkins', 'linux', 'ci/cd'],
                'UI/UX Designer': ['figma', 'adobe', 'design', 'user experience', 'ui', 'ux']
            }
            
            # Check for matching keywords
            for category, keywords in category_keywords.items():
                matches = sum(1 for skill in technical_skills.keys() 
                            if any(kw in skill.lower() for kw in keywords))
                
                if matches > 0 and category in prediction['category_scores']:
                    # Boost score by 15% for each matching keyword (up to 30% boost)
                    boost = min(matches * 0.15, 0.30)
                    current_score = prediction['category_scores'][category]
                    prediction['category_scores'][category] = min(current_score + boost, 1.0)
            
            # Renormalize scores to sum to 1
            total = sum(prediction['category_scores'].values())
            prediction['category_scores'] = {
                k: v/total for k, v in prediction['category_scores'].items()
            }
            
            # Re-sort
            prediction['category_scores'] = dict(
                sorted(prediction['category_scores'].items(),
                       key=lambda x: x[1], reverse=True)
            )
            
            # Update predicted category and confidence
            top_category = list(prediction['category_scores'].keys())[0]
            prediction['predicted_category'] = top_category
            prediction['confidence'] = prediction['category_scores'][top_category]
        
        return prediction


def get_classifier():
    """
    Factory function to get classifier instance
    
    Returns:
        ResumeClassifier: Classifier instance
    """
    return ResumeClassifier()
