"""
Text processing utilities for CV parsing and analysis
"""

import re
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

def normalize_text(text):
    """Normalize text for better processing"""
    if not text:
        return ""
    
    # Convert to lowercase
    text = text.lower()
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters but keep alphanumeric and common punctuation
    text = re.sub(r'[^\w\s\-\.\,\(\)]', ' ', text)
    
    return text.strip()

def extract_years_experience(text):
    """Extract years of experience from CV text using multiple patterns"""
    if not text:
        return 0
    
    text = text.lower()
    
    # Pattern 1: "X years of experience"
    pattern1 = r'(\d+)\s*(?:\+)?\s*years?\s+(?:of\s+)?experience'
    matches1 = re.findall(pattern1, text)
    
    # Pattern 2: "X+ years experience"
    pattern2 = r'(\d+)\+?\s*years?\s+experience'
    matches2 = re.findall(pattern2, text)
    
    # Pattern 3: "Experience: X years"
    pattern3 = r'experience\s*:?\s*(\d+)\s*years?'
    matches3 = re.findall(pattern3, text)
    
    # Pattern 4: Date ranges (e.g., "2020-2024", "Jan 2020 - Present")
    current_year = 2024
    date_patterns = [
        r'(\d{4})\s*[-–]\s*(?:present|current|\d{4})',
        r'(\d{4})\s*[-–]\s*(\d{4})',
        r'(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+(\d{4})\s*[-–]\s*(?:present|current)',
        r'(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+(\d{4})\s*[-–]\s*(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+(\d{4})'
    ]
    
    experience_years = []
    
    # Collect all explicit year mentions
    for matches in [matches1, matches2, matches3]:
        for match in matches:
            try:
                years = int(match)
                if 0 <= years <= 50:  # Reasonable range
                    experience_years.append(years)
            except ValueError:
                continue
    
    # Calculate experience from date ranges
    date_experience = []
    for pattern in date_patterns:
        matches = re.findall(pattern, text)
        for match in matches:
            try:
                if isinstance(match, tuple):
                    if len(match) == 2:
                        start_year, end_year = int(match[0]), int(match[1])
                        years = end_year - start_year
                    else:
                        start_year = int(match[0])
                        years = current_year - start_year
                else:
                    start_year = int(match)
                    years = current_year - start_year
                
                if 0 <= years <= 50:
                    date_experience.append(years)
            except (ValueError, IndexError):
                continue
    
    # Combine all experience indicators
    all_experience = experience_years + date_experience
    
    if all_experience:
        # Return the maximum reasonable experience found
        return max(all_experience)
    
    return 0

def extract_email_addresses(text):
    """Extract email addresses from text"""
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    return re.findall(email_pattern, text)

def extract_phone_numbers(text):
    """Extract phone numbers from text"""
    phone_patterns = [
        r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',  # US format
        r'\b\(\d{3}\)\s*\d{3}[-.]?\d{4}\b',  # (123) 456-7890
        r'\b\+\d{1,3}[-.\s]?\d{3,4}[-.\s]?\d{3,4}[-.\s]?\d{3,4}\b'  # International
    ]
    
    phone_numbers = []
    for pattern in phone_patterns:
        matches = re.findall(pattern, text)
        phone_numbers.extend(matches)
    
    return phone_numbers

def clean_skill_name(skill_name):
    """Clean and normalize skill names"""
    if not skill_name:
        return ""
    
    # Remove extra whitespace
    skill_name = re.sub(r'\s+', ' ', skill_name.strip())
    
    # Remove version numbers (e.g., "Python 3.8" -> "Python")
    skill_name = re.sub(r'\s+\d+(\.\d+)*$', '', skill_name)
    
    # Remove common suffixes
    suffixes_to_remove = ['.js', '.py', ' framework', ' library', ' language']
    for suffix in suffixes_to_remove:
        if skill_name.lower().endswith(suffix):
            skill_name = skill_name[:-len(suffix)]
    
    return skill_name.strip()

def extract_sections_from_cv(text):
    """Extract different sections from CV text"""
    if not text:
        return {}
    
    sections = {}
    text_lower = text.lower()
    
    # Common section headers
    section_patterns = {
        'experience': [
            r'(?:work\s+)?experience',
            r'professional\s+experience',
            r'employment\s+history',
            r'career\s+history'
        ],
        'education': [
            r'education',
            r'academic\s+background',
            r'qualifications'
        ],
        'skills': [
            r'skills',
            r'technical\s+skills',
            r'core\s+competencies',
            r'expertise'
        ],
        'projects': [
            r'projects',
            r'key\s+projects',
            r'notable\s+projects'
        ],
        'certifications': [
            r'certifications?',
            r'certificates?',
            r'professional\s+certifications?'
        ]
    }
    
    for section_name, patterns in section_patterns.items():
        for pattern in patterns:
            match = re.search(f'({pattern})', text_lower)
            if match:
                start_pos = match.start()
                # Find the end of this section (next section or end of text)
                next_section_pos = len(text)
                for other_section, other_patterns in section_patterns.items():
                    if other_section != section_name:
                        for other_pattern in other_patterns:
                            other_match = re.search(f'({other_pattern})', text_lower[start_pos + 50:])
                            if other_match:
                                next_section_pos = min(next_section_pos, start_pos + 50 + other_match.start())
                
                section_text = text[start_pos:next_section_pos].strip()
                sections[section_name] = section_text
                break
    
    return sections

def calculate_text_readability_score(text):
    """Calculate a simple readability score for the CV text"""
    if not text:
        return 0
    
    sentences = text.split('.')
    words = text.split()
    
    if len(sentences) == 0 or len(words) == 0:
        return 0
    
    avg_sentence_length = len(words) / len(sentences)
    
    # Simple scoring based on average sentence length
    if avg_sentence_length < 10:
        return 85  # Very readable
    elif avg_sentence_length < 15:
        return 75  # Good readability
    elif avg_sentence_length < 20:
        return 65  # Average readability
    else:
        return 50  # Poor readability

def extract_urls(text):
    """Extract URLs from text"""
    url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    return re.findall(url_pattern, text)

def remove_stopwords(text):
    """Remove stopwords from text"""
    try:
        stop_words = set(stopwords.words('english'))
        words = text.split()
        filtered_words = [word for word in words if word.lower() not in stop_words]
        return ' '.join(filtered_words)
    except:
        # If NLTK data is not available, return original text
        return text

def lemmatize_text(text):
    """Lemmatize text to reduce words to their base form"""
    try:
        lemmatizer = WordNetLemmatizer()
        words = text.split()
        lemmatized_words = [lemmatizer.lemmatize(word.lower()) for word in words]
        return ' '.join(lemmatized_words)
    except:
        # If NLTK data is not available, return original text
        return text.lower()