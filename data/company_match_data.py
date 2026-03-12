"""
Company Match Data - Static Company-Role Skill Matrices
Each company-role pair contains Core (60%), Secondary (30%), and Bonus (10%) skills
"""

# Company-specific color themes
COMPANY_THEMES = {
    "Google": {
        "primary": "#4285F4",
        "secondary": "#34A853",
        "accent": "#FBBC04",
        "gradient_start": "#4285F4",
        "gradient_end": "#34A853"
    },
    "Microsoft": {
        "primary": "#00A4EF",
        "secondary": "#7FBA00",
        "accent": "#FFB900",
        "gradient_start": "#00A4EF",
        "gradient_end": "#7FBA00"
    },
    "Amazon": {
        "primary": "#FF9900",
        "secondary": "#146EB4",
        "accent": "#232F3E",
        "gradient_start": "#FF9900",
        "gradient_end": "#146EB4"
    },
    "Meta": {
        "primary": "#0668E1",
        "secondary": "#1877F2",
        "accent": "#00A8FF",
        "gradient_start": "#0668E1",
        "gradient_end": "#1877F2"
    },
    "Netflix": {
        "primary": "#E50914",
        "secondary": "#B20710",
        "accent": "#831010",
        "gradient_start": "#E50914",
        "gradient_end": "#B20710"
    },
    "Apple": {
        "primary": "#000000",
        "secondary": "#555555",
        "accent": "#A6A6A6",
        "gradient_start": "#000000",
        "gradient_end": "#555555"
    }
}

COMPANY_MATCH_DATA = {
    "Google": {
        "Backend Developer": {
            "core": ["data structures", "algorithms", "system design", "java", "rest api"],
            "secondary": ["sql", "microservices", "docker", "git"],
            "bonus": ["kubernetes", "gcp", "open source"]
        },
        "Frontend Developer": {
            "core": ["javascript", "react", "html", "css", "typescript"],
            "secondary": ["redux", "webpack", "responsive design", "git"],
            "bonus": ["angular", "vue", "material design"]
        },
        "Full Stack Developer": {
            "core": ["javascript", "python", "react", "node.js", "sql"],
            "secondary": ["docker", "rest api", "git", "mongodb"],
            "bonus": ["kubernetes", "gcp", "microservices"]
        },
        "Data Scientist": {
            "core": ["python", "machine learning", "statistics", "sql", "pandas"],
            "secondary": ["tensorflow", "numpy", "data visualization", "r"],
            "bonus": ["deep learning", "spark", "big data"]
        },
        "Machine Learning Engineer": {
            "core": ["python", "machine learning", "tensorflow", "deep learning", "algorithms"],
            "secondary": ["pytorch", "docker", "mlops", "git"],
            "bonus": ["kubernetes", "distributed systems", "research"]
        },
        "Cloud Architect": {
            "core": ["gcp", "system design", "networking", "security", "terraform"],
            "secondary": ["kubernetes", "docker", "linux", "python"],
            "bonus": ["multi-cloud", "cost optimization", "compliance"]
        },
        "DevOps Engineer": {
            "core": ["docker", "kubernetes", "ci/cd", "linux", "terraform"],
            "secondary": ["jenkins", "git", "python", "monitoring"],
            "bonus": ["gcp", "ansible", "prometheus"]
        },
        "Software Engineer": {
            "core": ["data structures", "algorithms", "java", "python", "git"],
            "secondary": ["sql", "rest api", "testing", "design patterns"],
            "bonus": ["distributed systems", "open source", "mentoring"]
        }
    },
    "Microsoft": {
        "Backend Developer": {
            "core": ["c#", "asp.net", "sql server", "rest api", "azure"],
            "secondary": ["entity framework", "docker", "git", "microservices"],
            "bonus": ["kubernetes", "azure devops", "cosmos db"]
        },
        "Frontend Developer": {
            "core": ["javascript", "typescript", "react", "html", "css"],
            "secondary": ["azure", "git", "webpack", "responsive design"],
            "bonus": ["angular", "blazor", "pwa"]
        },
        "Full Stack Developer": {
            "core": ["c#", "javascript", "asp.net", "react", "sql server"],
            "secondary": ["azure", "docker", "rest api", "git"],
            "bonus": ["kubernetes", "microservices", "azure functions"]
        },
        "Data Scientist": {
            "core": ["python", "machine learning", "statistics", "sql", "azure ml"],
            "secondary": ["r", "power bi", "pandas", "numpy"],
            "bonus": ["deep learning", "azure databricks", "mlops"]
        },
        "Machine Learning Engineer": {
            "core": ["python", "machine learning", "azure ml", "deep learning", "mlops"],
            "secondary": ["tensorflow", "pytorch", "docker", "git"],
            "bonus": ["kubernetes", "azure cognitive services", "onnx"]
        },
        "Cloud Architect": {
            "core": ["azure", "system design", "networking", "security", "terraform"],
            "secondary": ["kubernetes", "docker", "powershell", "arm templates"],
            "bonus": ["multi-cloud", "cost optimization", "compliance"]
        },
        "DevOps Engineer": {
            "core": ["azure devops", "docker", "kubernetes", "ci/cd", "terraform"],
            "secondary": ["powershell", "git", "monitoring", "linux"],
            "bonus": ["ansible", "azure monitor", "infrastructure as code"]
        },
        "Software Engineer": {
            "core": ["c#", "data structures", "algorithms", "git", "sql"],
            "secondary": ["asp.net", "rest api", "testing", "design patterns"],
            "bonus": ["azure", "distributed systems", "open source"]
        }
    },
    "Amazon": {
        "Backend Developer": {
            "core": ["java", "python", "aws", "rest api", "system design"],
            "secondary": ["dynamodb", "lambda", "docker", "git"],
            "bonus": ["kubernetes", "microservices", "distributed systems"]
        },
        "Frontend Developer": {
            "core": ["javascript", "react", "html", "css", "typescript"],
            "secondary": ["redux", "webpack", "aws", "git"],
            "bonus": ["angular", "vue", "responsive design"]
        },
        "Full Stack Developer": {
            "core": ["java", "javascript", "react", "aws", "sql"],
            "secondary": ["node.js", "docker", "rest api", "git"],
            "bonus": ["kubernetes", "lambda", "microservices"]
        },
        "Data Scientist": {
            "core": ["python", "machine learning", "statistics", "sql", "aws"],
            "secondary": ["sagemaker", "pandas", "numpy", "spark"],
            "bonus": ["deep learning", "big data", "redshift"]
        },
        "Machine Learning Engineer": {
            "core": ["python", "machine learning", "aws", "deep learning", "mlops"],
            "secondary": ["sagemaker", "tensorflow", "docker", "git"],
            "bonus": ["kubernetes", "distributed systems", "spark"]
        },
        "Cloud Architect": {
            "core": ["aws", "system design", "networking", "security", "terraform"],
            "secondary": ["kubernetes", "docker", "linux", "python"],
            "bonus": ["multi-cloud", "cost optimization", "well-architected"]
        },
        "DevOps Engineer": {
            "core": ["aws", "docker", "kubernetes", "ci/cd", "terraform"],
            "secondary": ["jenkins", "git", "python", "cloudformation"],
            "bonus": ["ansible", "cloudwatch", "lambda"]
        },
        "Software Engineer": {
            "core": ["java", "data structures", "algorithms", "git", "aws"],
            "secondary": ["python", "sql", "rest api", "testing"],
            "bonus": ["distributed systems", "microservices", "leadership"]
        }
    },
    "Meta": {
        "Backend Developer": {
            "core": ["python", "php", "rest api", "system design", "sql"],
            "secondary": ["graphql", "docker", "git", "microservices"],
            "bonus": ["distributed systems", "hack", "open source"]
        },
        "Frontend Developer": {
            "core": ["javascript", "react", "html", "css", "typescript"],
            "secondary": ["redux", "graphql", "webpack", "git"],
            "bonus": ["react native", "flow", "jest"]
        },
        "Full Stack Developer": {
            "core": ["javascript", "python", "react", "node.js", "sql"],
            "secondary": ["graphql", "docker", "rest api", "git"],
            "bonus": ["react native", "microservices", "distributed systems"]
        },
        "Data Scientist": {
            "core": ["python", "machine learning", "statistics", "sql", "pytorch"],
            "secondary": ["pandas", "numpy", "data visualization", "spark"],
            "bonus": ["deep learning", "causal inference", "experimentation"]
        },
        "Machine Learning Engineer": {
            "core": ["python", "machine learning", "pytorch", "deep learning", "mlops"],
            "secondary": ["tensorflow", "docker", "distributed systems", "git"],
            "bonus": ["computer vision", "nlp", "recommendation systems"]
        },
        "Cloud Architect": {
            "core": ["system design", "networking", "security", "distributed systems", "linux"],
            "secondary": ["kubernetes", "docker", "python", "terraform"],
            "bonus": ["multi-cloud", "cost optimization", "scalability"]
        },
        "DevOps Engineer": {
            "core": ["docker", "kubernetes", "ci/cd", "linux", "python"],
            "secondary": ["jenkins", "git", "monitoring", "terraform"],
            "bonus": ["ansible", "distributed systems", "automation"]
        },
        "Software Engineer": {
            "core": ["data structures", "algorithms", "python", "php", "git"],
            "secondary": ["sql", "rest api", "testing", "system design"],
            "bonus": ["distributed systems", "open source", "hack"]
        }
    },
    "Netflix": {
        "Backend Developer": {
            "core": ["java", "spring boot", "microservices", "rest api", "aws"],
            "secondary": ["cassandra", "docker", "git", "kafka"],
            "bonus": ["kubernetes", "distributed systems", "grpc"]
        },
        "Frontend Developer": {
            "core": ["javascript", "react", "html", "css", "typescript"],
            "secondary": ["redux", "webpack", "responsive design", "git"],
            "bonus": ["graphql", "performance optimization", "a/b testing"]
        },
        "Full Stack Developer": {
            "core": ["java", "javascript", "react", "spring boot", "aws"],
            "secondary": ["node.js", "docker", "rest api", "git"],
            "bonus": ["kubernetes", "microservices", "graphql"]
        },
        "Data Scientist": {
            "core": ["python", "machine learning", "statistics", "sql", "spark"],
            "secondary": ["pandas", "numpy", "data visualization", "aws"],
            "bonus": ["deep learning", "recommendation systems", "experimentation"]
        },
        "Machine Learning Engineer": {
            "core": ["python", "machine learning", "tensorflow", "deep learning", "mlops"],
            "secondary": ["spark", "docker", "aws", "git"],
            "bonus": ["kubernetes", "recommendation systems", "distributed systems"]
        },
        "Cloud Architect": {
            "core": ["aws", "system design", "networking", "security", "microservices"],
            "secondary": ["kubernetes", "docker", "terraform", "python"],
            "bonus": ["multi-cloud", "cost optimization", "chaos engineering"]
        },
        "DevOps Engineer": {
            "core": ["aws", "docker", "kubernetes", "ci/cd", "terraform"],
            "secondary": ["jenkins", "git", "monitoring", "spinnaker"],
            "bonus": ["chaos engineering", "automation", "sre"]
        },
        "Software Engineer": {
            "core": ["java", "data structures", "algorithms", "git", "microservices"],
            "secondary": ["spring boot", "sql", "rest api", "testing"],
            "bonus": ["distributed systems", "aws", "performance optimization"]
        }
    },
    "Apple": {
        "Backend Developer": {
            "core": ["swift", "objective-c", "rest api", "system design", "sql"],
            "secondary": ["python", "docker", "git", "microservices"],
            "bonus": ["distributed systems", "cloudkit", "core data"]
        },
        "Frontend Developer": {
            "core": ["swift", "swiftui", "uikit", "objective-c", "ios"],
            "secondary": ["xcode", "git", "responsive design", "accessibility"],
            "bonus": ["combine", "core animation", "metal"]
        },
        "Full Stack Developer": {
            "core": ["swift", "javascript", "react", "node.js", "sql"],
            "secondary": ["python", "docker", "rest api", "git"],
            "bonus": ["kubernetes", "microservices", "cloudkit"]
        },
        "Data Scientist": {
            "core": ["python", "machine learning", "statistics", "sql", "core ml"],
            "secondary": ["pandas", "numpy", "data visualization", "swift"],
            "bonus": ["deep learning", "create ml", "on-device ml"]
        },
        "Machine Learning Engineer": {
            "core": ["python", "machine learning", "core ml", "deep learning", "swift"],
            "secondary": ["tensorflow", "pytorch", "create ml", "git"],
            "bonus": ["on-device ml", "neural engine", "mlops"]
        },
        "Cloud Architect": {
            "core": ["system design", "networking", "security", "distributed systems", "cloudkit"],
            "secondary": ["kubernetes", "docker", "python", "terraform"],
            "bonus": ["multi-cloud", "privacy", "scalability"]
        },
        "DevOps Engineer": {
            "core": ["docker", "kubernetes", "ci/cd", "linux", "xcode cloud"],
            "secondary": ["jenkins", "git", "python", "monitoring"],
            "bonus": ["fastlane", "automation", "infrastructure as code"]
        },
        "Software Engineer": {
            "core": ["swift", "data structures", "algorithms", "git", "objective-c"],
            "secondary": ["python", "sql", "rest api", "testing"],
            "bonus": ["distributed systems", "performance optimization", "accessibility"]
        }
    }
}

def get_all_companies():
    """Get list of all companies"""
    return list(COMPANY_MATCH_DATA.keys())

def get_all_roles():
    """Get list of all available roles"""
    roles = set()
    for company_data in COMPANY_MATCH_DATA.values():
        roles.update(company_data.keys())
    return sorted(list(roles))

def get_companies_for_role(role_name):
    """Get all companies that have the specified role"""
    companies = []
    for company_name, company_data in COMPANY_MATCH_DATA.items():
        if role_name in company_data:
            companies.append({
                "company_name": company_name,
                "role_name": role_name,
                "skills": company_data[role_name]
            })
    return companies

def get_company_theme(company_name):
    """Get color theme for a specific company"""
    return COMPANY_THEMES.get(company_name, {
        "primary": "#667eea",
        "secondary": "#764ba2",
        "accent": "#f093fb",
        "gradient_start": "#667eea",
        "gradient_end": "#764ba2"
    })
