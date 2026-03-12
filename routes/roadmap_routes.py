"""
Roadmap routes for displaying career roadmaps
Provides access to various technology and career roadmaps
"""

from flask import Blueprint, render_template
from routes.auth_routes import require_auth

roadmap_bp = Blueprint('roadmap', __name__)

# Roadmap data with PDF links
ROADMAPS = [
    {
        'id': 'frontend',
        'title': 'Frontend Developer',
        'description': 'Complete roadmap for frontend web development including HTML, CSS, JavaScript, and modern frameworks.',
        'icon': 'fas fa-laptop-code',
        'color': 'primary',
        'pdf_url': 'https://roadmap.sh/pdfs/roadmaps/frontend.pdf',
        'category': 'Web Development'
    },
    {
        'id': 'backend',
        'title': 'Backend Developer',
        'description': 'Comprehensive guide for backend development covering servers, databases, and APIs.',
        'icon': 'fas fa-server',
        'color': 'success',
        'pdf_url': 'https://roadmap.sh/pdfs/roadmaps/backend.pdf',
        'category': 'Web Development'
    },
    {
        'id': 'fullstack',
        'title': 'Full Stack Developer',
        'description': 'Complete roadmap combining frontend and backend development skills.',
        'icon': 'fas fa-layer-group',
        'color': 'info',
        'pdf_url': 'https://roadmap.sh/pdfs/roadmaps/full-stack.pdf',
        'category': 'Web Development'
    },
    {
        'id': 'devops',
        'title': 'DevOps Engineer',
        'description': 'Learn DevOps practices, CI/CD, containerization, and infrastructure management.',
        'icon': 'fas fa-cogs',
        'color': 'warning',
        'pdf_url': 'https://roadmap.sh/pdfs/roadmaps/devops.pdf',
        'category': 'Infrastructure'
    },
    {
        'id': 'devsecops',
        'title': 'DevSecOps Engineer',
        'description': 'Security-focused DevOps practices and tools for secure software delivery.',
        'icon': 'fas fa-shield-alt',
        'color': 'danger',
        'pdf_url': 'https://roadmap.sh/pdfs/roadmaps/devsecops.pdf',
        'category': 'Infrastructure'
    },
    {
        'id': 'data-analyst',
        'title': 'Data Analyst',
        'description': 'Learn data analysis, visualization, and business intelligence tools.',
        'icon': 'fas fa-chart-bar',
        'color': 'purple',
        'pdf_url': 'https://roadmap.sh/pdfs/roadmaps/data-analyst.pdf',
        'category': 'Data Science'
    },
    {
        'id': 'ai-engineer',
        'title': 'ML Engineer',
        'description': 'Comprehensive guide to machine learning engineering.',
        'icon': 'fas fa-robot',
        'color': 'dark',
        'pdf_url': 'https://roadmap.sh/pdfs/roadmaps/ai-engineer.pdf',
        'category': 'ML & Data'
    },
    {
        'id': 'ai-data-scientist',
        'title': 'ML Data Scientist',
        'description': 'Specialized roadmap for ML-focused data science and research.',
        'icon': 'fas fa-brain',
        'color': 'secondary',
        'pdf_url': 'https://roadmap.sh/pdfs/roadmaps/ai-data-scientist.pdf',
        'category': 'ML & Data'
    },
    {
        'id': 'data-engineer',
        'title': 'Data Engineer',
        'description': 'Learn data pipeline development, ETL processes, and big data technologies.',
        'icon': 'fas fa-database',
        'color': 'teal',
        'pdf_url': 'https://roadmap.sh/pdfs/roadmaps/data-engineer.pdf',
        'category': 'Data Science'
    },
    {
        'id': 'android',
        'title': 'Android Developer',
        'description': 'Complete guide for Android mobile app development using Java and Kotlin.',
        'icon': 'fab fa-android',
        'color': 'success',
        'pdf_url': 'https://roadmap.sh/pdfs/roadmaps/android.pdf',
        'category': 'Mobile Development'
    },
    {
        'id': 'machine-learning',
        'title': 'Machine Learning Engineer',
        'description': 'Comprehensive roadmap for machine learning algorithms and implementation.',
        'icon': 'fas fa-project-diagram',
        'color': 'indigo',
        'pdf_url': 'https://roadmap.sh/pdfs/roadmaps/machine-learning.pdf',
        'category': 'ML & Data'
    },
    {
        'id': 'postgresql',
        'title': 'PostgreSQL DBA',
        'description': 'Database administration roadmap for PostgreSQL database management.',
        'icon': 'fas fa-database',
        'color': 'blue',
        'pdf_url': 'https://roadmap.sh/pdfs/roadmaps/postgresql-dba.pdf',
        'category': 'Database'
    }
]

@roadmap_bp.route('/')
@require_auth
def view_roadmaps():
    """Display all available roadmaps"""
    # Group roadmaps by category
    categories = {}
    for roadmap in ROADMAPS:
        category = roadmap['category']
        if category not in categories:
            categories[category] = []
        categories[category].append(roadmap)
    
    return render_template('roadmap/view_roadmaps.html', 
                         roadmaps=ROADMAPS, 
                         categories=categories)

@roadmap_bp.route('/<roadmap_id>')
@require_auth
def redirect_to_roadmap(roadmap_id):
    """Redirect to the specific roadmap PDF"""
    roadmap = next((r for r in ROADMAPS if r['id'] == roadmap_id), None)
    
    if not roadmap:
        return render_template('errors/404.html'), 404
    
    # Redirect to the PDF URL
    from flask import redirect
    return redirect(roadmap['pdf_url'])