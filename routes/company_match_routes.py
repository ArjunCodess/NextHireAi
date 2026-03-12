"""
Company Match Routes - NumPy-Based Explainable Matching
Handles company match analysis with transparent scoring
"""

from flask import Blueprint, request, jsonify, session, render_template, redirect, url_for
import json
from data.database import get_db_connection
from data.company_match_data import get_all_roles, get_companies_for_role
from services.company_match_engine import CompanyMatchEngine
from routes.auth_routes import require_auth

company_match_bp = Blueprint('company_match', __name__)

@company_match_bp.route('/')
@require_auth
def index():
    """Company Match main page - role selection"""
    roles = get_all_roles()
    return render_template('company_match/index.html', roles=roles)

@company_match_bp.route('/analyze', methods=['POST'])
@require_auth
def analyze():
    """Analyze user's CV against companies for selected role"""
    try:
        data = request.get_json()
        selected_role = data.get('role')
        
        if not selected_role:
            return jsonify({
                'success': False,
                'error': 'Please select a job role'
            }), 400
        
        # Get user's active CV and skills
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT pcd.extracted_skills
            FROM parsed_cv_data pcd
            JOIN cv_uploads cu ON pcd.cv_upload_id = cu.id
            WHERE cu.user_id = ? AND cu.is_active = 1
            ORDER BY pcd.parsed_at DESC
            LIMIT 1
        ''', (session['user_id'],))
        
        cv_data = cursor.fetchone()
        conn.close()
        
        if not cv_data or not cv_data['extracted_skills']:
            return jsonify({
                'success': False,
                'error': 'No active CV found. Please upload your CV first.'
            }), 404
        
        # Parse skills from CV
        try:
            skills_data = json.loads(cv_data['extracted_skills'])
            # Extract skill names
            if isinstance(skills_data, list) and len(skills_data) > 0:
                if isinstance(skills_data[0], dict):
                    user_skills = [skill.get('skill_name', '') for skill in skills_data]
                else:
                    user_skills = skills_data
            else:
                user_skills = []
        except:
            user_skills = []
        
        if not user_skills:
            return jsonify({
                'success': False,
                'error': 'No skills found in your CV. Please upload a CV with your skills.'
            }), 400
        
        # Get companies for selected role
        companies_data = get_companies_for_role(selected_role)
        
        if not companies_data:
            return jsonify({
                'success': False,
                'error': f'No companies found for role: {selected_role}'
            }), 404
        
        # Initialize match engine
        match_engine = CompanyMatchEngine()
        
        # Calculate matches for all companies
        matches = []
        for company_data in companies_data:
            match_result = match_engine.calculate_company_match(user_skills, company_data)
            matches.append(match_result)
        
        # Sort by final score
        matches.sort(key=lambda x: x['final_score'], reverse=True)
        
        # Filter matches with score >= 50
        strong_matches = [m for m in matches if m['final_score'] >= 50]
        
        # If no strong matches, find alternative roles
        alternative_roles = []
        if not strong_matches:
            alternative_roles = match_engine.find_alternative_roles(user_skills, companies_data)
        
        return jsonify({
            'success': True,
            'selected_role': selected_role,
            'user_skills_count': len(user_skills),
            'matches': strong_matches if strong_matches else matches[:3],  # Show top 3 even if weak
            'has_strong_matches': len(strong_matches) > 0,
            'alternative_roles': alternative_roles,
            'total_companies_analyzed': len(companies_data)
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Analysis failed: {str(e)}'
        }), 500

@company_match_bp.route('/roles')
@require_auth
def get_roles():
    """Get all available roles"""
    try:
        roles = get_all_roles()
        return jsonify({
            'success': True,
            'roles': roles
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
