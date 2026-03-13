"""
Company Match Routes - NumPy-Based Explainable Matching
Handles company match analysis with transparent scoring
"""

from flask import Blueprint, request, jsonify, session, render_template, redirect, url_for
import json
from data.database import get_db_connection
from services.job_market_service import JobMarketService
from routes.auth_routes import require_auth

company_match_bp = Blueprint('company_match', __name__)

@company_match_bp.route('/')
@require_auth
def index():
    """Company Opportunity Match page."""
    return render_template('company_match/index.html')

@company_match_bp.route('/analyze', methods=['POST'])
@require_auth
def analyze():
    """Analyze user's CV against live company hiring opportunities."""
    try:
        data = request.get_json()
        selected_role = (data.get('role') or '').strip()
        location = (data.get('location') or 'United States').strip()
        limit = int(data.get('limit', 20))
        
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

        # Fetch live active jobs and build company-level match view
        jobs_service = JobMarketService()
        jobs_data = jobs_service.get_active_jobs(
            title=selected_role,
            location=location,
            offset=0,
            limit=max(5, min(25, limit))
        )

        if jobs_data.get('error'):
            return jsonify({
                'success': False,
                'error': jobs_data['error']
            }), 400

        jobs = jobs_data.get('jobs', [])
        if not jobs:
            return jsonify({
                'success': False,
                'error': 'No active jobs found for this role/location. Try a different search.'
            }), 404

        user_skill_set = [s.strip() for s in user_skills if isinstance(s, str) and s.strip()]
        company_map = {}

        for job in jobs:
            company = job.get('company') or 'Unknown Company'
            title = job.get('title', '')
            snippet = job.get('snippet', '')
            location_name = job.get('location', '')
            text_blob = f"{title} {snippet}".lower()

            matched = []
            for skill in user_skill_set:
                if skill.lower() in text_blob:
                    matched.append(skill)

            if company not in company_map:
                company_map[company] = {
                    'company_name': company,
                    'openings': 0,
                    'matched_skills': set(),
                    'locations': set(),
                    'sample_roles': [],
                    'sample_jobs': []
                }

            item = company_map[company]
            item['openings'] += 1
            item['matched_skills'].update(matched)
            if location_name:
                item['locations'].add(location_name)
            if title and len(item['sample_roles']) < 5 and title not in item['sample_roles']:
                item['sample_roles'].append(title)
            if len(item['sample_jobs']) < 3:
                item['sample_jobs'].append(job)

        matches = []
        total_skills = max(1, len(user_skill_set))
        for company_name, item in company_map.items():
            skill_coverage = len(item['matched_skills']) / total_skills
            opening_bonus = min(15, item['openings'] * 3)
            fit_score = round(min(95, skill_coverage * 80 + opening_bonus))

            matches.append({
                'company_name': company_name,
                'fit_score': fit_score,
                'openings': item['openings'],
                'matched_skills': sorted(list(item['matched_skills']))[:12],
                'locations': sorted(list(item['locations']))[:5],
                'sample_roles': item['sample_roles'],
                'sample_jobs': item['sample_jobs']
            })

        matches.sort(key=lambda x: (x['fit_score'], x['openings']), reverse=True)
        top_matches = matches[:10]

        avg_fit = round(sum(m['fit_score'] for m in top_matches) / max(1, len(top_matches)))
        
        return jsonify({
            'success': True,
            'selected_role': selected_role,
            'location': location,
            'user_skills_count': len(user_skills),
            'matches': top_matches,
            'summary': {
                'active_jobs_scanned': len(jobs),
                'companies_matched': len(top_matches),
                'average_fit_score': avg_fit,
                'source': jobs_data.get('source', 'active_jobs_api')
            }
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Analysis failed: {str(e)}'
        }), 500

@company_match_bp.route('/roles')
@require_auth
def get_roles():
    """Get popular role suggestions for company opportunity match."""
    try:
        roles = [
            'Software Engineer',
            'Data Engineer',
            'Data Scientist',
            'Product Manager',
            'Frontend Developer',
            'Backend Developer',
            'DevOps Engineer',
            'Cloud Architect',
            'Machine Learning Engineer',
            'Cyber Security Analyst'
        ]
        return jsonify({
            'success': True,
            'roles': roles
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
