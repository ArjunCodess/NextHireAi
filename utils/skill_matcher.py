"""
Skill matching utilities with synonym handling and fuzzy matching
"""

import json
import re
from difflib import SequenceMatcher
from data.database import get_db_connection

class SkillMatcher:
    """Advanced skill matching with synonym support and fuzzy matching"""
    
    def __init__(self):
        self.skill_cache = {}
        self.synonym_cache = {}
        self._load_skills_cache()
    
    def _load_skills_cache(self):
        """Load skills and synonyms into memory for faster matching"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, skill_name, category, subcategory, synonyms, weight
            FROM skills_taxonomy
        ''')
        
        skills = cursor.fetchall()
        conn.close()
        
        for skill in skills:
            skill_id = skill['id']
            skill_name = skill['skill_name'].lower()
            synonyms = json.loads(skill['synonyms']) if skill['synonyms'] else []
            
            # Store main skill
            self.skill_cache[skill_name] = {
                'id': skill_id,
                'name': skill['skill_name'],
                'category': skill['category'],
                'subcategory': skill['subcategory'],
                'weight': skill['weight']
            }
            
            # Store synonyms
            for synonym in synonyms:
                synonym_lower = synonym.lower()
                if synonym_lower not in self.synonym_cache:
                    self.synonym_cache[synonym_lower] = []
                self.synonym_cache[synonym_lower].append({
                    'id': skill_id,
                    'name': skill['skill_name'],
                    'category': skill['category'],
                    'subcategory': skill['subcategory'],
                    'weight': skill['weight'],
                    'match_type': 'synonym'
                })
    
    def find_skill_matches(self, text, confidence_threshold=0.6):
        """Find all skill matches in the given text"""
        if not text:
            return []
        
        text_lower = text.lower()
        matches = []
        
        # Exact matches
        exact_matches = self._find_exact_matches(text_lower)
        matches.extend(exact_matches)
        
        # Synonym matches
        synonym_matches = self._find_synonym_matches(text_lower)
        matches.extend(synonym_matches)
        
        # Fuzzy matches (for typos and variations)
        fuzzy_matches = self._find_fuzzy_matches(text_lower, confidence_threshold)
        matches.extend(fuzzy_matches)
        
        # Remove duplicates and sort by confidence
        unique_matches = self._deduplicate_matches(matches)
        unique_matches.sort(key=lambda x: x['confidence'], reverse=True)
        
        return unique_matches
    
    def _find_exact_matches(self, text):
        """Find exact skill name matches"""
        matches = []
        
        for skill_name, skill_data in self.skill_cache.items():
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(skill_name) + r'\b'
            if re.search(pattern, text, re.IGNORECASE):
                matches.append({
                    'skill_id': skill_data['id'],
                    'skill_name': skill_data['name'],
                    'category': skill_data['category'],
                    'subcategory': skill_data['subcategory'],
                    'weight': skill_data['weight'],
                    'confidence': 1.0,
                    'match_type': 'exact',
                    'matched_text': skill_name
                })
        
        return matches
    
    def _find_synonym_matches(self, text):
        """Find matches using skill synonyms"""
        matches = []
        
        for synonym, skill_list in self.synonym_cache.items():
            pattern = r'\b' + re.escape(synonym) + r'\b'
            if re.search(pattern, text, re.IGNORECASE):
                for skill_data in skill_list:
                    matches.append({
                        'skill_id': skill_data['id'],
                        'skill_name': skill_data['name'],
                        'category': skill_data['category'],
                        'subcategory': skill_data['subcategory'],
                        'weight': skill_data['weight'],
                        'confidence': 0.9,  # Slightly lower confidence for synonyms
                        'match_type': 'synonym',
                        'matched_text': synonym
                    })
        
        return matches
    
    def _find_fuzzy_matches(self, text, threshold=0.6):
        """Find fuzzy matches for handling typos and variations"""
        matches = []
        words_in_text = set(re.findall(r'\b\w+\b', text.lower()))
        
        for skill_name, skill_data in self.skill_cache.items():
            skill_words = skill_name.split()
            
            # For multi-word skills, check if all words have good matches
            if len(skill_words) > 1:
                word_matches = []
                for skill_word in skill_words:
                    best_match_ratio = 0
                    for text_word in words_in_text:
                        ratio = SequenceMatcher(None, skill_word, text_word).ratio()
                        best_match_ratio = max(best_match_ratio, ratio)
                    word_matches.append(best_match_ratio)
                
                # Average match ratio for multi-word skills
                avg_ratio = sum(word_matches) / len(word_matches) if word_matches else 0
                
                if avg_ratio >= threshold:
                    matches.append({
                        'skill_id': skill_data['id'],
                        'skill_name': skill_data['name'],
                        'category': skill_data['category'],
                        'subcategory': skill_data['subcategory'],
                        'weight': skill_data['weight'],
                        'confidence': avg_ratio * 0.8,  # Reduce confidence for fuzzy matches
                        'match_type': 'fuzzy',
                        'matched_text': skill_name
                    })
            else:
                # Single word skills
                skill_word = skill_words[0]
                for text_word in words_in_text:
                    ratio = SequenceMatcher(None, skill_word, text_word).ratio()
                    if ratio >= threshold:
                        matches.append({
                            'skill_id': skill_data['id'],
                            'skill_name': skill_data['name'],
                            'category': skill_data['category'],
                            'subcategory': skill_data['subcategory'],
                            'weight': skill_data['weight'],
                            'confidence': ratio * 0.8,
                            'match_type': 'fuzzy',
                            'matched_text': text_word
                        })
                        break  # Only add once per skill
        
        return matches
    
    def _deduplicate_matches(self, matches):
        """Remove duplicate matches, keeping the highest confidence"""
        skill_matches = {}
        
        for match in matches:
            skill_id = match['skill_id']
            if skill_id not in skill_matches or match['confidence'] > skill_matches[skill_id]['confidence']:
                skill_matches[skill_id] = match
        
        return list(skill_matches.values())
    
    def get_skill_by_name(self, skill_name):
        """Get skill data by name"""
        skill_name_lower = skill_name.lower()
        
        # Check exact match
        if skill_name_lower in self.skill_cache:
            return self.skill_cache[skill_name_lower]
        
        # Check synonyms
        if skill_name_lower in self.synonym_cache:
            return self.synonym_cache[skill_name_lower][0]  # Return first match
        
        return None
    
    def get_skills_by_category(self, category):
        """Get all skills in a specific category"""
        skills = []
        for skill_data in self.skill_cache.values():
            if skill_data['category'].lower() == category.lower():
                skills.append(skill_data)
        
        return skills
    
    def calculate_skill_similarity(self, skill1_name, skill2_name):
        """Calculate similarity between two skills"""
        skill1 = self.get_skill_by_name(skill1_name)
        skill2 = self.get_skill_by_name(skill2_name)
        
        if not skill1 or not skill2:
            return 0.0
        
        # Same skill
        if skill1['id'] == skill2['id']:
            return 1.0
        
        # Same category and subcategory
        if (skill1['category'] == skill2['category'] and 
            skill1['subcategory'] == skill2['subcategory']):
            return 0.7
        
        # Same category, different subcategory
        if skill1['category'] == skill2['category']:
            return 0.5
        
        # Different categories
        return 0.2
    
    def suggest_related_skills(self, skill_name, limit=5):
        """Suggest related skills based on category and subcategory"""
        base_skill = self.get_skill_by_name(skill_name)
        if not base_skill:
            return []
        
        related_skills = []
        
        for skill_data in self.skill_cache.values():
            if skill_data['id'] == base_skill['id']:
                continue  # Skip the same skill
            
            similarity = 0
            
            # Same subcategory
            if (skill_data['category'] == base_skill['category'] and 
                skill_data['subcategory'] == base_skill['subcategory']):
                similarity = 0.9
            # Same category
            elif skill_data['category'] == base_skill['category']:
                similarity = 0.6
            # Different category but high weight (popular skill)
            elif skill_data['weight'] >= 0.9:
                similarity = 0.3
            
            if similarity > 0:
                related_skills.append({
                    'skill_name': skill_data['name'],
                    'category': skill_data['category'],
                    'subcategory': skill_data['subcategory'],
                    'similarity': similarity,
                    'weight': skill_data['weight']
                })
        
        # Sort by similarity and weight
        related_skills.sort(key=lambda x: (x['similarity'], x['weight']), reverse=True)
        
        return related_skills[:limit]
    
    def get_skill_context_score(self, skill_name, text):
        """Calculate how well a skill is contextualized in the text"""
        if not text or not skill_name:
            return 0.0
        
        text_lower = text.lower()
        skill_lower = skill_name.lower()
        
        # Context indicators that suggest actual experience with the skill
        context_patterns = [
            f'experience.{{0,50}}{re.escape(skill_lower)}',
            f'skilled.{{0,20}}{re.escape(skill_lower)}',
            f'proficient.{{0,20}}{re.escape(skill_lower)}',
            f'expert.{{0,20}}{re.escape(skill_lower)}',
            f'worked.{{0,30}}{re.escape(skill_lower)}',
            f'used.{{0,20}}{re.escape(skill_lower)}',
            f'developed.{{0,30}}{re.escape(skill_lower)}',
            f'implemented.{{0,30}}{re.escape(skill_lower)}',
            f'built.{{0,30}}{re.escape(skill_lower)}',
            f'{re.escape(skill_lower)}.{{0,30}}project',
            f'{re.escape(skill_lower)}.{{0,30}}application',
            f'{re.escape(skill_lower)}.{{0,30}}system'
        ]
        
        context_score = 0.0
        for pattern in context_patterns:
            if re.search(pattern, text_lower):
                context_score += 0.15
        
        # Bonus for multiple mentions
        mention_count = len(re.findall(r'\b' + re.escape(skill_lower) + r'\b', text_lower))
        if mention_count > 1:
            context_score += min(0.3, mention_count * 0.1)
        
        return min(1.0, context_score)