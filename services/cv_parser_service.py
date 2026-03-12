"""
CV Parser Service - Extracts structured data from uploaded CVs
Handles PDF and DOCX files with AI-powered skill extraction via OpenRouter
"""

import PyPDF2
import docx
import re
import json
from data.database import get_db_connection
from services.openrouter_cv_service import OpenRouterCVService


class CVParserService:
    """Service for parsing and extracting structured data from CVs using AI"""
    
    def __init__(self):
        self.ai_service = OpenRouterCVService()
        
    def extract_text_from_pdf(self, file_path):
        """Extract text content from PDF file"""
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    def extract_text_from_docx(self, file_path):
        """Extract text content from DOCX file"""
        try:
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"Error extracting text from DOCX: {str(e)}")
    
    def extract_text_from_file(self, file_path):
        """Extract text from supported file formats"""
        file_extension = file_path.lower().split('.')[-1]
        
        if file_extension == 'pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_extension in ['docx', 'doc']:
            return self.extract_text_from_docx(file_path)
        else:
            raise Exception(f"Unsupported file format: {file_extension}")
    
    def parse_cv(self, file_path, cv_upload_id):
        """Main method to parse CV using OpenRouter AI"""
        try:
            # Extract raw text from file (still uses PyPDF2/docx for text extraction)
            raw_text = self.extract_text_from_file(file_path)
            
            if not raw_text or len(raw_text.strip()) < 100:
                raise Exception("CV text is too short or empty. Please upload a valid CV.")
            
            # Use OpenRouter AI to extract all structured data
            ai_result = self.ai_service.parse_cv_with_ai(raw_text)
            
            if not ai_result['success']:
                raise Exception(f"AI parsing failed: {ai_result.get('error', 'Unknown error')}")
            
            extracted_skills = ai_result['extracted_skills']
            experience_years = ai_result['experience_years']
            education_level = ai_result['education_level']
            certifications = ai_result['certifications']
            projects = ai_result['projects']
            tools_technologies = ai_result['tools_technologies']
            
            # Store in database
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO parsed_cv_data 
                (cv_upload_id, raw_text, extracted_skills, experience_years, 
                 education_level, certifications, projects, tools_technologies)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                cv_upload_id,
                raw_text,
                json.dumps(extracted_skills),
                experience_years,
                education_level,
                json.dumps(certifications),
                json.dumps(projects),
                json.dumps(tools_technologies)
            ))
            
            conn.commit()
            conn.close()
            
            return {
                'success': True,
                'extracted_skills': extracted_skills,
                'experience_years': experience_years,
                'education_level': education_level,
                'certifications': certifications,
                'projects': projects,
                'tools_technologies': tools_technologies,
                'skill_count': len(extracted_skills),
                'text_length': len(raw_text)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_parsed_cv_data(self, cv_upload_id):
        """Retrieve parsed CV data from database"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM parsed_cv_data 
            WHERE cv_upload_id = ? 
            ORDER BY parsed_at DESC 
            LIMIT 1
        ''', (cv_upload_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'id': result['id'],
                'cv_upload_id': result['cv_upload_id'],
                'raw_text': result['raw_text'],
                'extracted_skills': json.loads(result['extracted_skills']),
                'experience_years': result['experience_years'],
                'education_level': result['education_level'],
                'certifications': json.loads(result['certifications']),
                'projects': json.loads(result['projects']),
                'tools_technologies': json.loads(result['tools_technologies']),
                'parsed_at': result['parsed_at']
            }
        
        return None