"""
Company Match Engine - NumPy-Based, Fully Explainable Scoring System
Deterministic weighted skill matching with transparent calculations
"""

import numpy as np
from typing import Dict, List, Set, Tuple
from data.company_match_data import get_company_theme

class CompanyMatchEngine:
    """
    Professional Company Match Scoring Engine
    Uses NumPy-based weighted logic for transparent, reproducible scoring
    """
    
    # Weight distribution
    CORE_WEIGHT = 60
    SECONDARY_WEIGHT = 30
    BONUS_WEIGHT = 10
    
    # Core penalty threshold and multiplier
    CORE_PENALTY_THRESHOLD = 0.40
    CORE_PENALTY_MULTIPLIER = 0.80
    
    def __init__(self):
        self.weights = np.array([self.CORE_WEIGHT, self.SECONDARY_WEIGHT, self.BONUS_WEIGHT])
    
    def normalize_skills(self, skills: List[str]) -> Set[str]:
        """Normalize skills to lowercase and trim whitespace"""
        return set(skill.lower().strip() for skill in skills if skill)
    
    def calculate_category_match(self, user_skills: Set[str], required_skills: List[str]) -> Tuple[float, List[str], List[str]]:
        """
        Calculate match ratio for a skill category using NumPy
        
        Returns:
            - match_ratio: Percentage of required skills matched (0.0 to 1.0)
            - matched_skills: List of skills that matched
            - missing_skills: List of skills that are missing
        """
        if not required_skills:
            return 1.0, [], []
        
        # Normalize required skills
        required_skills_normalized = [skill.lower().strip() for skill in required_skills]
        
        # Create binary match array using NumPy
        match_array = np.isin(required_skills_normalized, list(user_skills)).astype(int)
        
        # Calculate ratio
        match_ratio = float(np.mean(match_array))
        
        # Identify matched and missing skills
        matched_skills = [required_skills[i] for i in range(len(required_skills)) if match_array[i] == 1]
        missing_skills = [required_skills[i] for i in range(len(required_skills)) if match_array[i] == 0]
        
        return match_ratio, matched_skills, missing_skills
    
    def calculate_company_match(self, user_skills: List[str], company_data: Dict) -> Dict:
        """
        Calculate match score for a company using strict NumPy-based logic
        
        Args:
            user_skills: List of user's skills from CV
            company_data: Dictionary containing company_name, role_name, and skills (core, secondary, bonus)
        
        Returns:
            Dictionary with detailed match results and explanations
        """
        # Normalize user skills
        user_skills_normalized = self.normalize_skills(user_skills)
        
        company_name = company_data['company_name']
        role_name = company_data['role_name']
        skills = company_data['skills']
        
        # Extract skill categories
        core_skills = skills.get('core', [])
        secondary_skills = skills.get('secondary', [])
        bonus_skills = skills.get('bonus', [])
        
        # Calculate matches for each category
        core_ratio, core_matched, core_missing = self.calculate_category_match(
            user_skills_normalized, core_skills
        )
        secondary_ratio, secondary_matched, secondary_missing = self.calculate_category_match(
            user_skills_normalized, secondary_skills
        )
        bonus_ratio, bonus_matched, bonus_missing = self.calculate_category_match(
            user_skills_normalized, bonus_skills
        )
        
        # Create category scores array
        category_scores = np.array([core_ratio, secondary_ratio, bonus_ratio])
        
        # Calculate weighted score using dot product
        raw_score = float(np.dot(category_scores, self.weights))
        
        # Apply core penalty if needed
        core_penalty_applied = False
        final_score = raw_score
        
        if core_ratio < self.CORE_PENALTY_THRESHOLD:
            final_score = raw_score * self.CORE_PENALTY_MULTIPLIER
            core_penalty_applied = True
        
        # Round to 2 decimal places and ensure bounds
        final_score = round(min(100.0, max(0.0, final_score)), 2)
        
        # Calculate individual category contributions
        core_contribution = round(core_ratio * self.CORE_WEIGHT, 2)
        secondary_contribution = round(secondary_ratio * self.SECONDARY_WEIGHT, 2)
        bonus_contribution = round(bonus_ratio * self.BONUS_WEIGHT, 2)
        
        # Determine hiring probability level
        hiring_level = self._get_hiring_level(final_score)
        
        # Generate explanation
        explanation = self._generate_explanation(
            core_ratio, secondary_ratio, bonus_ratio,
            len(core_skills), len(secondary_skills), len(bonus_skills),
            core_contribution, secondary_contribution, bonus_contribution,
            raw_score, final_score, core_penalty_applied
        )
        
        # Generate breakdown
        breakdown = self._generate_breakdown(
            core_matched, core_missing, len(core_skills), core_ratio, core_contribution,
            secondary_matched, secondary_missing, len(secondary_skills), secondary_ratio, secondary_contribution,
            bonus_matched, bonus_missing, len(bonus_skills), bonus_ratio, bonus_contribution,
            raw_score, final_score, core_penalty_applied
        )
        
        return {
            'company_name': company_name,
            'role_name': role_name,
            'final_score': final_score,
            'hiring_level': hiring_level,
            'theme': get_company_theme(company_name),
            'core_match': {
                'matched': core_matched,
                'missing': core_missing,
                'total': len(core_skills),
                'ratio': round(core_ratio * 100, 2),
                'contribution': core_contribution
            },
            'secondary_match': {
                'matched': secondary_matched,
                'missing': secondary_missing,
                'total': len(secondary_skills),
                'ratio': round(secondary_ratio * 100, 2),
                'contribution': secondary_contribution
            },
            'bonus_match': {
                'matched': bonus_matched,
                'missing': bonus_missing,
                'total': len(bonus_skills),
                'ratio': round(bonus_ratio * 100, 2),
                'contribution': bonus_contribution
            },
            'raw_score': round(raw_score, 2),
            'core_penalty_applied': core_penalty_applied,
            'explanation': explanation,
            'breakdown': breakdown
        }
    
    def _get_hiring_level(self, score: float) -> str:
        """Classify hiring probability based on score"""
        if score >= 90:
            return "Very High Match"
        elif score >= 75:
            return "Strong Match"
        elif score >= 60:
            return "Moderate Match"
        elif score >= 40:
            return "Low Match"
        else:
            return "Very Low Match"
    
    def _generate_explanation(self, core_ratio, secondary_ratio, bonus_ratio,
                             core_total, secondary_total, bonus_total,
                             core_contrib, secondary_contrib, bonus_contrib,
                             raw_score, final_score, penalty_applied) -> str:
        """Generate clear, non-technical explanation of the score"""
        
        core_matched = int(core_ratio * core_total)
        secondary_matched = int(secondary_ratio * secondary_total)
        bonus_matched = int(bonus_ratio * bonus_total)
        
        explanation = (
            f"This score is calculated using a weighted skill matching model. "
            f"Core skills contribute 60% of the total score because they represent fundamental hiring requirements. "
            f"You matched {core_matched} out of {core_total} core skills, contributing {core_contrib} points to your total score. "
            f"Secondary skills (30% weight) added {secondary_contrib} points, and bonus skills (10% weight) added {bonus_contrib} points."
        )
        
        if penalty_applied:
            explanation += (
                f" Since your core skill match was below 40%, a 20% penalty was applied, "
                f"reducing your score from {raw_score}% to {final_score}%."
            )
        
        return explanation
    
    def _generate_breakdown(self, core_matched, core_missing, core_total, core_ratio, core_contrib,
                           secondary_matched, secondary_missing, secondary_total, secondary_ratio, secondary_contrib,
                           bonus_matched, bonus_missing, bonus_total, bonus_ratio, bonus_contrib,
                           raw_score, final_score, penalty_applied) -> str:
        """Generate detailed mathematical breakdown"""
        
        breakdown = f"""
**Category Breakdown:**

**Core Skills Match:** {len(core_matched)}/{core_total} → {round(core_ratio * 100, 2)}% of {self.CORE_WEIGHT} weight → {core_contrib} points
**Secondary Skills Match:** {len(secondary_matched)}/{secondary_total} → {round(secondary_ratio * 100, 2)}% of {self.SECONDARY_WEIGHT} weight → {secondary_contrib} points
**Bonus Skills Match:** {len(bonus_matched)}/{bonus_total} → {round(bonus_ratio * 100, 2)}% of {self.BONUS_WEIGHT} weight → {bonus_contrib} points

**Total Before Adjustment:** {raw_score}%
"""
        
        if penalty_applied:
            breakdown += f"**Core Penalty Applied:** Yes (Core match < 40%)\n"
            breakdown += f"**Adjusted Score:** {raw_score}% × 0.8 = {final_score}%\n"
        else:
            breakdown += f"**Core Penalty Applied:** No\n"
            breakdown += f"**Final Score:** {final_score}%\n"
        
        return breakdown
    
    def find_alternative_roles(self, user_skills: List[str], all_companies_data: List[Dict]) -> List[Dict]:
        """
        Find alternative roles where user has ≥60% core skill match
        
        Args:
            user_skills: List of user's skills
            all_companies_data: List of all company-role combinations
        
        Returns:
            List of recommended roles with their match data
        """
        user_skills_normalized = self.normalize_skills(user_skills)
        recommendations = []
        
        # Track unique roles
        role_matches = {}
        
        for company_data in all_companies_data:
            role_name = company_data['role_name']
            core_skills = company_data['skills'].get('core', [])
            
            # Calculate core match
            core_ratio, core_matched, core_missing = self.calculate_category_match(
                user_skills_normalized, core_skills
            )
            
            # Only consider roles with ≥60% core match
            if core_ratio >= 0.60:
                if role_name not in role_matches or core_ratio > role_matches[role_name]['core_ratio']:
                    role_matches[role_name] = {
                        'role_name': role_name,
                        'core_ratio': core_ratio,
                        'core_matched': len(core_matched),
                        'core_total': len(core_skills),
                        'matched_skills': core_matched
                    }
        
        # Convert to list and sort by core ratio
        recommendations = sorted(role_matches.values(), key=lambda x: x['core_ratio'], reverse=True)
        
        return recommendations[:3]  # Return top 3
