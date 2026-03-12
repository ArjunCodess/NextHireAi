#!/usr/bin/env python3
"""
Database initialization script for SkillMatrix Platform
Run this script to set up the database with initial data
"""

import os
import sys
from data.database import init_db, get_db_connection
import json

def seed_job_role_skills():
    """Seed job role skills relationships"""
    print("Seeding job role skills...")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get job roles and skills
    cursor.execute('SELECT id, role_name FROM job_roles')
    job_roles = {row['role_name']: row['id'] for row in cursor.fetchall()}
    
    cursor.execute('SELECT id, skill_name FROM skills_taxonomy')
    skills = {row['skill_name']: row['id'] for row in cursor.fetchall()}
    
    # Define job role skill requirements
    job_role_skills = {
        'Full Stack Developer': [
            ('JavaScript', 1.0, True),
            ('HTML5', 0.9, True),
            ('CSS3', 0.9, True),
            ('React', 0.8, False),
            ('Node.js', 0.8, False),
            ('Python', 0.7, False),
            ('MySQL', 0.7, False),
            ('Git', 0.9, True),
        ],
        'Frontend Developer': [
            ('JavaScript', 1.0, True),
            ('HTML5', 1.0, True),
            ('CSS3', 1.0, True),
            ('React', 0.9, False),
            ('Vue.js', 0.7, False),
            ('Bootstrap', 0.6, False),
            ('SASS', 0.5, False),
        ],
        'Backend Developer': [
            ('Python', 0.9, False),
            ('Java', 0.8, False),
            ('Node.js', 0.8, False),
            ('MySQL', 0.8, True),
            ('PostgreSQL', 0.7, False),
            ('MongoDB', 0.6, False),
            ('Redis', 0.5, False),
            ('Docker', 0.7, False),
        ],
        'Data Scientist': [
            ('Python', 1.0, True),
            ('Machine Learning', 0.9, True),
            ('Pandas', 0.9, True),
            ('NumPy', 0.9, True),
            ('Scikit-learn', 0.8, False),
            ('TensorFlow', 0.7, False),
            ('PyTorch', 0.7, False),
            ('MySQL', 0.6, False),
        ],
        'Machine Learning Engineer': [
            ('Python', 1.0, True),
            ('Machine Learning', 1.0, True),
            ('Deep Learning', 0.9, True),
            ('TensorFlow', 0.8, False),
            ('PyTorch', 0.8, False),
            ('Docker', 0.7, False),
            ('AWS', 0.7, False),
            ('Git', 0.8, True),
        ],
        'DevOps Engineer': [
            ('Docker', 1.0, True),
            ('Kubernetes', 0.9, True),
            ('AWS', 0.9, False),
            ('Jenkins', 0.8, False),
            ('Git', 1.0, True),
            ('Terraform', 0.7, False),
            ('Python', 0.6, False),
        ],
        'Cloud Architect': [
            ('AWS', 1.0, True),
            ('Docker', 0.9, True),
            ('Kubernetes', 0.9, True),
            ('Terraform', 0.8, False),
            ('Python', 0.7, False),
            ('Jenkins', 0.6, False),
        ],
        'Software Engineer': [
            ('Python', 0.8, False),
            ('Java', 0.8, False),
            ('JavaScript', 0.7, False),
            ('Git', 1.0, True),
            ('MySQL', 0.6, False),
            ('Docker', 0.5, False),
        ],
    }
    
    # Insert job role skills
    for role_name, role_skills in job_role_skills.items():
        if role_name not in job_roles:
            continue
            
        job_role_id = job_roles[role_name]
        
        for skill_name, importance, is_mandatory in role_skills:
            if skill_name not in skills:
                continue
                
            skill_id = skills[skill_name]
            
            cursor.execute('''
                INSERT OR IGNORE INTO job_role_skills 
                (job_role_id, skill_id, importance_weight, is_mandatory)
                VALUES (?, ?, ?, ?)
            ''', (job_role_id, skill_id, importance, is_mandatory))
    
    conn.commit()
    conn.close()
    print("Job role skills seeded successfully!")

def seed_company_preferences():
    """Seed company skill preferences"""
    print("Seeding company skill preferences...")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get companies, job roles, and skills
    cursor.execute('SELECT id, company_name FROM companies')
    companies = {row['company_name']: row['id'] for row in cursor.fetchall()}
    
    cursor.execute('SELECT id, role_name FROM job_roles')
    job_roles = {row['role_name']: row['id'] for row in cursor.fetchall()}
    
    cursor.execute('SELECT id, skill_name FROM skills_taxonomy')
    skills = {row['skill_name']: row['id'] for row in cursor.fetchall()}
    
    # Define company preferences with more comprehensive data
    company_preferences = {
        'Google': {
            'Full Stack Developer': [
                ('Python', 1.0, 'High'),
                ('Go', 0.9, 'High'),
                ('JavaScript', 0.8, 'Medium'),
                ('React', 0.7, 'Medium'),
                ('Machine Learning', 0.7, 'Medium'),
                ('Docker', 0.6, 'Low'),
                ('Kubernetes', 0.6, 'Low'),
                ('Git', 0.9, 'High'),
            ],
            'Data Scientist': [
                ('Python', 1.0, 'High'),
                ('TensorFlow', 0.9, 'High'),
                ('Machine Learning', 1.0, 'High'),
                ('Deep Learning', 0.8, 'Medium'),
                ('Pandas', 0.8, 'Medium'),
                ('NumPy', 0.7, 'Medium'),
                ('Scikit-learn', 0.7, 'Low'),
                ('Go', 0.5, 'Low'),
            ],
            'Machine Learning Engineer': [
                ('Python', 1.0, 'High'),
                ('TensorFlow', 0.9, 'High'),
                ('Machine Learning', 1.0, 'High'),
                ('Deep Learning', 0.9, 'High'),
                ('Docker', 0.8, 'Medium'),
                ('Kubernetes', 0.7, 'Medium'),
                ('Go', 0.6, 'Low'),
                ('Git', 0.8, 'Medium'),
            ]
        },
        'Microsoft': {
            'Full Stack Developer': [
                ('C#', 1.0, 'High'),
                ('Azure', 0.9, 'High'),
                ('TypeScript', 0.8, 'Medium'),
                ('ASP.NET', 0.9, 'High'),
                ('React', 0.7, 'Medium'),
                ('SQL Server', 0.6, 'Low'),
                ('Docker', 0.6, 'Low'),
                ('Git', 0.8, 'Medium'),
            ],
            'Cloud Architect': [
                ('Azure', 1.0, 'High'),
                ('C#', 0.8, 'Medium'),
                ('Kubernetes', 0.9, 'High'),
                ('Docker', 0.8, 'Medium'),
                ('Terraform', 0.7, 'Medium'),
                ('ASP.NET', 0.6, 'Low'),
                ('SQL Server', 0.7, 'Medium'),
            ],
            'Backend Developer': [
                ('C#', 1.0, 'High'),
                ('ASP.NET', 0.9, 'High'),
                ('Azure', 0.8, 'Medium'),
                ('SQL Server', 0.8, 'Medium'),
                ('Docker', 0.6, 'Low'),
                ('Git', 0.7, 'Medium'),
            ]
        },
        'Amazon': {
            'Full Stack Developer': [
                ('AWS', 1.0, 'High'),
                ('Java', 0.9, 'High'),
                ('Python', 0.8, 'Medium'),
                ('React', 0.7, 'Medium'),
                ('Docker', 0.7, 'Medium'),
                ('Kubernetes', 0.6, 'Low'),
                ('Git', 0.8, 'Medium'),
                ('MySQL', 0.6, 'Low'),
            ],
            'Cloud Architect': [
                ('AWS', 1.0, 'High'),
                ('Terraform', 0.8, 'Medium'),
                ('Docker', 0.9, 'High'),
                ('Kubernetes', 0.8, 'Medium'),
                ('Java', 0.6, 'Low'),
                ('Python', 0.7, 'Medium'),
            ],
            'Backend Developer': [
                ('Java', 1.0, 'High'),
                ('AWS', 0.9, 'High'),
                ('Python', 0.7, 'Medium'),
                ('MySQL', 0.7, 'Medium'),
                ('Docker', 0.6, 'Low'),
                ('Git', 0.8, 'Medium'),
            ]
        },
        'Meta': {
            'Full Stack Developer': [
                ('React', 1.0, 'High'),
                ('Python', 0.8, 'Medium'),
                ('PHP', 0.9, 'High'),
                ('JavaScript', 0.9, 'High'),
                ('Node.js', 0.7, 'Medium'),
                ('MySQL', 0.6, 'Low'),
                ('Git', 0.8, 'Medium'),
            ],
            'Frontend Developer': [
                ('React', 1.0, 'High'),
                ('JavaScript', 1.0, 'High'),
                ('HTML5', 0.8, 'Medium'),
                ('CSS3', 0.8, 'Medium'),
                ('TypeScript', 0.7, 'Medium'),
                ('Git', 0.7, 'Medium'),
            ]
        },
        'Netflix': {
            'Full Stack Developer': [
                ('Java', 0.9, 'High'),
                ('Python', 0.8, 'Medium'),
                ('React', 0.8, 'Medium'),
                ('AWS', 0.9, 'High'),
                ('Docker', 0.7, 'Medium'),
                ('Kubernetes', 0.7, 'Medium'),
                ('Git', 0.8, 'Medium'),
            ],
            'Backend Developer': [
                ('Java', 1.0, 'High'),
                ('Python', 0.8, 'Medium'),
                ('AWS', 0.9, 'High'),
                ('MySQL', 0.7, 'Medium'),
                ('Docker', 0.8, 'Medium'),
                ('Git', 0.7, 'Medium'),
            ]
        },
        'Spotify': {
            'Full Stack Developer': [
                ('Java', 0.8, 'Medium'),
                ('Python', 0.9, 'High'),
                ('React', 0.8, 'Medium'),
                ('Google Cloud', 0.9, 'High'),
                ('Docker', 0.7, 'Medium'),
                ('Git', 0.8, 'Medium'),
            ],
            'Backend Developer': [
                ('Python', 1.0, 'High'),
                ('Java', 0.8, 'Medium'),
                ('Google Cloud', 0.9, 'High'),
                ('PostgreSQL', 0.7, 'Medium'),
                ('Docker', 0.7, 'Medium'),
                ('Git', 0.8, 'Medium'),
            ]
        },
        'Uber': {
            'Full Stack Developer': [
                ('Go', 0.9, 'High'),
                ('Python', 0.8, 'Medium'),
                ('React', 0.8, 'Medium'),
                ('Kubernetes', 0.9, 'High'),
                ('Docker', 0.8, 'Medium'),
                ('MySQL', 0.6, 'Low'),
                ('Git', 0.8, 'Medium'),
            ],
            'Backend Developer': [
                ('Go', 1.0, 'High'),
                ('Python', 0.8, 'Medium'),
                ('Kubernetes', 0.9, 'High'),
                ('Docker', 0.8, 'Medium'),
                ('MySQL', 0.7, 'Medium'),
                ('Git', 0.8, 'Medium'),
            ]
        },
        'Airbnb': {
            'Full Stack Developer': [
                ('Ruby', 0.9, 'High'),
                ('JavaScript', 0.8, 'Medium'),
                ('React', 0.9, 'High'),
                ('AWS', 0.8, 'Medium'),
                ('MySQL', 0.6, 'Low'),
                ('Git', 0.8, 'Medium'),
            ],
            'Frontend Developer': [
                ('React', 1.0, 'High'),
                ('JavaScript', 1.0, 'High'),
                ('HTML5', 0.8, 'Medium'),
                ('CSS3', 0.8, 'Medium'),
                ('Git', 0.7, 'Medium'),
            ]
        }
    }
    
    # Insert company preferences
    for company_name, company_roles in company_preferences.items():
        if company_name not in companies:
            continue
            
        company_id = companies[company_name]
        
        for role_name, role_preferences in company_roles.items():
            if role_name not in job_roles:
                continue
                
            job_role_id = job_roles[role_name]
            
            for skill_name, preference_weight, priority in role_preferences:
                if skill_name not in skills:
                    continue
                    
                skill_id = skills[skill_name]
                
                cursor.execute('''
                    INSERT OR IGNORE INTO company_skill_preferences 
                    (company_id, job_role_id, skill_id, preference_weight, priority_level)
                    VALUES (?, ?, ?, ?, ?)
                ''', (company_id, job_role_id, skill_id, preference_weight, priority))
    
    conn.commit()
    conn.close()
    print("Company skill preferences seeded successfully!")

def main():
    """Main initialization function"""
    print("Initializing SkillMatrix Platform Database...")
    print("=" * 50)
    
    # Initialize database schema
    print("Creating database schema...")
    init_db()
    print("Database schema created successfully!")
    
    # Seed additional data
    seed_job_role_skills()
    seed_company_preferences()
    
    print("=" * 50)
    print("Database initialization completed successfully!")
    print("\nYou can now run the application with:")
    print("python app.py")

if __name__ == '__main__':
    main()