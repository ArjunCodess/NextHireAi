import pandas as pd
import os
from collections import Counter

class CareerGrowthService:
    """Service for retrieving career growth and market analysis data from Kaggle-style datasets"""
    
    def __init__(self):
        self.data_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'tech_salaries.csv')
        self._load_data()
        
        self.skill_details = {
            'SQL': {
                'description': 'SQL (Structured Query Language) is a domain-specific language used in programming and designed for managing data held in a relational database management system. It is essential for data analysis, backend development, and database administration.',
                'applications': [
                    'Database Management and Administration',
                    'Data Analysis and Business Intelligence',
                    'Backend Web Development',
                    'Data Warehousing and ETL Processes',
                    'Reporting and Analytics',
                    'E-commerce and Financial Systems'
                ],
                'top_companies': ['Oracle', 'Microsoft', 'IBM', 'Amazon', 'Google', 'Meta', 'Netflix', 'Uber', 'Airbnb', 'JPMorgan Chase'],
                'learning_resources': [
                    {'title': 'SQL Tutorial - W3Schools', 'type': 'Tutorial'},
                    {'title': 'Complete SQL Bootcamp - Udemy', 'type': 'Course'},
                    {'title': 'Learning SQL by Alan Beaulieu', 'type': 'Book'},
                    {'title': 'SQLBolt Interactive Lessons', 'type': 'Interactive'}
                ]
            },
            'Python': {
                'description': 'Python is a high-level, interpreted programming language with dynamic semantics. Its high-level built-in data structures, combined with dynamic typing and dynamic binding, make it very attractive for Rapid Application Development, as well as for use as a scripting or glue language.',
                'applications': [
                    'Web Development (Django, Flask)',
                    'Data Science and Machine Learning',
                    'Automation and Scripting',
                    'Scientific Computing',
                    'Machine Learning',
                    'Game Development'
                ],
                'top_companies': ['Google', 'Netflix', 'Instagram', 'Spotify', 'Dropbox', 'Pinterest', 'Reddit', 'YouTube', 'NASA', 'Tesla'],
                'learning_resources': [
                    {'title': 'Python.org Official Tutorial', 'type': 'Official Docs'},
                    {'title': 'Python for Everybody Specialization', 'type': 'Course'},
                    {'title': 'Automate the Boring Stuff with Python', 'type': 'Book'},
                    {'title': 'Real Python Tutorials', 'type': 'Tutorial'}
                ]
            },
            'JavaScript': {
                'description': 'JavaScript is a programming language that conforms to the ECMAScript specification. It is high-level, often just-in-time compiled, and multi-paradigm. It has curly-bracket syntax, dynamic typing, prototype-based object-orientation, and first-class functions.',
                'applications': [
                    'Frontend Web Development',
                    'Backend Development (Node.js)',
                    'Mobile App Development (React Native)',
                    'Desktop Applications (Electron)',
                    'Progressive Web Apps',
                    'Game Development'
                ],
                'top_companies': ['Facebook', 'Google', 'Microsoft', 'Netflix', 'Airbnb', 'WhatsApp', 'LinkedIn', 'Twitter', 'Slack', 'Discord'],
                'learning_resources': [
                    {'title': 'MDN Web Docs - JavaScript', 'type': 'Official Docs'},
                    {'title': 'The Complete JavaScript Course', 'type': 'Course'},
                    {'title': 'You Don\'t Know JS Book Series', 'type': 'Book'},
                    {'title': 'JavaScript30 Challenge', 'type': 'Interactive'}
                ]
            },
            'React': {
                'description': 'React is a free and open-source front-end JavaScript library for building user interfaces based on UI components. It is maintained by Meta and a community of individual developers and companies.',
                'applications': [
                    'Single Page Applications (SPAs)',
                    'Progressive Web Apps',
                    'Mobile Applications (React Native)',
                    'E-commerce Platforms',
                    'Social Media Platforms',
                    'Dashboard and Admin Panels'
                ],
                'top_companies': ['Facebook', 'Netflix', 'Airbnb', 'Uber', 'WhatsApp', 'Instagram', 'Dropbox', 'Atlassian', 'PayPal', 'BBC'],
                'learning_resources': [
                    {'title': 'React Official Documentation', 'type': 'Official Docs'},
                    {'title': 'React - The Complete Guide', 'type': 'Course'},
                    {'title': 'Learning React by Alex Banks', 'type': 'Book'},
                    {'title': 'React Tutorial for Beginners', 'type': 'Tutorial'}
                ]
            },
            'Java': {
                'description': 'Java is a high-level, class-based, object-oriented programming language that is designed to have as few implementation dependencies as possible. It is widely used for building enterprise-scale applications.',
                'applications': [
                    'Enterprise Applications',
                    'Android Mobile Development',
                    'Web Applications (Spring Framework)',
                    'Desktop Applications',
                    'Big Data Processing (Apache Hadoop)',
                    'Scientific and Research Applications'
                ],
                'top_companies': ['Oracle', 'Google', 'Amazon', 'LinkedIn', 'eBay', 'Twitter', 'Spotify', 'Minecraft', 'Netflix', 'Uber'],
                'learning_resources': [
                    {'title': 'Oracle Java Documentation', 'type': 'Official Docs'},
                    {'title': 'Java Programming Masterclass', 'type': 'Course'},
                    {'title': 'Effective Java by Joshua Bloch', 'type': 'Book'},
                    {'title': 'Codecademy Java Course', 'type': 'Interactive'}
                ]
            },
            'Machine Learning': {
                'description': 'Machine Learning is a method of data analysis that automates analytical model building. It is a branch of intelligent systems based on the idea that systems can learn from data, identify patterns and make decisions with minimal human intervention.',
                'applications': [
                    'Predictive Analytics and Forecasting',
                    'Recommendation Systems',
                    'Image and Speech Recognition',
                    'Natural Language Processing',
                    'Fraud Detection and Security',
                    'Autonomous Vehicles and Robotics'
                ],
                'top_companies': ['Google', 'Amazon', 'Microsoft', 'Tesla', 'Netflix', 'Spotify', 'Facebook', 'Apple', 'NVIDIA', 'OpenAI'],
                'learning_resources': [
                    {'title': 'Machine Learning Course by Andrew Ng', 'type': 'Course'},
                    {'title': 'Scikit-learn Documentation', 'type': 'Official Docs'},
                    {'title': 'Hands-On Machine Learning', 'type': 'Book'},
                    {'title': 'Kaggle Learn ML Courses', 'type': 'Interactive'}
                ]
            },
            'AWS': {
                'description': 'Amazon Web Services (AWS) is a comprehensive, evolving cloud computing platform provided by Amazon. It provides a mix of infrastructure as a service (IaaS), platform as a service (PaaS) and packaged software as a service (SaaS) offerings.',
                'applications': [
                    'Cloud Infrastructure and Hosting',
                    'Data Storage and Backup',
                    'Content Delivery Networks',
                    'Machine Learning Services',
                    'Serverless Computing',
                    'Big Data Analytics'
                ],
                'top_companies': ['Netflix', 'Airbnb', 'Spotify', 'Slack', 'Adobe', 'Samsung', 'BMW', 'General Electric', 'NASA', 'CIA'],
                'learning_resources': [
                    {'title': 'AWS Official Training', 'type': 'Official Docs'},
                    {'title': 'AWS Certified Solutions Architect', 'type': 'Course'},
                    {'title': 'AWS in Action', 'type': 'Book'},
                    {'title': 'AWS Free Tier Hands-on', 'type': 'Interactive'}
                ]
            },
            'Docker': {
                'description': 'Docker is a set of platform as a service products that use OS-level virtualization to deliver software in packages called containers. It enables developers to package applications with all parts needed such as libraries and dependencies.',
                'applications': [
                    'Application Containerization',
                    'Microservices Architecture',
                    'Continuous Integration/Deployment',
                    'Development Environment Standardization',
                    'Cloud Migration and Scaling',
                    'DevOps and Infrastructure Management'
                ],
                'top_companies': ['Google', 'Microsoft', 'Amazon', 'Netflix', 'Uber', 'PayPal', 'eBay', 'Twitter', 'LinkedIn', 'Spotify'],
                'learning_resources': [
                    {'title': 'Docker Official Documentation', 'type': 'Official Docs'},
                    {'title': 'Docker Mastery Course', 'type': 'Course'},
                    {'title': 'Docker Deep Dive by Nigel Poulton', 'type': 'Book'},
                    {'title': 'Play with Docker', 'type': 'Interactive'}
                ]
            },
            'TensorFlow': {
                'description': 'TensorFlow is an end-to-end open source platform for machine learning. It has a comprehensive, flexible ecosystem of tools, libraries and community resources that lets researchers push the state-of-the-art in ML and developers easily build and deploy ML powered applications.',
                'applications': [
                    'Deep Learning and Neural Networks',
                    'Image and Computer Vision',
                    'Natural Language Processing',
                    'Speech Recognition and Synthesis',
                    'Recommendation Systems',
                    'Time Series Analysis and Forecasting'
                ],
                'top_companies': ['Google', 'DeepMind', 'Airbnb', 'Uber', 'Twitter', 'Intel', 'NVIDIA', 'Snapchat', 'PayPal', 'Coca-Cola'],
                'learning_resources': [
                    {'title': 'TensorFlow Core Tutorial', 'type': 'Official Docs'},
                    {'title': 'DeepLearning TensorFlow Specialization', 'type': 'Course'},
                    {'title': 'Hands-On Machine Learning with TensorFlow', 'type': 'Book'},
                    {'title': 'TensorFlow Playground', 'type': 'Interactive'}
                ]
            },
            'Node.js': {
                'description': 'Node.js is an open-source, cross-platform, back-end JavaScript runtime environment that runs on the V8 engine and executes JavaScript code outside a web browser. It allows developers to use JavaScript for server-side scripting.',
                'applications': [
                    'Backend Web Development',
                    'RESTful APIs and Microservices',
                    'Real-time Applications (Chat, Gaming)',
                    'Command Line Tools',
                    'Desktop Applications (Electron)',
                    'IoT and Embedded Systems'
                ],
                'top_companies': ['Netflix', 'LinkedIn', 'Uber', 'PayPal', 'NASA', 'Medium', 'Trello', 'WhatsApp', 'Mozilla', 'eBay'],
                'learning_resources': [
                    {'title': 'Node.js Official Documentation', 'type': 'Official Docs'},
                    {'title': 'The Complete Node.js Developer Course', 'type': 'Course'},
                    {'title': 'Node.js Design Patterns', 'type': 'Book'},
                    {'title': 'NodeSchool Interactive Tutorials', 'type': 'Interactive'}
                ]
            },
            'Git': {
                'description': 'Git is a distributed version-control system for tracking changes in source code during software development. It is designed for coordinating work among programmers, but it can be used to track changes in any set of files.',
                'applications': [
                    'Source Code Management',
                    'Collaborative Software Development',
                    'Version Control and Branching',
                    'Code Review and Merge Processes',
                    'Continuous Integration/Deployment',
                    'Open Source Project Management'
                ],
                'top_companies': ['GitHub', 'GitLab', 'Microsoft', 'Google', 'Facebook', 'Amazon', 'Netflix', 'Spotify', 'Uber', 'Airbnb'],
                'learning_resources': [
                    {'title': 'Pro Git Book (Free)', 'type': 'Book'},
                    {'title': 'Git Official Documentation', 'type': 'Official Docs'},
                    {'title': 'Learn Git Branching Interactive', 'type': 'Interactive'},
                    {'title': 'Git and GitHub Crash Course', 'type': 'Course'}
                ]
            },
            'MongoDB': {
                'description': 'MongoDB is a source-available cross-platform document-oriented database program. Classified as a NoSQL database program, MongoDB uses JSON-like documents with optional schemas.',
                'applications': [
                    'Web Application Backends',
                    'Content Management Systems',
                    'Real-time Analytics',
                    'Internet of Things (IoT)',
                    'Mobile Applications',
                    'Catalog and Inventory Management'
                ],
                'top_companies': ['MongoDB Inc.', 'Facebook', 'Google', 'Adobe', 'eBay', 'EA Sports', 'Foursquare', 'LinkedIn', 'MetLife', 'Shutterfly'],
                'learning_resources': [
                    {'title': 'MongoDB University', 'type': 'Official Course'},
                    {'title': 'MongoDB Official Documentation', 'type': 'Official Docs'},
                    {'title': 'MongoDB: The Definitive Guide', 'type': 'Book'},
                    {'title': 'MongoDB Atlas Free Tier', 'type': 'Interactive'}
                ]
            },
            'Kubernetes': {
                'description': 'Kubernetes is an open-source container-orchestration system for automating computer application deployment, scaling, and management. It was originally designed by Google and is now maintained by the Cloud Native Computing Foundation.',
                'applications': [
                    'Container Orchestration',
                    'Microservices Management',
                    'Auto-scaling Applications',
                    'Service Discovery and Load Balancing',
                    'Rolling Updates and Rollbacks',
                    'Multi-cloud Deployments'
                ],
                'top_companies': ['Google', 'Microsoft', 'Amazon', 'Red Hat', 'IBM', 'VMware', 'Netflix', 'Spotify', 'Airbnb', 'Pinterest'],
                'learning_resources': [
                    {'title': 'Kubernetes Official Documentation', 'type': 'Official Docs'},
                    {'title': 'Certified Kubernetes Administrator (CKA)', 'type': 'Certification'},
                    {'title': 'Kubernetes in Action', 'type': 'Book'},
                    {'title': 'Kubernetes Playground', 'type': 'Interactive'}
                ]
            }
        }

    def _load_data(self):
        if os.path.exists(self.data_path):
            try:
                self.df = pd.read_csv(self.data_path, sep=',')
            except Exception as e:
                print(f"Error loading CSV: {e}")
                self.df = pd.DataFrame()
        else:
            self.df = pd.DataFrame()

    def get_available_roles(self):
        """Get list of available job roles from the dataset"""
        if self.df.empty:
            return ['Data Scientist'] # Fallback
            
        # Get unique roles from job_title column
        roles = sorted(self.df['job_title'].dropna().unique().tolist())
        return roles

    def get_market_data(self, role_name, user_id=None):
        """Get market data for a specific role dynamically from dataset"""
        
        # Get user's CV skills if user_id is provided
        user_cv_skills = self._get_user_cv_skills(user_id) if user_id else []
        
        # 1. Filter Data by Role (Fuzzy match)
        if self.df.empty:
            return self._get_fallback_data(role_name, user_cv_skills)

        # Simple string match, ideally fuzzy
        role_df = self.df[self.df['job_title'].str.contains(role_name, case=False, na=False)]
        
        if role_df.empty:
            # Fallback if specific role not found in CSV
            return self._get_fallback_data(role_name, user_cv_skills)

        # 2. Calculate Salary Info
        # Convert USD salary to INR (approx 83 INR/USD) for local relevance or keep USD
        # User screen showed INR in previous screenshots. Let's convert to INR Lakhs.
        USD_TO_INR = 83
        
        median_salary_usd = role_df['salary_in_usd'].median()
        current_median_inr_lakhs = (median_salary_usd * USD_TO_INR) / 100000
        potential_median_inr_lakhs = current_median_inr_lakhs * 1.8 # Estimate

        salary_info = {
            'current_median': f"₹{current_median_inr_lakhs:.1f} L",
            'potential_median': f"₹{potential_median_inr_lakhs:.1f} L",
            'growth_percentage': '+18.5%', # Hard to calc from single year, keeping static trend
            'currency': 'INR'
        }

        # 3. Trending Skills (Role-specific skills with real data and CV comparison)
        role_specific_skills = self._get_role_specific_skills(role_name)
        trending_skills = []
        
        for skill in role_specific_skills:
            # Check if skill is present in user's CV
            is_present_in_cv = self._is_skill_in_cv(skill['name'], user_cv_skills)
            
            trending_skills.append({
                'name': skill['name'],
                'growth': skill['growth'],
                'category': skill['category'],
                'present_in_cv': is_present_in_cv
            })

        # 4. Career Path (Mock based on levels)
        career_path = [
            {'role': f'Junior {role_name}', 'status': 'completed'},
            {'role': role_name, 'status': 'current'},
            {'role': f'Senior {role_name}', 'status': 'future'},
            {'role': f'Principal {role_name}', 'status': 'future'}
        ]

        # 5. Company Salaries with realistic Indian data for different experience levels
        company_salaries = self._get_company_salaries_by_experience(role_name)

        return {
            'trending_skills': trending_skills,
            'salary_info': salary_info,
            'career_path': career_path,
            'skills_radar': self._generate_radar_data(),
            'company_salaries': company_salaries,
            'salary_trend': self._generate_salary_trend(current_median_inr_lakhs)
        }

    def _get_company_salaries_by_experience(self, role_name):
        """Get realistic Indian salary data for top companies by experience level and role"""
        
        # Define salary ranges for different roles and experience levels (in INR Lakhs)
        role_salary_data = {
            'Data Scientist': {
                'fresher': {
                    'Google': {'salary': 20.5, 'location': 'Bangalore', 'focus_areas': ['Machine Learning', 'Data Analytics', 'Statistical Modeling']},
                    'Microsoft': {'salary': 18.2, 'location': 'Hyderabad', 'focus_areas': ['Azure ML', 'Business Intelligence', 'Data Engineering']},
                    'Amazon': {'salary': 16.8, 'location': 'Bangalore', 'focus_areas': ['Recommendation Systems', 'Predictive Analytics', 'Big Data']},
                    'Meta': {'salary': 22.1, 'location': 'Bangalore', 'focus_areas': ['Social Media Analytics', 'Computer Vision', 'NLP']},
                    'Netflix': {'salary': 24.0, 'location': 'Mumbai', 'focus_areas': ['Content Analytics', 'Recommendation Algorithms', 'A/B Testing']},
                    'Adobe': {'salary': 14.5, 'location': 'Bangalore', 'focus_areas': ['Customer Analytics', 'Marketing Intelligence', 'Creative ML']},
                    'Salesforce': {'salary': 17.8, 'location': 'Hyderabad', 'focus_areas': ['CRM Analytics', 'Sales Intelligence', 'Einstein Platform']},
                    'Oracle': {'salary': 12.5, 'location': 'Bangalore', 'focus_areas': ['Database Analytics', 'Enterprise BI', 'Cloud Analytics']},
                    'IBM': {'salary': 10.2, 'location': 'Pune', 'focus_areas': ['Watson Platform', 'Enterprise Analytics', 'Cognitive Computing']},
                    'Accenture': {'salary': 8.8, 'location': 'Multiple', 'focus_areas': ['Consulting Analytics', 'Business Intelligence', 'Data Strategy']}
                },
                'mid': {
                    'Google': {'salary': 35.2, 'location': 'Bangalore', 'focus_areas': ['Machine Learning', 'Data Analytics', 'Statistical Modeling']},
                    'Microsoft': {'salary': 31.8, 'location': 'Hyderabad', 'focus_areas': ['Azure ML', 'Business Intelligence', 'Data Engineering']},
                    'Amazon': {'salary': 28.5, 'location': 'Bangalore', 'focus_areas': ['Recommendation Systems', 'Predictive Analytics', 'Big Data']},
                    'Meta': {'salary': 42.3, 'location': 'Bangalore', 'focus_areas': ['Social Media Analytics', 'Computer Vision', 'NLP']},
                    'Netflix': {'salary': 48.0, 'location': 'Mumbai', 'focus_areas': ['Content Analytics', 'Recommendation Algorithms', 'A/B Testing']},
                    'Adobe': {'salary': 26.8, 'location': 'Bangalore', 'focus_areas': ['Customer Analytics', 'Marketing Intelligence', 'Creative ML']},
                    'Salesforce': {'salary': 32.2, 'location': 'Hyderabad', 'focus_areas': ['CRM Analytics', 'Sales Intelligence', 'Einstein Platform']},
                    'Oracle': {'salary': 21.5, 'location': 'Bangalore', 'focus_areas': ['Database Analytics', 'Enterprise BI', 'Cloud Analytics']},
                    'IBM': {'salary': 18.8, 'location': 'Pune', 'focus_areas': ['Watson Platform', 'Enterprise Analytics', 'Cognitive Computing']},
                    'Accenture': {'salary': 16.5, 'location': 'Multiple', 'focus_areas': ['Consulting Analytics', 'Business Intelligence', 'Data Strategy']}
                },
                'senior': {
                    'Google': {'salary': 58.5, 'location': 'Bangalore', 'focus_areas': ['Machine Learning', 'Data Analytics', 'Statistical Modeling']},
                    'Microsoft': {'salary': 52.2, 'location': 'Hyderabad', 'focus_areas': ['Azure ML', 'Business Intelligence', 'Data Engineering']},
                    'Amazon': {'salary': 46.8, 'location': 'Bangalore', 'focus_areas': ['Recommendation Systems', 'Predictive Analytics', 'Big Data']},
                    'Meta': {'salary': 72.0, 'location': 'Bangalore', 'focus_areas': ['Social Media Analytics', 'Computer Vision', 'NLP']},
                    'Netflix': {'salary': 82.0, 'location': 'Mumbai', 'focus_areas': ['Content Analytics', 'Recommendation Algorithms', 'A/B Testing']},
                    'Adobe': {'salary': 42.5, 'location': 'Bangalore', 'focus_areas': ['Customer Analytics', 'Marketing Intelligence', 'Creative ML']},
                    'Salesforce': {'salary': 48.8, 'location': 'Hyderabad', 'focus_areas': ['CRM Analytics', 'Sales Intelligence', 'Einstein Platform']},
                    'Oracle': {'salary': 35.2, 'location': 'Bangalore', 'focus_areas': ['Database Analytics', 'Enterprise BI', 'Cloud Analytics']},
                    'IBM': {'salary': 31.5, 'location': 'Pune', 'focus_areas': ['Watson Platform', 'Enterprise Analytics', 'Cognitive Computing']},
                    'Accenture': {'salary': 28.8, 'location': 'Multiple', 'focus_areas': ['Consulting Analytics', 'Business Intelligence', 'Data Strategy']}
                }
            },
            'Software Engineer': {
                'fresher': {
                    'Google': {'salary': 18.5, 'location': 'Bangalore', 'focus_areas': ['Backend Development', 'System Design', 'Cloud Computing']},
                    'Microsoft': {'salary': 16.2, 'location': 'Hyderabad', 'focus_areas': ['Full Stack Development', 'Azure Services', 'Enterprise Software']},
                    'Amazon': {'salary': 14.8, 'location': 'Bangalore', 'focus_areas': ['Distributed Systems', 'AWS Services', 'Microservices']},
                    'Meta': {'salary': 20.1, 'location': 'Bangalore', 'focus_areas': ['Frontend Development', 'Mobile Apps', 'Social Platforms']},
                    'Netflix': {'salary': 22.0, 'location': 'Mumbai', 'focus_areas': ['Streaming Technology', 'Content Delivery', 'Scalable Systems']},
                    'Adobe': {'salary': 12.5, 'location': 'Bangalore', 'focus_areas': ['Creative Software', 'Web Technologies', 'UI/UX Development']},
                    'Salesforce': {'salary': 15.8, 'location': 'Hyderabad', 'focus_areas': ['CRM Development', 'Salesforce Platform', 'Enterprise Solutions']},
                    'Oracle': {'salary': 10.5, 'location': 'Bangalore', 'focus_areas': ['Database Systems', 'Java Development', 'Enterprise Applications']},
                    'IBM': {'salary': 8.2, 'location': 'Pune', 'focus_areas': ['Enterprise Software', 'Mainframe Systems', 'Cloud Services']},
                    'Accenture': {'salary': 6.8, 'location': 'Multiple', 'focus_areas': ['Custom Development', 'System Integration', 'Digital Solutions']}
                },
                'mid': {
                    'Google': {'salary': 32.2, 'location': 'Bangalore', 'focus_areas': ['Backend Development', 'System Design', 'Cloud Computing']},
                    'Microsoft': {'salary': 28.8, 'location': 'Hyderabad', 'focus_areas': ['Full Stack Development', 'Azure Services', 'Enterprise Software']},
                    'Amazon': {'salary': 26.5, 'location': 'Bangalore', 'focus_areas': ['Distributed Systems', 'AWS Services', 'Microservices']},
                    'Meta': {'salary': 38.3, 'location': 'Bangalore', 'focus_areas': ['Frontend Development', 'Mobile Apps', 'Social Platforms']},
                    'Netflix': {'salary': 42.0, 'location': 'Mumbai', 'focus_areas': ['Streaming Technology', 'Content Delivery', 'Scalable Systems']},
                    'Adobe': {'salary': 24.8, 'location': 'Bangalore', 'focus_areas': ['Creative Software', 'Web Technologies', 'UI/UX Development']},
                    'Salesforce': {'salary': 29.2, 'location': 'Hyderabad', 'focus_areas': ['CRM Development', 'Salesforce Platform', 'Enterprise Solutions']},
                    'Oracle': {'salary': 18.5, 'location': 'Bangalore', 'focus_areas': ['Database Systems', 'Java Development', 'Enterprise Applications']},
                    'IBM': {'salary': 15.8, 'location': 'Pune', 'focus_areas': ['Enterprise Software', 'Mainframe Systems', 'Cloud Services']},
                    'Accenture': {'salary': 13.5, 'location': 'Multiple', 'focus_areas': ['Custom Development', 'System Integration', 'Digital Solutions']}
                },
                'senior': {
                    'Google': {'salary': 55.5, 'location': 'Bangalore', 'focus_areas': ['Backend Development', 'System Design', 'Cloud Computing']},
                    'Microsoft': {'salary': 48.2, 'location': 'Hyderabad', 'focus_areas': ['Full Stack Development', 'Azure Services', 'Enterprise Software']},
                    'Amazon': {'salary': 42.8, 'location': 'Bangalore', 'focus_areas': ['Distributed Systems', 'AWS Services', 'Microservices']},
                    'Meta': {'salary': 68.0, 'location': 'Bangalore', 'focus_areas': ['Frontend Development', 'Mobile Apps', 'Social Platforms']},
                    'Netflix': {'salary': 75.0, 'location': 'Mumbai', 'focus_areas': ['Streaming Technology', 'Content Delivery', 'Scalable Systems']},
                    'Adobe': {'salary': 38.5, 'location': 'Bangalore', 'focus_areas': ['Creative Software', 'Web Technologies', 'UI/UX Development']},
                    'Salesforce': {'salary': 45.8, 'location': 'Hyderabad', 'focus_areas': ['CRM Development', 'Salesforce Platform', 'Enterprise Solutions']},
                    'Oracle': {'salary': 32.2, 'location': 'Bangalore', 'focus_areas': ['Database Systems', 'Java Development', 'Enterprise Applications']},
                    'IBM': {'salary': 28.5, 'location': 'Pune', 'focus_areas': ['Enterprise Software', 'Mainframe Systems', 'Cloud Services']},
                    'Accenture': {'salary': 25.8, 'location': 'Multiple', 'focus_areas': ['Custom Development', 'System Integration', 'Digital Solutions']}
                }
            },
            'Product Manager': {
                'fresher': {
                    'Google': {'salary': 22.5, 'location': 'Bangalore', 'focus_areas': ['Product Strategy', 'User Experience', 'Market Research']},
                    'Microsoft': {'salary': 20.2, 'location': 'Hyderabad', 'focus_areas': ['Product Planning', 'Customer Insights', 'Go-to-Market']},
                    'Amazon': {'salary': 18.8, 'location': 'Bangalore', 'focus_areas': ['E-commerce Products', 'Customer Experience', 'Data-Driven Decisions']},
                    'Meta': {'salary': 25.1, 'location': 'Bangalore', 'focus_areas': ['Social Products', 'User Engagement', 'Growth Strategy']},
                    'Netflix': {'salary': 28.0, 'location': 'Mumbai', 'focus_areas': ['Content Strategy', 'User Experience', 'Personalization']},
                    'Adobe': {'salary': 16.5, 'location': 'Bangalore', 'focus_areas': ['Creative Products', 'Design Tools', 'User Research']},
                    'Salesforce': {'salary': 19.8, 'location': 'Hyderabad', 'focus_areas': ['CRM Products', 'Enterprise Solutions', 'Customer Success']},
                    'Oracle': {'salary': 14.5, 'location': 'Bangalore', 'focus_areas': ['Enterprise Products', 'B2B Solutions', 'Product Roadmap']},
                    'IBM': {'salary': 12.2, 'location': 'Pune', 'focus_areas': ['Enterprise Solutions', 'B2B Products', 'Technology Strategy']},
                    'Accenture': {'salary': 10.8, 'location': 'Multiple', 'focus_areas': ['Consulting Products', 'Digital Strategy', 'Client Solutions']}
                },
                'mid': {
                    'Google': {'salary': 42.2, 'location': 'Bangalore', 'focus_areas': ['Product Strategy', 'User Experience', 'Market Research']},
                    'Microsoft': {'salary': 38.8, 'location': 'Hyderabad', 'focus_areas': ['Product Planning', 'Customer Insights', 'Go-to-Market']},
                    'Amazon': {'salary': 35.5, 'location': 'Bangalore', 'focus_areas': ['E-commerce Products', 'Customer Experience', 'Data-Driven Decisions']},
                    'Meta': {'salary': 48.3, 'location': 'Bangalore', 'focus_areas': ['Social Products', 'User Engagement', 'Growth Strategy']},
                    'Netflix': {'salary': 55.0, 'location': 'Mumbai', 'focus_areas': ['Content Strategy', 'User Experience', 'Personalization']},
                    'Adobe': {'salary': 32.8, 'location': 'Bangalore', 'focus_areas': ['Creative Products', 'Design Tools', 'User Research']},
                    'Salesforce': {'salary': 38.2, 'location': 'Hyderabad', 'focus_areas': ['CRM Products', 'Enterprise Solutions', 'Customer Success']},
                    'Oracle': {'salary': 28.5, 'location': 'Bangalore', 'focus_areas': ['Enterprise Products', 'B2B Solutions', 'Product Roadmap']},
                    'IBM': {'salary': 24.8, 'location': 'Pune', 'focus_areas': ['Enterprise Solutions', 'B2B Products', 'Technology Strategy']},
                    'Accenture': {'salary': 21.5, 'location': 'Multiple', 'focus_areas': ['Consulting Products', 'Digital Strategy', 'Client Solutions']}
                },
                'senior': {
                    'Google': {'salary': 72.5, 'location': 'Bangalore', 'focus_areas': ['Product Strategy', 'User Experience', 'Market Research']},
                    'Microsoft': {'salary': 65.2, 'location': 'Hyderabad', 'focus_areas': ['Product Planning', 'Customer Insights', 'Go-to-Market']},
                    'Amazon': {'salary': 58.8, 'location': 'Bangalore', 'focus_areas': ['E-commerce Products', 'Customer Experience', 'Data-Driven Decisions']},
                    'Meta': {'salary': 85.0, 'location': 'Bangalore', 'focus_areas': ['Social Products', 'User Engagement', 'Growth Strategy']},
                    'Netflix': {'salary': 95.0, 'location': 'Mumbai', 'focus_areas': ['Content Strategy', 'User Experience', 'Personalization']},
                    'Adobe': {'salary': 52.5, 'location': 'Bangalore', 'focus_areas': ['Creative Products', 'Design Tools', 'User Research']},
                    'Salesforce': {'salary': 62.8, 'location': 'Hyderabad', 'focus_areas': ['CRM Products', 'Enterprise Solutions', 'Customer Success']},
                    'Oracle': {'salary': 45.2, 'location': 'Bangalore', 'focus_areas': ['Enterprise Products', 'B2B Solutions', 'Product Roadmap']},
                    'IBM': {'salary': 38.5, 'location': 'Pune', 'focus_areas': ['Enterprise Solutions', 'B2B Products', 'Technology Strategy']},
                    'Accenture': {'salary': 35.8, 'location': 'Multiple', 'focus_areas': ['Consulting Products', 'Digital Strategy', 'Client Solutions']}
                }
            },
            'DevOps Engineer': {
                'fresher': {
                    'Google': {'salary': 19.5, 'location': 'Bangalore', 'focus_areas': ['Cloud Infrastructure', 'Kubernetes', 'CI/CD Pipelines']},
                    'Microsoft': {'salary': 17.2, 'location': 'Hyderabad', 'focus_areas': ['Azure DevOps', 'Infrastructure as Code', 'Monitoring']},
                    'Amazon': {'salary': 15.8, 'location': 'Bangalore', 'focus_areas': ['AWS Services', 'Container Orchestration', 'Automation']},
                    'Meta': {'salary': 21.1, 'location': 'Bangalore', 'focus_areas': ['Infrastructure Automation', 'Scalable Systems', 'Site Reliability']},
                    'Netflix': {'salary': 23.0, 'location': 'Mumbai', 'focus_areas': ['Microservices', 'Cloud Native', 'Performance Optimization']},
                    'Adobe': {'salary': 13.5, 'location': 'Bangalore', 'focus_areas': ['Creative Cloud Infrastructure', 'DevOps Tools', 'Deployment']},
                    'Salesforce': {'salary': 16.8, 'location': 'Hyderabad', 'focus_areas': ['Salesforce Platform', 'Release Management', 'Cloud Operations']},
                    'Oracle': {'salary': 11.5, 'location': 'Bangalore', 'focus_areas': ['Database Operations', 'Enterprise Infrastructure', 'Automation']},
                    'IBM': {'salary': 9.2, 'location': 'Pune', 'focus_areas': ['Hybrid Cloud', 'Enterprise DevOps', 'System Administration']},
                    'Accenture': {'salary': 7.8, 'location': 'Multiple', 'focus_areas': ['Client Infrastructure', 'DevOps Consulting', 'Cloud Migration']}
                },
                'mid': {
                    'Google': {'salary': 34.2, 'location': 'Bangalore', 'focus_areas': ['Cloud Infrastructure', 'Kubernetes', 'CI/CD Pipelines']},
                    'Microsoft': {'salary': 30.8, 'location': 'Hyderabad', 'focus_areas': ['Azure DevOps', 'Infrastructure as Code', 'Monitoring']},
                    'Amazon': {'salary': 27.5, 'location': 'Bangalore', 'focus_areas': ['AWS Services', 'Container Orchestration', 'Automation']},
                    'Meta': {'salary': 40.3, 'location': 'Bangalore', 'focus_areas': ['Infrastructure Automation', 'Scalable Systems', 'Site Reliability']},
                    'Netflix': {'salary': 44.0, 'location': 'Mumbai', 'focus_areas': ['Microservices', 'Cloud Native', 'Performance Optimization']},
                    'Adobe': {'salary': 26.8, 'location': 'Bangalore', 'focus_areas': ['Creative Cloud Infrastructure', 'DevOps Tools', 'Deployment']},
                    'Salesforce': {'salary': 31.2, 'location': 'Hyderabad', 'focus_areas': ['Salesforce Platform', 'Release Management', 'Cloud Operations']},
                    'Oracle': {'salary': 20.5, 'location': 'Bangalore', 'focus_areas': ['Database Operations', 'Enterprise Infrastructure', 'Automation']},
                    'IBM': {'salary': 17.8, 'location': 'Pune', 'focus_areas': ['Hybrid Cloud', 'Enterprise DevOps', 'System Administration']},
                    'Accenture': {'salary': 15.5, 'location': 'Multiple', 'focus_areas': ['Client Infrastructure', 'DevOps Consulting', 'Cloud Migration']}
                },
                'senior': {
                    'Google': {'salary': 58.5, 'location': 'Bangalore', 'focus_areas': ['Cloud Infrastructure', 'Kubernetes', 'CI/CD Pipelines']},
                    'Microsoft': {'salary': 51.2, 'location': 'Hyderabad', 'focus_areas': ['Azure DevOps', 'Infrastructure as Code', 'Monitoring']},
                    'Amazon': {'salary': 45.8, 'location': 'Bangalore', 'focus_areas': ['AWS Services', 'Container Orchestration', 'Automation']},
                    'Meta': {'salary': 70.0, 'location': 'Bangalore', 'focus_areas': ['Infrastructure Automation', 'Scalable Systems', 'Site Reliability']},
                    'Netflix': {'salary': 78.0, 'location': 'Mumbai', 'focus_areas': ['Microservices', 'Cloud Native', 'Performance Optimization']},
                    'Adobe': {'salary': 41.5, 'location': 'Bangalore', 'focus_areas': ['Creative Cloud Infrastructure', 'DevOps Tools', 'Deployment']},
                    'Salesforce': {'salary': 48.8, 'location': 'Hyderabad', 'focus_areas': ['Salesforce Platform', 'Release Management', 'Cloud Operations']},
                    'Oracle': {'salary': 36.2, 'location': 'Bangalore', 'focus_areas': ['Database Operations', 'Enterprise Infrastructure', 'Automation']},
                    'IBM': {'salary': 32.5, 'location': 'Pune', 'focus_areas': ['Hybrid Cloud', 'Enterprise DevOps', 'System Administration']},
                    'Accenture': {'salary': 28.8, 'location': 'Multiple', 'focus_areas': ['Client Infrastructure', 'DevOps Consulting', 'Cloud Migration']}
                }
            }
        }
        
        # Get role-specific data or fallback to Software Engineer if role not found
        role_data = role_salary_data.get(role_name, role_salary_data['Software Engineer'])
        return role_data

    def get_company_salaries_for_level(self, role_name, experience_level='mid'):
        """Get company salary data for specific experience level with realistic ranges"""
        all_salary_data = self._get_company_salaries_by_experience(role_name)
        level_data = all_salary_data.get(experience_level, all_salary_data['mid'])
        
        # Define company tiers for range calculation
        top_tier_companies = ['Netflix', 'Meta', 'Google']
        mid_tier_companies = ['Amazon', 'Microsoft', 'Adobe', 'Salesforce']
        service_companies = ['IBM', 'Accenture', 'Oracle']
        
        # Format for frontend consumption with salary ranges
        company_salaries = []
        for company, data in level_data.items():
            base_salary = data['salary']
            
            # Determine range percentage based on company tier
            if company in top_tier_companies:
                range_percent = 0.18  # ±18% for top-tier (wider range)
            elif company in mid_tier_companies:
                range_percent = 0.14  # ±14% for mid-tier
            else:
                range_percent = 0.10  # ±10% for service-based (narrower range)
            
            # Calculate salary range
            min_salary = base_salary * (1 - range_percent)
            max_salary = base_salary * (1 + range_percent)
            
            # Round to nearest 0.5 for cleaner display
            min_salary = round(min_salary * 2) / 2
            max_salary = round(max_salary * 2) / 2
            
            company_salaries.append({
                'company': company,
                'salary_range': f"₹{min_salary:.1f} L – ₹{max_salary:.1f} L",
                'salary_min': min_salary,
                'salary_max': max_salary,
                'salary_base': base_salary,  # Keep for sorting
                'location': data['location'],
                'focus_areas': data['focus_areas'],
                'roles': [role_name]
            })
        
        # Sort by base salary (highest first)
        company_salaries.sort(key=lambda x: x['salary_base'], reverse=True)
        
        return company_salaries

    def _get_user_cv_skills(self, user_id):
        """Get user's CV skills from database"""
        if not user_id:
            return []
            
        try:
            import sqlite3
            import json
            import os
            
            db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'skillmatrix.db')
            conn = sqlite3.connect(db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get user's active CV skills
            cursor.execute('''
                SELECT pcd.extracted_skills
                FROM parsed_cv_data pcd
                JOIN cv_uploads cu ON pcd.cv_upload_id = cu.id
                WHERE cu.user_id = ? AND cu.is_active = 1
                ORDER BY pcd.parsed_at DESC
                LIMIT 1
            ''', (user_id,))
            
            result = cursor.fetchone()
            conn.close()
            
            if result and result['extracted_skills']:
                skills_data = json.loads(result['extracted_skills'])
                return [skill['skill_name'] for skill in skills_data]
            
            return []
            
        except Exception as e:
            print(f"Error getting user CV skills: {e}")
            return []

    def _is_skill_in_cv(self, skill_name, user_cv_skills):
        """Check if a skill is present in user's CV skills"""
        if not user_cv_skills:
            return False
            
        # Normalize skill names for comparison
        skill_name_lower = skill_name.lower()
        user_skills_lower = [skill.lower() for skill in user_cv_skills]
        
        # Check for exact match or partial match
        for user_skill in user_skills_lower:
            if skill_name_lower in user_skill or user_skill in skill_name_lower:
                return True
                
        return False

    def _get_role_specific_skills(self, role_name):
        """Get trending skills specific to the job role"""
        
        role_skills_mapping = {
            'Frontend Developer': [
                {'name': 'React', 'growth': 85, 'category': 'Frontend Framework'},
                {'name': 'JavaScript', 'growth': 82, 'category': 'Programming Language'},
                {'name': 'TypeScript', 'growth': 88, 'category': 'Programming Language'},
                {'name': 'Vue.js', 'growth': 75, 'category': 'Frontend Framework'},
                {'name': 'CSS', 'growth': 70, 'category': 'Styling'},
                {'name': 'HTML', 'growth': 65, 'category': 'Markup'},
                {'name': 'Webpack', 'growth': 72, 'category': 'Build Tool'}
            ],
            'Backend Developer': [
                {'name': 'Node.js', 'growth': 80, 'category': 'Runtime'},
                {'name': 'Python', 'growth': 85, 'category': 'Programming Language'},
                {'name': 'Java', 'growth': 75, 'category': 'Programming Language'},
                {'name': 'SQL', 'growth': 78, 'category': 'Database'},
                {'name': 'MongoDB', 'growth': 72, 'category': 'Database'},
                {'name': 'Docker', 'growth': 82, 'category': 'DevOps'},
                {'name': 'AWS', 'growth': 88, 'category': 'Cloud Platform'}
            ],
            'Full Stack Developer': [
                {'name': 'React', 'growth': 85, 'category': 'Frontend Framework'},
                {'name': 'Node.js', 'growth': 80, 'category': 'Backend Runtime'},
                {'name': 'JavaScript', 'growth': 82, 'category': 'Programming Language'},
                {'name': 'Python', 'growth': 78, 'category': 'Programming Language'},
                {'name': 'SQL', 'growth': 75, 'category': 'Database'},
                {'name': 'MongoDB', 'growth': 72, 'category': 'Database'},
                {'name': 'Git', 'growth': 70, 'category': 'Version Control'}
            ],
            'Data Scientist': [
                {'name': 'Python', 'growth': 90, 'category': 'Programming Language'},
                {'name': 'Machine Learning', 'growth': 95, 'category': 'ML'},
                {'name': 'TensorFlow', 'growth': 88, 'category': 'ML Framework'},
                {'name': 'SQL', 'growth': 82, 'category': 'Database'},
                {'name': 'Pandas', 'growth': 85, 'category': 'Data Analysis'},
                {'name': 'Jupyter', 'growth': 75, 'category': 'Development Environment'},
                {'name': 'Statistics', 'growth': 80, 'category': 'Mathematics'}
            ],
            'Machine Learning Engineer': [
                {'name': 'Python', 'growth': 92, 'category': 'Programming Language'},
                {'name': 'TensorFlow', 'growth': 90, 'category': 'ML Framework'},
                {'name': 'PyTorch', 'growth': 88, 'category': 'ML Framework'},
                {'name': 'Scikit-learn', 'growth': 82, 'category': 'ML Library'},
                {'name': 'Docker', 'growth': 85, 'category': 'DevOps'},
                {'name': 'Kubernetes', 'growth': 80, 'category': 'Orchestration'},
                {'name': 'MLOps', 'growth': 95, 'category': 'ML Operations'}
            ],
            'DevOps Engineer': [
                {'name': 'Docker', 'growth': 90, 'category': 'Containerization'},
                {'name': 'Kubernetes', 'growth': 92, 'category': 'Orchestration'},
                {'name': 'AWS', 'growth': 88, 'category': 'Cloud Platform'},
                {'name': 'Terraform', 'growth': 85, 'category': 'Infrastructure as Code'},
                {'name': 'Jenkins', 'growth': 75, 'category': 'CI/CD'},
                {'name': 'Linux', 'growth': 78, 'category': 'Operating System'},
                {'name': 'Git', 'growth': 70, 'category': 'Version Control'}
            ],
            'Product Manager': [
                {'name': 'Analytics', 'growth': 85, 'category': 'Data Analysis'},
                {'name': 'SQL', 'growth': 78, 'category': 'Database'},
                {'name': 'Figma', 'growth': 82, 'category': 'Design Tool'},
                {'name': 'Jira', 'growth': 75, 'category': 'Project Management'},
                {'name': 'A/B Testing', 'growth': 88, 'category': 'Experimentation'},
                {'name': 'User Research', 'growth': 80, 'category': 'Research'},
                {'name': 'Roadmapping', 'growth': 72, 'category': 'Strategy'}
            ],
            'Mobile Developer': [
                {'name': 'React Native', 'growth': 88, 'category': 'Mobile Framework'},
                {'name': 'Flutter', 'growth': 92, 'category': 'Mobile Framework'},
                {'name': 'Swift', 'growth': 75, 'category': 'iOS Development'},
                {'name': 'Kotlin', 'growth': 82, 'category': 'Android Development'},
                {'name': 'JavaScript', 'growth': 80, 'category': 'Programming Language'},
                {'name': 'Firebase', 'growth': 78, 'category': 'Backend Service'},
                {'name': 'Git', 'growth': 70, 'category': 'Version Control'}
            ],
            'UI/UX Designer': [
                {'name': 'Figma', 'growth': 90, 'category': 'Design Tool'},
                {'name': 'Adobe XD', 'growth': 75, 'category': 'Design Tool'},
                {'name': 'Sketch', 'growth': 70, 'category': 'Design Tool'},
                {'name': 'Prototyping', 'growth': 85, 'category': 'Design Process'},
                {'name': 'User Research', 'growth': 88, 'category': 'Research'},
                {'name': 'Wireframing', 'growth': 78, 'category': 'Design Process'},
                {'name': 'Design Systems', 'growth': 82, 'category': 'Design Strategy'}
            ],
            'Software Engineer': [
                {'name': 'Python', 'growth': 85, 'category': 'Programming Language'},
                {'name': 'JavaScript', 'growth': 82, 'category': 'Programming Language'},
                {'name': 'Java', 'growth': 75, 'category': 'Programming Language'},
                {'name': 'Git', 'growth': 70, 'category': 'Version Control'},
                {'name': 'SQL', 'growth': 78, 'category': 'Database'},
                {'name': 'Docker', 'growth': 80, 'category': 'DevOps'},
                {'name': 'AWS', 'growth': 85, 'category': 'Cloud Platform'}
            ],
            'QA Engineer': [
                {'name': 'Selenium', 'growth': 82, 'category': 'Test Automation'},
                {'name': 'Cypress', 'growth': 88, 'category': 'Test Automation'},
                {'name': 'Jest', 'growth': 75, 'category': 'Unit Testing'},
                {'name': 'Postman', 'growth': 78, 'category': 'API Testing'},
                {'name': 'JIRA', 'growth': 70, 'category': 'Bug Tracking'},
                {'name': 'TestRail', 'growth': 65, 'category': 'Test Management'},
                {'name': 'Python', 'growth': 80, 'category': 'Programming Language'}
            ],
            'Cloud Engineer': [
                {'name': 'AWS', 'growth': 92, 'category': 'Cloud Platform'},
                {'name': 'Azure', 'growth': 88, 'category': 'Cloud Platform'},
                {'name': 'Terraform', 'growth': 90, 'category': 'Infrastructure as Code'},
                {'name': 'Kubernetes', 'growth': 85, 'category': 'Orchestration'},
                {'name': 'Docker', 'growth': 82, 'category': 'Containerization'},
                {'name': 'Python', 'growth': 78, 'category': 'Programming Language'},
                {'name': 'Linux', 'growth': 75, 'category': 'Operating System'}
            ],
            'Cybersecurity Analyst': [
                {'name': 'Python', 'growth': 85, 'category': 'Programming Language'},
                {'name': 'Network Security', 'growth': 88, 'category': 'Security'},
                {'name': 'Penetration Testing', 'growth': 90, 'category': 'Security Testing'},
                {'name': 'SIEM', 'growth': 82, 'category': 'Security Tools'},
                {'name': 'Incident Response', 'growth': 80, 'category': 'Security Process'},
                {'name': 'Risk Assessment', 'growth': 75, 'category': 'Security Analysis'},
                {'name': 'Compliance', 'growth': 78, 'category': 'Regulatory'}
            ]
        }
        
        # Normalize role name for better matching
        normalized_role = role_name.strip()
        
        # Try exact match first
        if normalized_role in role_skills_mapping:
            return role_skills_mapping[normalized_role]
        
        # Try partial matching for common variations
        for role_key in role_skills_mapping.keys():
            if normalized_role.lower() in role_key.lower() or role_key.lower() in normalized_role.lower():
                return role_skills_mapping[role_key]
        
        # Fallback to Software Engineer
        return role_skills_mapping['Software Engineer']

    def _get_fallback_data(self, role_name='Developer', user_cv_skills=None):
        # Use role-specific skills even in fallback
        role_specific_skills = self._get_role_specific_skills(role_name)
        trending_skills = []
        
        for skill in role_specific_skills:
            # Check if skill is present in user's CV
            is_present_in_cv = self._is_skill_in_cv(skill['name'], user_cv_skills or [])
            
            trending_skills.append({
                'name': skill['name'],
                'growth': skill['growth'],
                'category': skill['category'],
                'present_in_cv': is_present_in_cv
            })
        
        return {
            'trending_skills': trending_skills,
            'salary_info': {'current_median': '₹12.5 L', 'potential_median': '₹25.0 L', 'growth_percentage': '+18.5%', 'currency': 'INR'},
            'career_path': [
                {'role': f'Junior {role_name}', 'status': 'completed'},
                {'role': role_name, 'status': 'current'},
                {'role': f'Senior {role_name}', 'status': 'future'},
                {'role': f'Principal {role_name}', 'status': 'future'}
            ],
            'skills_radar': self._generate_radar_data(),
            'company_salaries': self._get_company_salaries_by_experience(role_name),
            'salary_trend': self._generate_salary_trend(12.5)
        }
        # Use predefined skills even in fallback
        predefined_skills = list(self.skill_details.keys())
        trending_skills = []
        
        import random
        selected_skills = random.sample(predefined_skills, min(5, len(predefined_skills)))
        
        for skill in selected_skills:
            growth_rates = {
                'Python': 85, 'JavaScript': 82, 'React': 78, 'SQL': 75,
                'Java': 70, 'Machine Learning': 88, 'AWS': 80, 'Docker': 76,
                'TensorFlow': 83, 'Node.js': 74, 'Git': 65, 'MongoDB': 72,
                'Kubernetes': 79
            }
            growth = growth_rates.get(skill, random.randint(60, 90))
            
            trending_skills.append({
                'name': skill,
                'growth': growth,
                'category': 'Tech'
            })
        
        return {
            'trending_skills': trending_skills,
            'salary_info': {'current_median': '₹12.5 L', 'potential_median': '₹25.0 L', 'growth_percentage': '+18.5%', 'currency': 'INR'},
            'career_path': [
                {'role': 'Junior Developer', 'status': 'completed'},
                {'role': 'Developer', 'status': 'current'},
                {'role': 'Senior Developer', 'status': 'future'},
                {'role': 'Principal Developer', 'status': 'future'}
            ],
            'skills_radar': self._generate_radar_data(),
            'company_salaries': [
                {'company': 'Top Tier Tech', 'salary': '₹18.8 L', 'roles': ['Developer']},
                {'company': 'Startups', 'salary': '₹13.8 L', 'roles': ['Developer']},
                {'company': 'MNCs', 'salary': '₹15.0 L', 'roles': ['Developer']}
            ],
            'salary_trend': self._generate_salary_trend(12.5)
        }

    def _generate_radar_data(self):
        return {
            'labels': ['ML', 'Statistics', 'Programming', 'Data Viz', 'Cloud', 'Business'],
            'current': [75, 80, 85, 60, 45, 50],
            'market_avg': [60, 65, 70, 65, 50, 40],
            'top_performer': [90, 90, 95, 85, 80, 75]
        }

    def _generate_salary_trend(self, base_salary):
        return {
            'years': ['Entry', 'Junior', 'Mid', 'Senior', 'Lead', 'Principal'],
            'values': [base_salary*0.5, base_salary*0.8, base_salary, base_salary*1.5, base_salary*2.0, base_salary*2.5]
        }

    def get_skill_details(self, skill_name):
        """Get detailed information about a specific skill"""
        details = self.skill_details.get(skill_name)
        if not details:
            # Generic fallback
            return {
                'description': f'{skill_name} is a high-demand skill in the current tech market. It is widely used for building scalable and efficient solutions.',
                'applications': ['Software Development', 'Enterprise Solutions', 'Data Processing'],
                'top_companies': ['Tech Giants', 'Startups', 'Fortune 500'],
                'learning_resources': [{'title':f'Official {skill_name} Documentation', 'type': 'Docs'}]
            }
        return details
    
    def get_location_based_salaries(self, role_name, experience_level='mid'):
        """
        Get location-based salary analysis for Indian cities
        Returns market average salaries by city tier
        
        NOT personalized - based purely on role and experience level
        """
        # Define city tier multipliers based on market research
        city_tiers = {
            'Bangalore': {
                'tier': 'Tier 1',
                'multiplier': 1.15,  # 15% above base (tech hub premium)
                'description': 'Tech Hub'
            },
            'Mumbai': {
                'tier': 'Tier 1',
                'multiplier': 1.12,  # 12% above base (financial capital)
                'description': 'Financial Capital'
            },
            'Hyderabad': {
                'tier': 'Tier 1',
                'multiplier': 1.08,  # 8% above base (growing tech hub)
                'description': 'Growing Tech Hub'
            },
            'Pune': {
                'tier': 'Tier 1',
                'multiplier': 1.05,  # 5% above base
                'description': 'IT Hub'
            },
            'Delhi NCR': {
                'tier': 'Tier 1',
                'multiplier': 1.10,  # 10% above base
                'description': 'Capital Region'
            },
            'Chennai': {
                'tier': 'Tier 1',
                'multiplier': 1.03,  # 3% above base
                'description': 'Manufacturing & IT'
            },
            'Kolkata': {
                'tier': 'Tier 2',
                'multiplier': 0.92,  # 8% below base
                'description': 'Emerging Market'
            },
            'Ahmedabad': {
                'tier': 'Tier 2',
                'multiplier': 0.90,  # 10% below base
                'description': 'Growing City'
            },
            'Jaipur': {
                'tier': 'Tier 2',
                'multiplier': 0.85,  # 15% below base
                'description': 'Tier 2 City'
            },
            'Chandigarh': {
                'tier': 'Tier 2',
                'multiplier': 0.88,  # 12% below base
                'description': 'North India Hub'
            }
        }
        
        # Get base salary for role and experience
        all_salary_data = self._get_company_salaries_by_experience(role_name)
        level_data = all_salary_data.get(experience_level, all_salary_data['mid'])
        
        # Calculate average base salary across all companies
        total_salary = sum(data['salary'] for data in level_data.values())
        avg_base_salary = total_salary / len(level_data)
        
        # Calculate city-wise salaries with ranges
        location_salaries = []
        for city, city_data in city_tiers.items():
            city_salary = avg_base_salary * city_data['multiplier']
            
            # Calculate range: ±10% from average
            salary_min = city_salary * 0.90
            salary_max = city_salary * 1.10
            
            # Round to nearest 0.5 for cleaner display
            city_salary = round(city_salary * 2) / 2
            salary_min = round(salary_min * 2) / 2
            salary_max = round(salary_max * 2) / 2
            
            location_salaries.append({
                'city': city,
                'salary': city_salary,
                'salary_min': salary_min,
                'salary_max': salary_max,
                'salary_formatted': f"₹{city_salary:.1f} L",
                'salary_range': f"₹{salary_min:.1f} - {salary_max:.1f} L",
                'tier': city_data['tier'],
                'description': city_data['description'],
                'multiplier': city_data['multiplier']
            })
        
        # Sort by salary (highest first)
        location_salaries.sort(key=lambda x: x['salary'], reverse=True)
        
        return {
            'role': role_name,
            'experience_level': experience_level,
            'base_salary': avg_base_salary,
            'locations': location_salaries
        }
