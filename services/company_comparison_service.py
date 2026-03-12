"""
Company Comparison Service - Analyzes CV against multiple companies for a specific job role
Provides company-wise skill matching and readiness scores
"""

import json
from data.database import get_db_connection
from services.analysis_service import AnalysisService

class CompanyComparisonService:
    """Service for comparing CV against multiple companies for a job role"""
    
    def __init__(self):
        self.analysis_service = AnalysisService()
    
    def compare_companies_for_role(self, cv_upload_id, job_role_id):
        """
        Compare CV against all companies for a specific job role
        Returns detailed company-wise analysis with readiness scores
        """
        try:
            # Get CV data
            cv_data = self.analysis_service._get_cv_data(cv_upload_id)
            if not cv_data:
                raise Exception("CV data not found")
            
            # Get job role data
            job_role_data = self.analysis_service._get_job_role_data(job_role_id)
            if not job_role_data:
                raise Exception("Job role not found")
            
            # Get all companies that have preferences for this job role
            companies_data = self._get_companies_for_role(job_role_id)
            
            # Analyze CV against each company
            company_comparisons = []
            
            for company_data in companies_data:
                company_analysis = self._analyze_cv_for_company(
                    cv_data, job_role_data, company_data
                )
                company_comparisons.append(company_analysis)
            
            # Sort companies by readiness score (highest first)
            company_comparisons.sort(key=lambda x: x['company_readiness_score'], reverse=True)
            
            # Add rankings
            for i, company in enumerate(company_comparisons):
                company['rank'] = i + 1
            
            return {
                'success': True,
                'job_role': job_role_data,
                'cv_summary': {
                    'filename': cv_data['filename'],
                    'total_skills': len(cv_data['extracted_skills']),
                    'experience_years': cv_data['experience_years'],
                    'education_level': cv_data['education_level']
                },
                'company_comparisons': company_comparisons,
                'total_companies': len(company_comparisons),
                'best_match': company_comparisons[0] if company_comparisons else None
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _get_companies_for_role(self, job_role_id):
        """Get all companies that have skill preferences for the given job role"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # First try to get companies with skill preferences for this role
        cursor.execute('''
            SELECT DISTINCT c.*, 
                   COUNT(csp.skill_id) as total_preferred_skills
            FROM companies c
            JOIN company_skill_preferences csp ON c.id = csp.company_id
            WHERE csp.job_role_id = ?
            GROUP BY c.id
            ORDER BY c.company_name
        ''', (job_role_id,))
        
        companies = cursor.fetchall()
        
        # If no companies found with preferences for this role, get all companies
        if not companies:
            cursor.execute('''
                SELECT DISTINCT c.*, 0 as total_preferred_skills
                FROM companies c
                ORDER BY c.company_name
            ''')
            companies = cursor.fetchall()
        
        conn.close()
        
        companies_data = []
        for company in companies:
            company_data = self.analysis_service._get_company_data(company['id'], job_role_id)
            if company_data:
                company_data['total_preferred_skills'] = company['total_preferred_skills']
                companies_data.append(company_data)
            else:
                # If no company data found, create a basic company entry with empty preferences
                companies_data.append({
                    'id': company['id'],
                    'company_name': company['company_name'],
                    'industry': company['industry'],
                    'company_size': company['company_size'],
                    'tech_stack_focus': json.loads(company['tech_stack_focus']) if company['tech_stack_focus'] else [],
                    'skill_preferences': [],
                    'total_preferred_skills': 0
                })
        
        return companies_data
    
    def _analyze_cv_for_company(self, cv_data, job_role_data, company_data):
        """Analyze CV against a specific company's requirements"""
        
        # Get CV skills lookup
        cv_skills = cv_data['extracted_skills']
        cv_skill_lookup = {skill['skill_name'].lower(): skill for skill in cv_skills}
        
        # Get company skill preferences
        company_preferences = company_data['skill_preferences']
        
        # Handle case where company has no skill preferences for this role
        if not company_preferences:
            return {
                'company_id': company_data['id'],
                'company_name': company_data['company_name'],
                'industry': company_data['industry'],
                'company_size': company_data['company_size'],
                'tech_stack_focus': company_data['tech_stack_focus'],
                'company_readiness_score': 0.0,
                'basic_readiness_score': 0.0,
                'weighted_readiness_score': 0.0,
                'priority_score': 0.0,
                'readiness_level': 'No Requirements',
                'total_skills_required': 0,
                'matched_skills_count': 0,
                'missing_skills_count': 0,
                'matched_skills': [],
                'missing_skills': [],
                'skill_breakdown': {
                    'high_priority': {'matched': 0, 'missing': 0, 'total': 0},
                    'medium_priority': {'matched': 0, 'missing': 0, 'total': 0},
                    'low_priority': {'matched': 0, 'missing': 0, 'total': 0}
                }
            }
        
        # Analyze skill matching
        matched_skills = []
        missing_skills = []
        total_company_skills = len(company_preferences)
        
        for preference in company_preferences:
            skill_name = preference['skill_name']
            preference_weight = preference['preference_weight']
            priority_level = preference['priority_level']
            
            if skill_name.lower() in cv_skill_lookup:
                cv_skill = cv_skill_lookup[skill_name.lower()]
                matched_skills.append({
                    'skill_name': skill_name,
                    'category': preference['category'],
                    'cv_confidence': cv_skill['confidence_score'],
                    'company_preference_weight': preference_weight,
                    'priority_level': priority_level,
                    'match_strength': cv_skill['confidence_score'] * preference_weight
                })
            else:
                missing_skills.append({
                    'skill_name': skill_name,
                    'category': preference['category'],
                    'company_preference_weight': preference_weight,
                    'priority_level': priority_level
                })
        
        # Calculate company readiness score
        matched_count = len(matched_skills)
        company_readiness_score = (matched_count / total_company_skills * 100) if total_company_skills > 0 else 0
        
        # Calculate weighted score (considering preference weights)
        total_weight = sum(pref['preference_weight'] for pref in company_preferences)
        matched_weight = sum(skill['match_strength'] for skill in matched_skills)
        weighted_readiness_score = (matched_weight / total_weight * 100) if total_weight > 0 else 0
        
        # Use the higher of the two scores for better representation
        final_readiness_score = max(company_readiness_score, weighted_readiness_score)
        
        # Categorize skills by priority
        high_priority_matched = [s for s in matched_skills if s['priority_level'] == 'High']
        medium_priority_matched = [s for s in matched_skills if s['priority_level'] == 'Medium']
        low_priority_matched = [s for s in matched_skills if s['priority_level'] == 'Low']
        
        high_priority_missing = [s for s in missing_skills if s['priority_level'] == 'High']
        medium_priority_missing = [s for s in missing_skills if s['priority_level'] == 'Medium']
        low_priority_missing = [s for s in missing_skills if s['priority_level'] == 'Low']
        
        # Calculate priority-based score
        priority_score = self._calculate_priority_score(
            high_priority_matched, medium_priority_matched, low_priority_matched,
            high_priority_missing, medium_priority_missing, low_priority_missing
        )
        
        # Determine readiness level
        readiness_level = self._determine_readiness_level(final_readiness_score)
        
        return {
            'company_id': company_data['id'],
            'company_name': company_data['company_name'],
            'industry': company_data['industry'],
            'company_size': company_data['company_size'],
            'tech_stack_focus': company_data['tech_stack_focus'],
            'company_readiness_score': round(final_readiness_score, 2),
            'basic_readiness_score': round(company_readiness_score, 2),
            'weighted_readiness_score': round(weighted_readiness_score, 2),
            'priority_score': round(priority_score, 2),
            'readiness_level': readiness_level,
            'total_skills_required': total_company_skills,
            'matched_skills_count': matched_count,
            'missing_skills_count': len(missing_skills),
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'skill_breakdown': {
                'high_priority': {
                    'matched': len(high_priority_matched),
                    'missing': len(high_priority_missing),
                    'total': len(high_priority_matched) + len(high_priority_missing)
                },
                'medium_priority': {
                    'matched': len(medium_priority_matched),
                    'missing': len(medium_priority_missing),
                    'total': len(medium_priority_matched) + len(medium_priority_missing)
                },
                'low_priority': {
                    'matched': len(low_priority_matched),
                    'missing': len(low_priority_missing),
                    'total': len(low_priority_matched) + len(low_priority_missing)
                }
            }
        }
    
    def _calculate_priority_score(self, high_matched, medium_matched, low_matched,
                                 high_missing, medium_missing, low_missing):
        """Calculate priority-weighted score"""
        
        # Weights for different priority levels
        high_weight = 3.0
        medium_weight = 2.0
        low_weight = 1.0
        
        # Calculate matched points
        matched_points = (
            len(high_matched) * high_weight +
            len(medium_matched) * medium_weight +
            len(low_matched) * low_weight
        )
        
        # Calculate total possible points
        total_points = (
            (len(high_matched) + len(high_missing)) * high_weight +
            (len(medium_matched) + len(medium_missing)) * medium_weight +
            (len(low_matched) + len(low_missing)) * low_weight
        )
        
        return (matched_points / total_points * 100) if total_points > 0 else 0
    
    def _determine_readiness_level(self, score):
        """Determine readiness level based on score"""
        if score >= 80:
            return 'Excellent'
        elif score >= 65:
            return 'Good'
        elif score >= 50:
            return 'Fair'
        elif score >= 30:
            return 'Needs Improvement'
        else:
            return 'Poor'
    
    def get_company_skill_details(self, company_id, job_role_id):
        """Get detailed skill requirements for a specific company and role"""
        try:
            company_data = self.analysis_service._get_company_data(company_id, job_role_id)
            if not company_data:
                raise Exception("Company data not found")
            
            # Group skills by category and priority
            skills_by_category = {}
            skills_by_priority = {'High': [], 'Medium': [], 'Low': []}
            
            for preference in company_data['skill_preferences']:
                category = preference['category']
                priority = preference['priority_level']
                
                if category not in skills_by_category:
                    skills_by_category[category] = []
                
                skill_info = {
                    'skill_name': preference['skill_name'],
                    'preference_weight': preference['preference_weight'],
                    'priority_level': priority
                }
                
                skills_by_category[category].append(skill_info)
                skills_by_priority[priority].append(skill_info)
            
            return {
                'success': True,
                'company': company_data,
                'skills_by_category': skills_by_category,
                'skills_by_priority': skills_by_priority,
                'total_skills': len(company_data['skill_preferences'])
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }