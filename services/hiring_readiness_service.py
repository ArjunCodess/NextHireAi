"""
Hiring Readiness Score Calculation Service
Dynamically calculates hiring readiness based on CV analysis
"""

import re
from typing import Dict, List, Tuple, Optional


class HiringReadinessService:
    """
    Service for calculating dynamic Hiring Readiness Score based on:
    - Skill Match (40%)
    - ATS Compatibility (25%)
    - Experience Alignment (20%)
    - Resume Completeness (15%)
    """
    
    def __init__(self):
        # Define required skills per role (core skills)
        self.role_skills = {
            'Data Scientist': {
                'core': ['Python', 'SQL', 'Machine Learning', 'Statistics', 'Data Analysis'],
                'secondary': ['R', 'TensorFlow', 'PyTorch', 'Pandas', 'NumPy', 'Scikit-learn', 'Deep Learning', 'NLP']
            },
            'Software Engineer': {
                'core': ['Programming', 'Data Structures', 'Algorithms', 'Git', 'Testing'],
                'secondary': ['Python', 'Java', 'JavaScript', 'C++', 'System Design', 'CI/CD', 'Docker']
            },
            'Frontend Developer': {
                'core': ['HTML', 'CSS', 'JavaScript', 'React', 'Responsive Design'],
                'secondary': ['TypeScript', 'Vue', 'Angular', 'Webpack', 'SASS', 'Redux', 'Next.js']
            },
            'Backend Developer': {
                'core': ['Python', 'Java', 'SQL', 'API Design', 'Database'],
                'secondary': ['Node.js', 'Django', 'Flask', 'Spring', 'PostgreSQL', 'MongoDB', 'Redis']
            },
            'Full Stack Developer': {
                'core': ['JavaScript', 'React', 'Node.js', 'SQL', 'API Design'],
                'secondary': ['TypeScript', 'MongoDB', 'Express', 'Docker', 'AWS', 'Git', 'Testing']
            },
            'DevOps Engineer': {
                'core': ['Linux', 'Docker', 'Kubernetes', 'CI/CD', 'Cloud'],
                'secondary': ['AWS', 'Azure', 'Terraform', 'Jenkins', 'Ansible', 'Monitoring', 'Python']
            },
            'ML Engineer': {
                'core': ['Python', 'Machine Learning', 'TensorFlow', 'PyTorch', 'Deep Learning'],
                'secondary': ['MLOps', 'Docker', 'Kubernetes', 'AWS', 'Model Deployment', 'NLP', 'Computer Vision']
            },
            'Product Manager': {
                'core': ['Product Strategy', 'Agile', 'User Research', 'Analytics', 'Stakeholder Management'],
                'secondary': ['SQL', 'JIRA', 'Wireframing', 'A/B Testing', 'Market Research', 'KPIs']
            },
            'UI/UX Designer': {
                'core': ['Figma', 'User Research', 'Wireframing', 'Prototyping', 'UI Design'],
                'secondary': ['Adobe XD', 'Sketch', 'User Testing', 'Design Systems', 'Accessibility', 'HTML/CSS']
            },
            'Mobile Developer': {
                'core': ['Mobile Development', 'iOS', 'Android', 'React Native', 'Flutter'],
                'secondary': ['Swift', 'Kotlin', 'Java', 'API Integration', 'Mobile UI/UX', 'App Store']
            }
        }
    
    def calculate_hiring_readiness(
        self, 
        cv_data: Dict, 
        target_role: str = 'Data Scientist'
    ) -> Dict:
        """
        Calculate comprehensive hiring readiness score
        
        Args:
            cv_data: Dictionary containing parsed CV information
            target_role: Target job role for comparison
            
        Returns:
            Dictionary with readiness scores and breakdown
        """
        # Extract CV components
        skills = cv_data.get('skills', [])
        experience_years = cv_data.get('experience_years', 0)
        work_experience = cv_data.get('work_experience', [])
        projects = cv_data.get('projects', [])
        achievements = cv_data.get('achievements', [])
        cv_text = cv_data.get('raw_text', '')
        
        # Calculate individual scores
        skill_match_score = self._calculate_skill_match(skills, target_role)
        ats_score = self._calculate_ats_compatibility(cv_text, skills, target_role)
        experience_score = self._calculate_experience_alignment(
            experience_years, work_experience, target_role
        )
        completeness_score = self._calculate_resume_completeness(
            projects, achievements, work_experience, cv_text
        )
        
        # Calculate weighted final score
        current_readiness = round(
            (skill_match_score * 0.40) +
            (ats_score * 0.25) +
            (experience_score * 0.20) +
            (completeness_score * 0.15)
        )
        
        # Calculate projected readiness with improvements
        projected_readiness, improvements = self._calculate_projected_readiness(
            current_readiness,
            skill_match_score,
            ats_score,
            experience_score,
            completeness_score,
            skills,
            target_role
        )
        
        # Determine market competitiveness
        competitiveness = self._get_competitiveness_level(current_readiness)
        projected_competitiveness = self._get_competitiveness_level(projected_readiness)
        
        return {
            'current_readiness': current_readiness,
            'projected_readiness': projected_readiness,
            'competitiveness': competitiveness,
            'projected_competitiveness': projected_competitiveness,
            'breakdown': {
                'skill_match': skill_match_score,
                'ats_compatibility': ats_score,
                'experience_alignment': experience_score,
                'resume_completeness': completeness_score
            },
            'improvements': improvements,
            'has_improvements': len(improvements) > 0
        }
    
    def _calculate_skill_match(self, cv_skills: List[str], target_role: str) -> int:
        """
        Calculate skill match score (0-100)
        Weight: 40% of total score
        """
        if target_role not in self.role_skills:
            target_role = 'Data Scientist'  # Default fallback
        
        required = self.role_skills[target_role]
        core_skills = required['core']
        secondary_skills = required['secondary']
        
        # Normalize skills for comparison
        cv_skills_lower = [s.lower().strip() for s in cv_skills]
        
        # Check core skills (70% weight)
        core_matches = sum(
            1 for skill in core_skills 
            if any(skill.lower() in cv_skill for cv_skill in cv_skills_lower)
        )
        core_score = (core_matches / len(core_skills)) * 70 if core_skills else 0
        
        # Check secondary skills (30% weight)
        secondary_matches = sum(
            1 for skill in secondary_skills 
            if any(skill.lower() in cv_skill for cv_skill in cv_skills_lower)
        )
        secondary_score = (secondary_matches / len(secondary_skills)) * 30 if secondary_skills else 0
        
        return min(100, round(core_score + secondary_score))
    
    def _calculate_ats_compatibility(
        self, 
        cv_text: str, 
        skills: List[str], 
        target_role: str
    ) -> int:
        """
        Calculate ATS compatibility score (0-100)
        Weight: 25% of total score
        """
        score = 0
        
        # Check 1: Keyword density (30 points)
        if target_role not in self.role_skills:
            target_role = 'Data Scientist'
        
        all_required_skills = (
            self.role_skills[target_role]['core'] + 
            self.role_skills[target_role]['secondary']
        )
        
        keyword_matches = sum(
            1 for skill in all_required_skills 
            if skill.lower() in cv_text.lower()
        )
        keyword_score = min(30, (keyword_matches / len(all_required_skills)) * 30)
        score += keyword_score
        
        # Check 2: Standard sections present (25 points)
        sections = ['experience', 'education', 'skills', 'projects']
        section_matches = sum(
            1 for section in sections 
            if section in cv_text.lower()
        )
        score += (section_matches / len(sections)) * 25
        
        # Check 3: Quantified achievements (20 points)
        # Look for numbers/percentages in text
        numbers_found = len(re.findall(r'\d+%|\d+\+|increased|improved|reduced', cv_text.lower()))
        score += min(20, (numbers_found / 5) * 20)
        
        # Check 4: Action verbs (15 points)
        action_verbs = ['developed', 'created', 'implemented', 'designed', 'built', 
                       'managed', 'led', 'improved', 'optimized', 'achieved']
        verb_matches = sum(1 for verb in action_verbs if verb in cv_text.lower())
        score += min(15, (verb_matches / 5) * 15)
        
        # Check 5: No ATS-breaking elements (10 points)
        # Assume good structure if text is well-formatted
        if len(cv_text) > 500 and len(cv_text.split('\n')) > 10:
            score += 10
        
        return min(100, round(score))
    
    def _calculate_experience_alignment(
        self, 
        years: float, 
        work_experience: List[Dict], 
        target_role: str
    ) -> int:
        """
        Calculate experience alignment score (0-100)
        Weight: 20% of total score
        """
        score = 0
        
        # Check 1: Years of experience (40 points)
        # 0-1 years: 20%, 1-3: 50%, 3-5: 80%, 5+: 100%
        if years >= 5:
            score += 40
        elif years >= 3:
            score += 32
        elif years >= 1:
            score += 20
        else:
            score += 8
        
        # Check 2: Number of relevant positions (30 points)
        num_positions = len(work_experience)
        if num_positions >= 3:
            score += 30
        elif num_positions == 2:
            score += 20
        elif num_positions == 1:
            score += 10
        
        # Check 3: Role relevance (30 points)
        # Check if job titles contain relevant keywords
        role_keywords = target_role.lower().split()
        relevant_positions = 0
        
        for exp in work_experience:
            title = exp.get('title', '').lower()
            if any(keyword in title for keyword in role_keywords):
                relevant_positions += 1
        
        if relevant_positions > 0:
            score += min(30, (relevant_positions / max(1, num_positions)) * 30)
        
        return min(100, round(score))
    
    def _calculate_resume_completeness(
        self, 
        projects: List[Dict], 
        achievements: List[str], 
        work_experience: List[Dict],
        cv_text: str
    ) -> int:
        """
        Calculate resume completeness score (0-100)
        Weight: 15% of total score
        """
        score = 0
        
        # Check 1: Projects present (30 points)
        num_projects = len(projects)
        if num_projects >= 3:
            score += 30
        elif num_projects == 2:
            score += 20
        elif num_projects == 1:
            score += 10
        
        # Check 2: Quantified achievements (30 points)
        num_achievements = len(achievements)
        if num_achievements >= 5:
            score += 30
        elif num_achievements >= 3:
            score += 20
        elif num_achievements >= 1:
            score += 10
        
        # Check 3: Clear bullet points (20 points)
        bullet_points = cv_text.count('•') + cv_text.count('-') + cv_text.count('*')
        if bullet_points >= 10:
            score += 20
        elif bullet_points >= 5:
            score += 10
        
        # Check 4: No missing critical sections (20 points)
        critical_sections = ['education', 'experience', 'skills']
        sections_present = sum(1 for section in critical_sections if section in cv_text.lower())
        score += (sections_present / len(critical_sections)) * 20
        
        return min(100, round(score))
    
    def _calculate_projected_readiness(
        self,
        current_readiness: int,
        skill_match: int,
        ats_score: int,
        experience_score: int,
        completeness_score: int,
        current_skills: List[str],
        target_role: str
    ) -> Tuple[int, List[str]]:
        """
        Calculate projected readiness after improvements
        Cap improvement at 20-25%
        """
        improvements = []
        potential_gain = 0
        
        # Identify improvement areas
        if skill_match < 70:
            missing_skills = self._get_missing_critical_skills(current_skills, target_role)
            if missing_skills:
                improvements.append(f"Add {len(missing_skills)} critical skills: {', '.join(missing_skills[:3])}")
                potential_gain += 8
        
        if ats_score < 70:
            improvements.append("Improve ATS keywords and formatting")
            potential_gain += 6
        
        if completeness_score < 70:
            improvements.append("Add quantified achievements and projects")
            potential_gain += 5
        
        if experience_score < 60:
            improvements.append("Highlight relevant experience more clearly")
            potential_gain += 4
        
        # Cap total improvement at 25%
        max_improvement = min(25, potential_gain)
        projected = min(95, current_readiness + max_improvement)
        
        return projected, improvements
    
    def _get_missing_critical_skills(self, current_skills: List[str], target_role: str) -> List[str]:
        """Get list of missing critical skills for the role"""
        if target_role not in self.role_skills:
            return []
        
        core_skills = self.role_skills[target_role]['core']
        current_skills_lower = [s.lower() for s in current_skills]
        
        missing = [
            skill for skill in core_skills 
            if not any(skill.lower() in cs for cs in current_skills_lower)
        ]
        
        return missing[:5]  # Return top 5 missing skills
    
    def _get_competitiveness_level(self, readiness: int) -> str:
        """Map readiness percentage to competitiveness level"""
        if readiness >= 85:
            return 'Very High'
        elif readiness >= 70:
            return 'High'
        elif readiness >= 50:
            return 'Medium'
        else:
            return 'Low'
