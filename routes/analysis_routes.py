"""
Analysis routes for CV job matching and skill gap analysis
Handles job role analysis and company matching
"""

from flask import Blueprint, request, jsonify, session, render_template, redirect, url_for
import json
from data.database import get_db_connection
from services.analysis_service import AnalysisService
from services.career_growth_service import CareerGrowthService
from routes.auth_routes import require_auth

analysis_bp = Blueprint('analysis', __name__)

@analysis_bp.route('/job-roles')
@require_auth
def get_job_roles():
    """Get all available job roles"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT jr.*, COUNT(jrs.skill_id) as required_skills_count
            FROM job_roles jr
            LEFT JOIN job_role_skills jrs ON jr.id = jrs.job_role_id
            GROUP BY jr.id
            ORDER BY jr.role_category, jr.role_name
        ''')
        
        roles = cursor.fetchall()
        conn.close()
        
        job_roles = []
        for role in roles:
            job_roles.append({
                'id': role['id'],
                'role_name': role['role_name'],
                'role_category': role['role_category'],
                'experience_level': role['experience_level'],
                'description': role['description'],
                'required_skills_count': role['required_skills_count']
            })
        
        return jsonify({
            'success': True,
            'job_roles': job_roles
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to retrieve job roles: {str(e)}'
        }), 500

@analysis_bp.route('/companies')
@require_auth
def get_companies():
    """Get all available companies"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT c.*, COUNT(DISTINCT csp.job_role_id) as supported_roles_count
            FROM companies c
            LEFT JOIN company_skill_preferences csp ON c.id = csp.company_id
            GROUP BY c.id
            ORDER BY c.company_name
        ''')
        
        companies = cursor.fetchall()
        conn.close()
        
        company_list = []
        for company in companies:
            company_list.append({
                'id': company['id'],
                'company_name': company['company_name'],
                'industry': company['industry'],
                'company_size': company['company_size'],
                'tech_stack_focus': json.loads(company['tech_stack_focus']) if company['tech_stack_focus'] else [],
                'supported_roles_count': company['supported_roles_count']
            })
        
        return jsonify({
            'success': True,
            'companies': company_list
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to retrieve companies: {str(e)}'
        }), 500

@analysis_bp.route('/analyze', methods=['POST'])
@require_auth
def analyze_cv():
    """Analyze CV against a job role and optionally a company"""
    try:
        data = request.get_json()
        job_role_id = data.get('job_role_id')
        company_id = data.get('company_id')  # Optional
        
        if not job_role_id:
            return jsonify({
                'success': False,
                'error': 'Job role ID is required'
            }), 400
        
        # Get user's active CV
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id FROM cv_uploads 
            WHERE user_id = ? AND is_active = 1
            ORDER BY upload_date DESC
            LIMIT 1
        ''', (session['user_id'],))
        
        active_cv = cursor.fetchone()
        conn.close()
        
        if not active_cv:
            return jsonify({
                'success': False,
                'error': 'No active CV found. Please upload a CV first.'
            }), 400
        
        cv_upload_id = active_cv['id']
        
        # Perform analysis
        analysis_service = AnalysisService()
        result = analysis_service.analyze_cv_for_job_role(cv_upload_id, job_role_id, company_id)
        
        if not result['success']:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
        return jsonify({
            'success': True,
            'analysis': result
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Analysis failed: {str(e)}'
        }), 500

@analysis_bp.route('/skill-gap/<int:analysis_id>')
@require_auth
def get_skill_gap_analysis(analysis_id):
    """Get detailed skill gap analysis for a completed analysis"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Verify analysis belongs to user and get data
        cursor.execute('''
            SELECT car.*, jr.role_name, c.company_name, cu.original_filename
            FROM cv_analysis_results car
            JOIN cv_uploads cu ON car.cv_upload_id = cu.id
            JOIN job_roles jr ON car.job_role_id = jr.id
            LEFT JOIN companies c ON car.company_id = c.id
            WHERE car.id = ? AND cu.user_id = ?
        ''', (analysis_id, session['user_id']))
        
        analysis = cursor.fetchone()
        
        if not analysis:
            conn.close()
            return jsonify({
                'success': False,
                'error': 'Analysis not found'
            }), 404
        
        # Parse JSON fields
        matched_skills = json.loads(analysis['matched_skills']) if analysis['matched_skills'] else []
        missing_skills = json.loads(analysis['missing_skills']) if analysis['missing_skills'] else []
        partial_skills = json.loads(analysis['partial_skills']) if analysis['partial_skills'] else []
        
        # Get skill categories breakdown
        skill_categories = {}
        
        for skill in matched_skills + missing_skills + partial_skills:
            category = skill.get('category', 'Other')
            if category not in skill_categories:
                skill_categories[category] = {
                    'matched': 0,
                    'missing': 0,
                    'partial': 0,
                    'total': 0
                }
        
        for skill in matched_skills:
            category = skill.get('category', 'Other')
            skill_categories[category]['matched'] += 1
            skill_categories[category]['total'] += 1
        
        for skill in missing_skills:
            category = skill.get('category', 'Other')
            skill_categories[category]['missing'] += 1
            skill_categories[category]['total'] += 1
        
        for skill in partial_skills:
            category = skill.get('category', 'Other')
            skill_categories[category]['partial'] += 1
            skill_categories[category]['total'] += 1
        
        # Calculate category completion percentages
        for category_data in skill_categories.values():
            total = category_data['total']
            if total > 0:
                category_data['completion_percentage'] = round(
                    (category_data['matched'] + category_data['partial'] * 0.5) / total * 100, 2
                )
            else:
                category_data['completion_percentage'] = 0
        
        conn.close()
        
        skill_gap_data = {
            'analysis_id': analysis_id,
            'job_role': analysis['role_name'],
            'company': analysis['company_name'],
            'cv_filename': analysis['original_filename'],
            'overall_match': analysis['overall_match_percentage'],
            'skill_match': analysis['skill_match_percentage'],
            'experience_match': analysis['experience_match_percentage'],
            'ats_score': analysis['ats_compatibility_score'],
            'analysis_date': analysis['analysis_date'],
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'partial_skills': partial_skills,
            'skill_categories': skill_categories,
            'summary': {
                'total_required_skills': len(matched_skills) + len(missing_skills) + len(partial_skills),
                'matched_count': len(matched_skills),
                'missing_count': len(missing_skills),
                'partial_count': len(partial_skills),
                'completion_rate': round(len(matched_skills) / (len(matched_skills) + len(missing_skills) + len(partial_skills)) * 100, 2) if (len(matched_skills) + len(missing_skills) + len(partial_skills)) > 0 else 0
            }
        }
        
        return jsonify({
            'success': True,
            'skill_gap': skill_gap_data
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to retrieve skill gap analysis: {str(e)}'
        }), 500



@analysis_bp.route('/compare-roles', methods=['POST'])
@require_auth
def compare_job_roles():
    """Compare CV against multiple job roles"""
    try:
        data = request.get_json()
        job_role_ids = data.get('job_role_ids', [])
        
        if not job_role_ids or len(job_role_ids) < 2:
            return jsonify({
                'success': False,
                'error': 'At least 2 job roles are required for comparison'
            }), 400
        
        if len(job_role_ids) > 5:
            return jsonify({
                'success': False,
                'error': 'Maximum 5 job roles can be compared at once'
            }), 400
        
        # Get user's active CV
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id FROM cv_uploads 
            WHERE user_id = ? AND is_active = 1
            ORDER BY upload_date DESC
            LIMIT 1
        ''', (session['user_id'],))
        
        active_cv = cursor.fetchone()
        conn.close()
        
        if not active_cv:
            return jsonify({
                'success': False,
                'error': 'No active CV found. Please upload a CV first.'
            }), 400
        
        cv_upload_id = active_cv['id']
        
        # Analyze CV against each job role
        analysis_service = AnalysisService()
        comparisons = []
        
        for job_role_id in job_role_ids:
            result = analysis_service.analyze_cv_for_job_role(cv_upload_id, job_role_id)
            
            if result['success']:
                comparisons.append({
                    'job_role_id': job_role_id,
                    'job_role_name': result['job_role']['role_name'],
                    'job_role_category': result['job_role']['role_category'],
                    'experience_level': result['job_role']['experience_level'],
                    'overall_match': result['overall_match_percentage'],
                    'skill_match': result['skill_analysis']['skill_match_percentage'],
                    'experience_match': result['experience_analysis']['experience_match_percentage'],
                    'ats_score': result['ats_compatibility_score']['ats_compatibility_score'],
                    'matched_skills_count': len(result['skill_analysis']['matched_skills']),
                    'missing_skills_count': len(result['skill_analysis']['missing_skills']),
                    'mandatory_skills_met': result['skill_analysis']['mandatory_skills_met']
                })
        
        # Sort by overall match percentage
        comparisons.sort(key=lambda x: x['overall_match'], reverse=True)
        
        # Add ranking
        for i, comparison in enumerate(comparisons):
            comparison['rank'] = i + 1
        
        return jsonify({
            'success': True,
            'comparison': {
                'cv_id': cv_upload_id,
                'compared_roles': comparisons,
                'best_match': comparisons[0] if comparisons else None,
                'comparison_date': datetime.now().isoformat()
            }
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Role comparison failed: {str(e)}'
        }), 500

@analysis_bp.route('/ats-optimization/<int:analysis_id>')
@require_auth
def get_ats_optimization(analysis_id):
    """Get ATS optimization recommendations"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get analysis data
        cursor.execute('''
            SELECT car.*, jr.role_name, cu.original_filename, pcd.raw_text
            FROM cv_analysis_results car
            JOIN cv_uploads cu ON car.cv_upload_id = cu.id
            JOIN job_roles jr ON car.job_role_id = jr.id
            JOIN parsed_cv_data pcd ON cu.id = pcd.cv_upload_id
            WHERE car.id = ? AND cu.user_id = ?
        ''', (analysis_id, session['user_id']))
        
        analysis = cursor.fetchone()
        
        if not analysis:
            conn.close()
            return jsonify({
                'success': False,
                'error': 'Analysis not found'
            }), 404
        
        # Get job role required skills for keyword analysis
        cursor.execute('''
            SELECT st.skill_name, jrs.importance_weight
            FROM job_role_skills jrs
            JOIN skills_taxonomy st ON jrs.skill_id = st.id
            WHERE jrs.job_role_id = ?
            ORDER BY jrs.importance_weight DESC
        ''', (analysis['job_role_id'],))
        
        required_skills = cursor.fetchall()
        conn.close()
        
        # Analyze keyword density
        cv_text = analysis['raw_text'].lower()
        keyword_analysis = {}
        
        for skill in required_skills:
            skill_name = skill['skill_name'].lower()
            count = cv_text.count(skill_name)
            keyword_analysis[skill['skill_name']] = {
                'count': count,
                'importance_weight': skill['importance_weight'],
                'present': count > 0
            }
        
        # Generate specific recommendations
        recommendations = []
        
        # Keyword density recommendations
        missing_keywords = [skill for skill, data in keyword_analysis.items() if not data['present'] and data['importance_weight'] > 0.7]
        if missing_keywords:
            recommendations.append({
                'category': 'Keywords',
                'priority': 'High',
                'title': 'Add Missing High-Priority Keywords',
                'description': f'Include these important keywords in your CV: {", ".join(missing_keywords[:5])}',
                'impact': 'Improves ATS keyword matching by 15-25%'
            })
        
        # Format recommendations
        if analysis['ats_compatibility_score'] < 70:
            recommendations.append({
                'category': 'Format',
                'priority': 'Medium',
                'title': 'Improve CV Structure',
                'description': 'Use clear section headers like "Experience", "Skills", "Education"',
                'impact': 'Improves ATS parsing accuracy by 10-15%'
            })
        
        # Content recommendations
        if len(analysis['raw_text'].split()) < 300:
            recommendations.append({
                'category': 'Content',
                'priority': 'Medium',
                'title': 'Expand CV Content',
                'description': 'Add more detailed descriptions of your experience and projects',
                'impact': 'Provides more context for ATS analysis'
            })
        
        ats_optimization = {
            'analysis_id': analysis_id,
            'current_ats_score': analysis['ats_compatibility_score'],
            'job_role': analysis['role_name'],
            'cv_filename': analysis['original_filename'],
            'keyword_analysis': keyword_analysis,
            'recommendations': recommendations,
            'optimization_potential': {
                'current_score': analysis['ats_compatibility_score'],
                'potential_score': min(100, analysis['ats_compatibility_score'] + len(recommendations) * 8),
                'improvement_areas': len(recommendations)
            }
        }
        
        return jsonify({
            'success': True,
            'ats_optimization': ats_optimization
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to generate ATS optimization: {str(e)}'
        }), 500

@analysis_bp.route('/compare-companies', methods=['POST'])
@require_auth
def compare_companies():
    """Compare CV against multiple companies for a specific job role"""
    try:
        data = request.get_json()
        job_role_id = data.get('job_role_id')
        
        if not job_role_id:
            return jsonify({
                'success': False,
                'error': 'Job role ID is required'
            }), 400
        
        # Get user's active CV
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id FROM cv_uploads 
            WHERE user_id = ? AND is_active = 1
            ORDER BY upload_date DESC
            LIMIT 1
        ''', (session['user_id'],))
        
        active_cv = cursor.fetchone()
        conn.close()
        
        if not active_cv:
            return jsonify({
                'success': False,
                'error': 'No active CV found. Please upload a CV first.'
            }), 400
        
        cv_upload_id = active_cv['id']
        
        # Perform company comparison
        from services.company_comparison_service import CompanyComparisonService
        comparison_service = CompanyComparisonService()
        result = comparison_service.compare_companies_for_role(cv_upload_id, job_role_id)
        
        if not result['success']:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
        return jsonify({
            'success': True,
            'comparison': result
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Company comparison failed: {str(e)}'
        }), 500

@analysis_bp.route('/company-details/<int:company_id>/<int:job_role_id>')
@require_auth
def get_company_skill_details(company_id, job_role_id):
    """Get detailed skill requirements for a specific company and role"""
    try:
        from services.company_comparison_service import CompanyComparisonService
        comparison_service = CompanyComparisonService()
        result = comparison_service.get_company_skill_details(company_id, job_role_id)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get company details: {str(e)}'
        }), 500
@analysis_bp.route('/compare-companies-page')
@require_auth
def compare_companies_page():
    """Company comparison page"""
    return render_template('analysis/company_comparison.html')

@analysis_bp.route('/history')
@require_auth
def get_analysis_history():
    """Get user's analysis history"""
    try:
        limit = request.args.get('limit', 20, type=int)
        
        analysis_service = AnalysisService()
        history = analysis_service.get_user_cv_analyses(session['user_id'], limit)
        
        return jsonify({
            'success': True,
            'analysis_history': history
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to retrieve analysis history: {str(e)}'
        }), 500

@analysis_bp.route('/career-growth-analytics')
@require_auth
def career_growth_analytics():
    """Career Growth Analytics page"""
    return render_template('career_growth/career_growth_analytics.html')


@analysis_bp.route('/active-jobs')
@require_auth
def active_jobs_page():
    """Active Jobs Finder page."""
    return render_template('analysis/active_jobs.html')

@analysis_bp.route('/api/market-roles')
@require_auth
def get_market_roles():
    """Get list of available roles for career growth analytics"""
    try:
        from services.career_growth_service import CareerGrowthService
        service = CareerGrowthService()
        roles = service.get_available_roles()
        
        return jsonify({
            'success': True,
            'roles': roles
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@analysis_bp.route('/api/career-growth-data')
@require_auth
def get_career_growth_data():
    """Get real-time market data for career growth analytics"""
    try:
        role_name = request.args.get('role', 'Data Scientist')
        user_id = session.get('user_id')
        
        from services.career_growth_service import CareerGrowthService
        service = CareerGrowthService()
        market_data = service.get_market_data(role_name, user_id)
        
        return jsonify({
            'success': True,
            'data': market_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@analysis_bp.route('/api/live-market-data')
@require_auth
def get_live_market_data():
    """Get live job market data for a specific role"""
    try:
        role = request.args.get('role', 'Software Engineer')
        country = request.args.get('country', 'in')

        from services.job_market_service import JobMarketService
        service = JobMarketService()
        data = service.get_live_market_data(role, country)

        return jsonify({
            'success': True,
            'data': data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@analysis_bp.route('/api/active-jobs')
@require_auth
def get_active_jobs():
    """Search active jobs using RapidAPI Active Jobs DB."""
    try:
        title = request.args.get('title', '').strip()
        location = request.args.get('location', 'United States').strip()
        offset = request.args.get('offset', 0, type=int)
        limit = request.args.get('limit', 10, type=int)

        if not title:
            return jsonify({
                'success': False,
                'error': 'Job title is required'
            }), 400

        from services.job_market_service import JobMarketService
        service = JobMarketService()
        data = service.get_active_jobs(title=title, location=location, offset=offset, limit=limit)

        if data.get('error'):
            return jsonify({
                'success': False,
                'error': data['error']
            }), 500

        # Blend active jobs with CV skills to rank company opportunity fit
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

        user_skills = []
        if cv_data and cv_data['extracted_skills']:
            try:
                skills_data = json.loads(cv_data['extracted_skills'])
                if isinstance(skills_data, list):
                    for skill in skills_data:
                        if isinstance(skill, dict):
                            name = (skill.get('skill_name') or '').strip()
                            if name:
                                user_skills.append(name)
                        elif isinstance(skill, str) and skill.strip():
                            user_skills.append(skill.strip())
            except Exception:
                user_skills = []

        company_rankings = []
        jobs = data.get('jobs', [])
        if jobs:
            skill_pool = list({s.lower() for s in user_skills if isinstance(s, str) and s.strip()})
            company_map = {}
            for job in jobs:
                company = job.get('company') or 'Unknown Company'
                text_blob = f"{job.get('title', '')} {job.get('snippet', '')}".lower()
                matched = [s for s in skill_pool if s in text_blob]

                if company not in company_map:
                    company_map[company] = {
                        'company_name': company,
                        'openings': 0,
                        'matched_skills': set(),
                        'locations': set(),
                        'sample_roles': []
                    }

                item = company_map[company]
                item['openings'] += 1
                item['matched_skills'].update(matched)
                if job.get('location'):
                    item['locations'].add(job['location'])
                if job.get('title') and len(item['sample_roles']) < 4 and job['title'] not in item['sample_roles']:
                    item['sample_roles'].append(job['title'])

            total_skills = max(1, len(skill_pool))
            for _, item in company_map.items():
                skill_score = (len(item['matched_skills']) / total_skills) * 75
                openings_score = min(25, item['openings'] * 4)
                fit_score = int(round(min(95, skill_score + openings_score)))

                company_rankings.append({
                    'company_name': item['company_name'],
                    'fit_score': fit_score,
                    'openings': item['openings'],
                    'matched_skills': sorted(list(item['matched_skills']))[:10],
                    'locations': sorted(list(item['locations']))[:4],
                    'sample_roles': item['sample_roles']
                })

            company_rankings.sort(key=lambda x: (x['fit_score'], x['openings']), reverse=True)

        return jsonify({
            'success': True,
            'data': {
                **data,
                'user_skills_count': len(user_skills),
                'company_rankings': company_rankings[:10]
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

        
@analysis_bp.route('/api/skill-details')
@require_auth
def get_skill_details():
    """Get detailed information about a specific skill"""
    try:
        skill_name = request.args.get('skill')
        if not skill_name:
            return jsonify({'success': False, 'error': 'Skill name required'}), 400
            
        from services.career_growth_service import CareerGrowthService
        service = CareerGrowthService()
        details = service.get_skill_details(skill_name)
        
        return jsonify({
            'success': True,
            'details': details
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@analysis_bp.route('/api/company-salaries-by-level')
@require_auth
def get_company_salaries_by_level():
    """Get company salary data for specific experience level"""
    try:
        role = request.args.get('role', 'Data Scientist')
        experience_level = request.args.get('level', 'mid')
        
        from services.career_growth_service import CareerGrowthService
        service = CareerGrowthService()
        company_salaries = service.get_company_salaries_for_level(role, experience_level)
        
        return jsonify({
            'success': True,
            'company_salaries': company_salaries,
            'experience_level': experience_level,
            'role': role
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@analysis_bp.route('/api/cv-status')
@require_auth
def get_cv_status():
    """Diagnostic endpoint to check CV upload and parsing status"""
    try:
        from data.database import get_db_connection
        user_id = session.get('user_id')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check CV uploads
        cursor.execute('''
            SELECT id, filename, upload_date, is_active 
            FROM cv_uploads 
            WHERE user_id = ?
            ORDER BY upload_date DESC
        ''', (user_id,))
        cvs = cursor.fetchall()
        
        # Check parsed data
        cursor.execute('''
            SELECT cu.id, cu.filename, pcd.id as parsed_id,
                   LENGTH(pcd.raw_text) as text_length,
                   pcd.extracted_skills,
                   pcd.experience_years
            FROM cv_uploads cu
            LEFT JOIN parsed_cv_data pcd ON cu.id = pcd.cv_upload_id
            WHERE cu.user_id = ?
            ORDER BY cu.upload_date DESC
        ''', (user_id,))
        parsed = cursor.fetchall()
        
        conn.close()
        
        return jsonify({
            'success': True,
            'user_id': user_id,
            'cv_count': len(cvs),
            'cvs': [dict(cv) for cv in cvs],
            'parsed_data': [dict(p) for p in parsed]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@analysis_bp.route('/api/hiring-readiness')
@require_auth
def get_hiring_readiness():
    """Get dynamic hiring readiness score based on user's latest CV"""
    try:
        from services.hiring_readiness_service import HiringReadinessService
        from data.database import get_db_connection
        import json
        
        user_id = session.get('user_id')
        target_role = request.args.get('role', 'Data Scientist')
        
        print(f"\n{'='*50}")
        print(f"HIRING READINESS REQUEST")
        print(f"{'='*50}")
        print(f"User ID: {user_id}")
        print(f"Target Role: {target_role}")
        
        if not user_id:
            print("❌ ERROR: No user_id in session")
            return jsonify({
                'success': False,
                'error': 'Not authenticated'
            }), 401
        
        # Get user's latest CV and parsed data
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # First check if user has any CVs
        cursor.execute('''
            SELECT COUNT(*) as count FROM cv_uploads 
            WHERE user_id = ? AND is_active = 1
        ''', (user_id,))
        result = cursor.fetchone()
        cv_count = result['count'] if result else 0
        print(f"✓ Active CVs for user: {cv_count}")
        
        if cv_count == 0:
            conn.close()
            print("⚠ No active CVs found - returning default scores\n")
            return jsonify({
                'success': True,
                'readiness_data': {
                    'current_readiness': 0,
                    'projected_readiness': 0,
                    'competitiveness': 'Low',
                    'projected_competitiveness': 'Low',
                    'breakdown': {
                        'skill_match': 0,
                        'ats_compatibility': 0,
                        'experience_alignment': 0,
                        'resume_completeness': 0
                    },
                    'improvements': ['Upload your CV to get personalized readiness score'],
                    'has_improvements': True,
                    'has_cv': False
                }
            })
        
        cursor.execute('''
            SELECT 
                cu.id as cv_id,
                cu.filename,
                cu.upload_date,
                pcd.raw_text,
                pcd.extracted_skills,
                pcd.experience_years,
                pcd.projects,
                pcd.certifications
            FROM cv_uploads cu
            LEFT JOIN parsed_cv_data pcd ON cu.id = pcd.cv_upload_id
            WHERE cu.user_id = ? AND cu.is_active = 1
            ORDER BY cu.upload_date DESC
            LIMIT 1
        ''', (user_id,))
        
        latest_cv = cursor.fetchone()
        conn.close()
        
        if not latest_cv:
            print("❌ ERROR: CV query returned None despite count > 0\n")
            return jsonify({
                'success': False,
                'error': 'CV data inconsistency detected'
            }), 500
        
        print(f"✓ CV ID: {latest_cv['cv_id']}")
        print(f"✓ CV Filename: {latest_cv['filename']}")
        print(f"✓ Upload Date: {latest_cv['upload_date']}")
        print(f"✓ Has Raw Text: {bool(latest_cv['raw_text'])}")
        
        if latest_cv['raw_text']:
            print(f"✓ Raw Text Length: {len(latest_cv['raw_text'])} characters")
        
        if not latest_cv['raw_text']:
            print("⚠ WARNING: CV found but no raw_text - CV may not be parsed yet\n")
            return jsonify({
                'success': True,
                'readiness_data': {
                    'current_readiness': 0,
                    'projected_readiness': 0,
                    'competitiveness': 'Low',
                    'projected_competitiveness': 'Low',
                    'breakdown': {
                        'skill_match': 0,
                        'ats_compatibility': 0,
                        'experience_alignment': 0,
                        'resume_completeness': 0
                    },
                    'improvements': ['CV is being processed. Please refresh in a moment.'],
                    'has_improvements': True,
                    'has_cv': False
                }
            })
        
        # Parse CV data safely
        try:
            skills_raw = json.loads(latest_cv['extracted_skills']) if latest_cv['extracted_skills'] else []
            # Convert skills to list of strings (handle both dict and string formats)
            if skills_raw and isinstance(skills_raw[0], dict):
                # Skills are stored as dicts, extract skill names
                skills = [s.get('skill_name', s.get('name', str(s))) for s in skills_raw]
            else:
                # Skills are already strings
                skills = skills_raw
        except Exception as e:
            print(f"⚠ Warning parsing skills: {e}")
            skills = []
            
        try:
            projects = json.loads(latest_cv['projects']) if latest_cv['projects'] else []
        except Exception as e:
            print(f"⚠ Warning parsing projects: {e}")
            projects = []
        
        print(f"✓ Extracted Skills Count: {len(skills)}")
        if len(skills) > 0:
            print(f"  Sample Skills: {', '.join(str(s) for s in skills[:5])}")
        print(f"✓ Projects Count: {len(projects)}")
        print(f"✓ Experience Years: {latest_cv['experience_years'] or 0}")
        
        # Extract work experience from raw text
        work_experience = extract_work_experience(latest_cv['raw_text'])
        print(f"✓ Work Experience Entries: {len(work_experience)}")
        
        # Extract achievements from raw text
        achievements = extract_achievements(latest_cv['raw_text'])
        print(f"✓ Achievements Count: {len(achievements)}")
        
        cv_data = {
            'skills': skills,
            'experience_years': latest_cv['experience_years'] or 0,
            'work_experience': work_experience,
            'projects': projects,
            'achievements': achievements,
            'raw_text': latest_cv['raw_text']
        }
        
        # Calculate hiring readiness
        print(f"\n🔄 Calculating readiness for role: {target_role}...")
        readiness_service = HiringReadinessService()
        readiness_data = readiness_service.calculate_hiring_readiness(cv_data, target_role)
        readiness_data['has_cv'] = True
        
        print(f"\n{'='*50}")
        print(f"✅ CALCULATION COMPLETE")
        print(f"{'='*50}")
        print(f"Current Readiness: {readiness_data['current_readiness']}%")
        print(f"Projected Readiness: {readiness_data['projected_readiness']}%")
        print(f"Competitiveness: {readiness_data['competitiveness']} → {readiness_data['projected_competitiveness']}")
        print(f"\nBreakdown:")
        print(f"  - Skill Match: {readiness_data['breakdown']['skill_match']}%")
        print(f"  - ATS Compatibility: {readiness_data['breakdown']['ats_compatibility']}%")
        print(f"  - Experience Alignment: {readiness_data['breakdown']['experience_alignment']}%")
        print(f"  - Resume Completeness: {readiness_data['breakdown']['resume_completeness']}%")
        print(f"{'='*50}\n")
        
        return jsonify({
            'success': True,
            'readiness_data': readiness_data
        })
        
    except Exception as e:
        import traceback
        print(f"\n{'='*50}")
        print(f"❌ ERROR IN HIRING READINESS")
        print(f"{'='*50}")
        print(f"Error Type: {type(e).__name__}")
        print(f"Error Message: {str(e)}")
        print(f"\nFull Traceback:")
        print(traceback.format_exc())
        print(f"{'='*50}\n")
        return jsonify({
            'success': False,
            'error': f'{type(e).__name__}: {str(e)}'
        }), 500

def extract_work_experience(text):
    """Extract work experience entries from CV text"""
    experiences = []
    
    # Look for common work experience patterns
    lines = text.split('\n')
    current_exp = {}
    
    for line in lines:
        line = line.strip()
        if not line:
            if current_exp:
                experiences.append(current_exp)
                current_exp = {}
            continue
        
        # Look for job titles (usually have keywords like Engineer, Developer, Manager, etc.)
        if any(keyword in line.lower() for keyword in ['engineer', 'developer', 'manager', 'analyst', 'designer', 'lead', 'architect', 'consultant']):
            if current_exp:
                experiences.append(current_exp)
            current_exp = {'title': line}
        
        # Look for company names (usually after "at" or "@")
        elif any(keyword in line.lower() for keyword in [' at ', ' @ ', 'company:']):
            if current_exp:
                current_exp['company'] = line
    
    if current_exp:
        experiences.append(current_exp)
    
    return experiences[:5]  # Return top 5 experiences

def extract_achievements(text):
    """Extract quantified achievements from CV text"""
    achievements = []
    
    # Look for lines with numbers, percentages, or achievement keywords
    lines = text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Check for quantified achievements
        if any(pattern in line.lower() for pattern in ['increased', 'improved', 'reduced', 'achieved', 'delivered', 'led', 'managed']):
            if any(char.isdigit() for char in line) or '%' in line:
                achievements.append(line)
    
    return achievements[:10]  # Return top 10 achievements

@analysis_bp.route('/api/location-salaries')
@require_auth
def get_location_salaries():
    """Get location-based salary analysis for Indian cities"""
    try:
        role = request.args.get('role', 'Data Scientist')
        experience_level = request.args.get('level', 'mid')
        
        from services.career_growth_service import CareerGrowthService
        service = CareerGrowthService()
        location_data = service.get_location_based_salaries(role, experience_level)
        
        return jsonify({
            'success': True,
            'location_data': location_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500