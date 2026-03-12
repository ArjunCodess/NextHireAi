"""
Pure CV Analysis Service - Job-Role-Driven CV Analysis
Simple, explainable, professional CV analysis focused on role-specific skill matching
"""

import json
from data.database import get_db_connection
from services.cv_parser_service import CVParserService

class PureCVAnalysisService:
    """Service for job-role-driven CV analysis with predefined skill requirements"""
    
    def __init__(self):
        self.cv_parser = CVParserService()
        
        # Predefined skill requirements for different job roles
        self.role_skill_requirements = {
            "Data Scientist": [
                "Python", "SQL", "Statistics", "Machine Learning", "Pandas", 
                "NumPy", "Data Visualization", "Scikit-learn", "R", "Jupyter",
                "TensorFlow", "PyTorch", "Matplotlib", "Seaborn", "Excel"
            ],
            "Backend Developer": [
                "Python", "Java", "JavaScript", "SQL", "REST API", "Node.js",
                "Spring Boot", "Django", "Flask", "PostgreSQL", "MySQL",
                "Git", "Docker", "AWS", "Linux"
            ],
            "Frontend Developer": [
                "JavaScript", "HTML", "CSS", "React", "Vue.js", "Angular",
                "TypeScript", "Bootstrap", "Sass", "Webpack", "Git",
                "Responsive Design", "jQuery", "Redux", "Node.js"
            ],
            "Full Stack Developer": [
                "JavaScript", "Python", "HTML", "CSS", "React", "Node.js",
                "SQL", "MongoDB", "Git", "REST API", "Express.js",
                "Bootstrap", "jQuery", "AWS", "Docker"
            ],
            "DevOps Engineer": [
                "Docker", "Kubernetes", "AWS", "Linux", "Git", "Jenkins",
                "Terraform", "Ansible", "Python", "Bash", "CI/CD",
                "Monitoring", "Nginx", "Apache", "MySQL"
            ],
            "Mobile Developer": [
                "React Native", "Flutter", "Swift", "Kotlin", "Java",
                "JavaScript", "Dart", "iOS", "Android", "Git",
                "REST API", "Firebase", "SQLite", "Xcode", "Android Studio"
            ],
            "QA Engineer": [
                "Selenium", "Java", "Python", "JavaScript", "TestNG",
                "JUnit", "Cypress", "Postman", "SQL", "Git",
                "Automation Testing", "Manual Testing", "JIRA", "API Testing", "Agile"
            ],
            "Product Manager": [
                "Agile", "Scrum", "JIRA", "Product Strategy", "User Research",
                "Analytics", "SQL", "Excel", "Wireframing", "A/B Testing",
                "Market Research", "Roadmapping", "Stakeholder Management", "KPIs", "UX"
            ],
            "UI/UX Designer": [
                "Figma", "Adobe XD", "Sketch", "Photoshop", "Illustrator",
                "Wireframing", "Prototyping", "User Research", "HTML", "CSS",
                "Design Systems", "Usability Testing", "InVision", "Zeplin", "Responsive Design"
            ],
            "Cybersecurity Analyst": [
                "Network Security", "Penetration Testing", "SIEM", "Firewall",
                "Vulnerability Assessment", "Incident Response", "Python", "Linux",
                "Wireshark", "Nmap", "Metasploit", "Risk Assessment", "Compliance", "Forensics", "Encryption"
            ]
        }
    
    def analyze_cv_for_role(self, cv_upload_id, role_name):
        """
        Analyze CV against a specific job role with predefined skill requirements
        Returns simple, explainable analysis focused on skill matching
        """
        try:
            # Get CV data
            cv_data = self._get_cv_data(cv_upload_id)
            if not cv_data:
                return {
                    'success': False,
                    'error': 'CV data not found'
                }
            
            # Get role skill requirements
            if role_name not in self.role_skill_requirements:
                return {
                    'success': False,
                    'error': f'Role "{role_name}" not supported. Available roles: {", ".join(self.role_skill_requirements.keys())}'
                }
            
            required_skills = self.role_skill_requirements[role_name]
            
            # Extract skills from CV
            extracted_skills = self._extract_and_normalize_skills(cv_data)
            
            # Perform skill matching
            skill_analysis = self._analyze_skill_match(required_skills, extracted_skills)
            
            # Calculate role match score
            role_match_score = self._calculate_role_match_score(skill_analysis)
            
            # Extract CV details for transparency
            cv_details = self._extract_cv_details(cv_data)
            
            # Generate missing skills insight
            missing_skills_insight = self._generate_missing_skills_insight(skill_analysis['missing_skills'])
            
            return {
                'success': True,
                'analysis': {
                    'role_name': role_name,
                    'role_match_score': role_match_score,
                    'score_explanation': self._generate_score_explanation(role_name, len(required_skills), len(skill_analysis['matched_skills']), role_match_score),
                    'skill_analysis': skill_analysis,
                    'cv_details': cv_details,
                    'missing_skills_insight': missing_skills_insight,
                    'analysis_timestamp': cv_data['upload_date']
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_available_roles(self):
        """Get list of available job roles for analysis"""
        return {
            'success': True,
            'roles': list(self.role_skill_requirements.keys())
        }
    
    def get_role_requirements(self, role_name):
        """Get skill requirements for a specific role"""
        if role_name not in self.role_skill_requirements:
            return {
                'success': False,
                'error': f'Role "{role_name}" not found'
            }
        
        return {
            'success': True,
            'role': role_name,
            'required_skills': self.role_skill_requirements[role_name],
            'total_skills': len(self.role_skill_requirements[role_name])
        }
    
    def _get_cv_data(self, cv_upload_id):
        """Get CV data from database"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM cv_uploads 
            WHERE id = ? AND user_id = ?
        ''', (cv_upload_id, 1))  # Assuming user_id = 1 for now
        
        cv_data = cursor.fetchone()
        conn.close()
        
        if cv_data:
            return dict(cv_data)
        return None
    
    def _extract_and_normalize_skills(self, cv_data):
        """Extract and normalize skills from CV data"""
        if cv_data.get('extracted_skills'):
            try:
                skills_data = json.loads(cv_data['extracted_skills'])
                if isinstance(skills_data, list):
                    # Extract skill names and normalize them
                    extracted_skills = []
                    for skill in skills_data:
                        if isinstance(skill, dict) and 'skill_name' in skill:
                            extracted_skills.append(skill['skill_name'])
                        elif isinstance(skill, str):
                            extracted_skills.append(skill)
                    
                    # Normalize skill names
                    normalized_skills = []
                    for skill in extracted_skills:
                        normalized_skill = self._normalize_skill_name(skill)
                        if normalized_skill:
                            normalized_skills.append(normalized_skill)
                    
                    return list(set(normalized_skills))  # Remove duplicates
            except json.JSONDecodeError:
                pass
        
        return []
    
    def _normalize_skill_name(self, skill_name):
        """Normalize skill names for better matching"""
        if not skill_name:
            return None
        
        # Skill normalization mapping
        normalization_map = {
            'ml': 'Machine Learning',
            'js': 'JavaScript',
            'ts': 'TypeScript',
            'py': 'Python',
            'reactjs': 'React',
            'react.js': 'React',
            'vuejs': 'Vue.js',
            'vue.js': 'Vue.js',
            'nodejs': 'Node.js',
            'node.js': 'Node.js',
            'postgresql': 'PostgreSQL',
            'postgres': 'PostgreSQL',
            'mysql': 'MySQL',
            'mongodb': 'MongoDB',
            'mongo': 'MongoDB',
            'aws': 'AWS',
            'amazon web services': 'AWS',
            'gcp': 'Google Cloud',
            'google cloud platform': 'Google Cloud',
            'azure': 'Microsoft Azure',
            'k8s': 'Kubernetes',
            'docker': 'Docker',
            'git': 'Git',
            'github': 'Git',
            'gitlab': 'Git',
            'html5': 'HTML',
            'css3': 'CSS',
            'bootstrap': 'Bootstrap',
            'jquery': 'jQuery',
            'rest': 'REST API',
            'restful': 'REST API',
            'api': 'REST API',
            'sql': 'SQL',
            'nosql': 'NoSQL',
            'tensorflow': 'TensorFlow',
            'pytorch': 'PyTorch',
            'scikit-learn': 'Scikit-learn',
            'sklearn': 'Scikit-learn',
            'pandas': 'Pandas',
            'numpy': 'NumPy',
            'matplotlib': 'Matplotlib',
            'seaborn': 'Seaborn',
            'jupyter': 'Jupyter',
            'jupyter notebook': 'Jupyter',
            'excel': 'Excel',
            'microsoft excel': 'Excel',
            'powerbi': 'Power BI',
            'tableau': 'Tableau',
            'figma': 'Figma',
            'adobe xd': 'Adobe XD',
            'photoshop': 'Photoshop',
            'illustrator': 'Illustrator',
            'sketch': 'Sketch',
            'jira': 'JIRA',
            'confluence': 'Confluence',
            'slack': 'Slack',
            'trello': 'Trello',
            'agile': 'Agile',
            'scrum': 'Scrum',
            'kanban': 'Kanban',
            'devops': 'DevOps',
            'ci/cd': 'CI/CD',
            'jenkins': 'Jenkins',
            'terraform': 'Terraform',
            'ansible': 'Ansible',
            'linux': 'Linux',
            'ubuntu': 'Linux',
            'centos': 'Linux',
            'windows': 'Windows',
            'macos': 'macOS',
            'bash': 'Bash',
            'shell': 'Bash',
            'powershell': 'PowerShell',
            'vim': 'Vim',
            'vscode': 'VS Code',
            'visual studio code': 'VS Code',
            'intellij': 'IntelliJ',
            'eclipse': 'Eclipse',
            'xcode': 'Xcode',
            'android studio': 'Android Studio'
        }
        
        # Clean and normalize
        cleaned_skill = skill_name.lower().strip()
        
        # Check if skill is in normalization map
        if cleaned_skill in normalization_map:
            return normalization_map[cleaned_skill]
        
        # Return title case version
        return skill_name.strip().title()
    
    def _analyze_skill_match(self, required_skills, extracted_skills):
        """Analyze skill matching between required and extracted skills"""
        # Convert to lowercase for case-insensitive matching
        required_lower = [skill.lower() for skill in required_skills]
        extracted_lower = [skill.lower() for skill in extracted_skills]
        
        matched_skills = []
        missing_skills = []
        
        for i, required_skill in enumerate(required_skills):
            if required_lower[i] in extracted_lower:
                matched_skills.append(required_skill)
            else:
                missing_skills.append(required_skill)
        
        return {
            'required_skills': required_skills,
            'extracted_skills': extracted_skills,
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'total_required': len(required_skills),
            'total_matched': len(matched_skills),
            'total_missing': len(missing_skills)
        }
    
    def _calculate_role_match_score(self, skill_analysis):
        """Calculate simple role match score based on skill coverage"""
        if skill_analysis['total_required'] == 0:
            return 0.0
        
        score = (skill_analysis['total_matched'] / skill_analysis['total_required']) * 100
        return round(score, 1)
    
    def _generate_score_explanation(self, role_name, total_required, total_matched, score):
        """Generate clear explanation of how the score was calculated"""
        return f"This score is based on skill coverage for the selected role. The {role_name} role requires {total_required} core skills. Your CV currently shows {total_matched} of these skills, resulting in a {score}% role match."
    
    def _extract_cv_details(self, cv_data):
        """Extract CV details for transparency section"""
        details = {
            'filename': cv_data.get('filename', 'Unknown'),
            'upload_date': cv_data.get('upload_date', 'Unknown'),
            'detected_skills': [],
            'education': {
                'degree': cv_data.get('education_level', 'Not specified'),
                'field': 'Not specified',
                'institution': 'Not specified',
                'year': 'Not specified'
            },
            'certifications': [],
            'professional_links': {
                'github': 'Not Found',
                'linkedin': 'Not Found',
                'portfolio': 'Not Found'
            }
        }
        
        # Extract skills with categories
        if cv_data.get('extracted_skills'):
            try:
                skills_data = json.loads(cv_data['extracted_skills'])
                if isinstance(skills_data, list):
                    skill_categories = {}
                    for skill in skills_data:
                        if isinstance(skill, dict):
                            skill_name = skill.get('skill_name', '')
                            category = skill.get('category', 'Other')
                            
                            if category not in skill_categories:
                                skill_categories[category] = []
                            skill_categories[category].append(skill_name)
                    
                    details['detected_skills'] = skill_categories
            except json.JSONDecodeError:
                pass
        
        # Extract education details if available
        if cv_data.get('education_details'):
            try:
                education_data = json.loads(cv_data['education_details'])
                if isinstance(education_data, dict):
                    details['education'].update(education_data)
            except json.JSONDecodeError:
                pass
        
        # Extract certifications if available
        if cv_data.get('certifications'):
            try:
                cert_data = json.loads(cv_data['certifications'])
                if isinstance(cert_data, list):
                    details['certifications'] = cert_data
            except json.JSONDecodeError:
                pass
        
        # Check for professional links in CV text
        cv_text = cv_data.get('extracted_text', '').lower()
        if 'github.com' in cv_text or 'github' in cv_text:
            details['professional_links']['github'] = 'Present'
        if 'linkedin.com' in cv_text or 'linkedin' in cv_text:
            details['professional_links']['linkedin'] = 'Present'
        if 'portfolio' in cv_text or 'website' in cv_text:
            details['professional_links']['portfolio'] = 'Present'
        
        return details
    
    def _generate_missing_skills_insight(self, missing_skills):
        """Generate actionable insight about missing skills"""
        if not missing_skills:
            return "Congratulations! Your CV shows all the core skills for this role."
        
        return {
            'message': f"To better match this role, consider adding:",
            'skills': missing_skills[:10]  # Limit to top 10 missing skills
        }