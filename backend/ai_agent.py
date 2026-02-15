import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import json
import re
from typing import Dict, List, Any

class ResumeAnalyzer:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")
        self.skill_patterns = self.load_skill_patterns()
        
    def load_skill_patterns(self):
        # Comprehensive skill patterns for tech skills
        return {
            "programming_languages": [
                "python", "java", "javascript", "typescript", "c++", "c#", "ruby", 
                "go", "rust", "swift", "kotlin", "php", "scala", "r", "matlab",
                "perl", "shell", "bash", "powershell", "sql", "html", "css", "dart"
            ],
            "frameworks": [
                "react", "react native", "angular", "vue", "django", "flask", 
                "spring", "express", "fastapi", "laravel", "codeigniter", "rails",
                "next.js", "nuxt.js", "svelte", "solidjs", "tensorflow", "pytorch",
                "keras", "scikit-learn", "pandas", "numpy", "flutter", "ionic",
                "electron", "redux", "zustand", "mobx", "tanstack query", "node.js",
                "asp.net", ".net", "hibernate", "mybatis", "spring boot"
            ],
            "databases": [
                "sql", "mysql", "postgresql", "mongodb", "redis", "elasticsearch",
                "cassandra", "dynamodb", "firebase", "supabase", "sqlite", "oracle",
                "mariadb", "cockroachdb", "memcached", "neo4j", "couchdb", "prisma"
            ],
            "cloud": [
                "aws", "azure", "gcp", "google cloud", "amazon web services",
                "docker", "kubernetes", "jenkins", "terraform", "ansible", "puppet",
                "chef", "circleci", "travis ci", "github actions", "gitlab ci",
                "cloudformation", "cloudwatch", "azure devops", "serverless"
            ],
            "devops": [
                "ci/cd", "devops", "site reliability", "sre", "infrastructure",
                "monitoring", "logging", "prometheus", "grafana", "elk", "splunk",
                "nginx", "apache", "load balancing", "microservices", "message queue",
                "rabbitmq", "kafka", "sqs", "docker swarm", "helm", "istio"
            ],
            "data_science": [
                "machine learning", "deep learning", "data analysis", "data visualization",
                "statistics", "pandas", "numpy", "scipy", "jupyter", "tableau",
                "power bi", "etl", "data warehousing", "hadoop", "spark", "airflow",
                "nlp", "computer vision", "reinforcement learning", "xgboost"
            ],
            "soft_skills": [
                "leadership", "communication", "teamwork", "problem solving",
                "analytical", "time management", "project management", "agile",
                "scrum", "kanban", "mentoring", "presentation", "negotiation",
                "critical thinking", "adaptability", "collaboration"
            ],
            "mobile": [
                "ios", "android", "react native", "flutter", "swift", "kotlin",
                "mobile development", "app development", "xcode", "android studio",
                "objective-c", "cordova", "phonegap"
            ],
            "security": [
                "cybersecurity", "penetration testing", "security", "encryption",
                "oauth", "jwt", "ssl", "tls", "firewall", "vpn", "iam",
                "owasp", "secure coding", "vulnerability assessment"
            ],
            "apis": [
                "rest", "restful", "graphql", "grpc", "webhook", "api",
                "axios", "fetch", "openapi", "swagger"
            ],
            "version_control": [
                "git", "github", "gitlab", "bitbucket", "svn", "mercurial"
            ]
        }
    
    def extract_skills(self, text: str) -> Dict[str, List[str]]:
        text_lower = text.lower()
        found_skills = {category: [] for category in self.skill_patterns}
        
        for category, skills in self.skill_patterns.items():
            for skill in skills:
                # Use word boundary matching to avoid false positives
                pattern = r'\b' + re.escape(skill) + r'\b'
                if re.search(pattern, text_lower):
                    if skill not in found_skills[category]:
                        found_skills[category].append(skill)
        
        # Remove empty categories
        found_skills = {k: v for k, v in found_skills.items() if v}
        
        return found_skills
    
    def extract_experience(self, text: str) -> Dict[str, Any]:
        doc = self.nlp(text)
        experience = {
            "years": 0,
            "companies": [],
            "roles": [],
            "education": []
        }
        
        # Extract years of experience using pattern matching
        year_patterns = [
            r'(\d+)\+?\s*(?:years?|yrs?)\s*(?:of)?\s*(?:experience|exp)',
            r'(\d+)\s*-\s*\d+\s*(?:years?|yrs?)\s*(?:of)?\s*(?:experience|exp)',
            r'experience\s*(?:of)?\s*(\d+)\+?\s*(?:years?|yrs?)'
        ]
        
        for pattern in year_patterns:
            matches = re.findall(pattern, text.lower())
            if matches:
                try:
                    experience["years"] = int(matches[0])
                    break
                except:
                    pass
        
        # Extract companies from organization entities
        for ent in doc.ents:
            if ent.label_ == "ORG":
                if ent.text not in experience["companies"]:
                    experience["companies"].append(ent.text)
        
        # Extract roles from work experience patterns
        role_pattern = r'(?:role|position|title|job title)[:\s]+([^\n]+)'
        roles = re.findall(role_pattern, text.lower())
        experience["roles"] = [r.strip() for r in roles[:5]]  # Limit to 5 roles
        
        # Extract education
        edu_keywords = ["bachelor", "master", "phd", "degree", "university", "college", "b.tech", "m.tech", "b.e", "m.e", "bsc", "msc"]
        for line in text.split('\n'):
            if any(keyword in line.lower() for keyword in edu_keywords):
                if line.strip() not in experience["education"]:
                    experience["education"].append(line.strip())
        
        return experience
    
    def analyze(self, resume_text: str, target_role: str) -> Dict[str, Any]:
        skills = self.extract_skills(resume_text)
        experience = self.extract_experience(resume_text)
        
        # Calculate skill gap for target role
        required_skills = self.get_required_skills(target_role)
        skill_gap = self.calculate_skill_gap(skills, required_skills)
        
        return {
            "current_skills": skills,
            "experience": experience,
            "skill_gap": skill_gap,
            "match_percentage": self.calculate_match_percentage(skills, required_skills),
            "target_role": target_role
        }
    
    def get_required_skills(self, role: str) -> Dict[str, List[str]]:
        # Comprehensive role requirements
        role_requirements = {
            # Frontend Roles
            "frontend_developer": {
                "programming_languages": ["javascript", "typescript", "html", "css"],
                "frameworks": ["react", "angular", "vue", "next.js"],
                "databases": [],
                "cloud": ["basic deployment", "netlify", "vercel"],
                "soft_skills": ["communication", "teamwork", "problem solving", "adaptability"]
            },
            "frontend_engineer": {
                "programming_languages": ["javascript", "typescript", "html", "css"],
                "frameworks": ["react", "angular", "vue", "next.js", "redux"],
                "databases": ["firebase"],
                "cloud": ["aws", "netlify", "vercel"],
                "soft_skills": ["communication", "teamwork", "problem solving"]
            },
            
            # Backend Roles
            "backend_developer": {
                "programming_languages": ["python", "java", "javascript", "go", "ruby", "php"],
                "frameworks": ["django", "flask", "spring", "express", "fastapi", "rails", "laravel"],
                "databases": ["sql", "postgresql", "mongodb", "mysql", "redis"],
                "cloud": ["aws", "docker", "kubernetes"],
                "soft_skills": ["analytical", "problem solving", "communication"]
            },
            "backend_engineer": {
                "programming_languages": ["python", "java", "javascript", "go", "rust"],
                "frameworks": ["django", "flask", "spring", "express", "fastapi"],
                "databases": ["sql", "postgresql", "mongodb", "redis", "elasticsearch"],
                "cloud": ["aws", "azure", "docker", "kubernetes"],
                "soft_skills": ["analytical", "problem solving", "communication"]
            },
            
            # Full Stack Roles
            "full_stack_developer": {
                "programming_languages": ["javascript", "typescript", "python", "java"],
                "frameworks": ["react", "angular", "vue", "django", "flask", "express", "next.js"],
                "databases": ["sql", "postgresql", "mongodb", "redis"],
                "cloud": ["aws", "docker", "kubernetes"],
                "soft_skills": ["communication", "teamwork", "problem solving", "adaptability"]
            },
            "full_stack_engineer": {
                "programming_languages": ["javascript", "typescript", "python", "java", "go"],
                "frameworks": ["react", "angular", "vue", "django", "flask", "express", "next.js", "spring"],
                "databases": ["sql", "postgresql", "mongodb", "redis", "mysql"],
                "cloud": ["aws", "azure", "docker", "kubernetes"],
                "soft_skills": ["communication", "teamwork", "problem solving", "leadership"]
            },
            
            # Data Science Roles
            "data_scientist": {
                "programming_languages": ["python", "r", "sql"],
                "frameworks": ["tensorflow", "pytorch", "scikit-learn", "pandas", "numpy"],
                "databases": ["sql", "mongodb"],
                "cloud": ["aws", "gcp", "azure"],
                "soft_skills": ["analytical", "statistical", "communication", "problem solving"]
            },
            "data_analyst": {
                "programming_languages": ["python", "r", "sql"],
                "frameworks": ["pandas", "numpy", "tableau", "power bi"],
                "databases": ["sql", "postgresql"],
                "cloud": ["aws", "gcp"],
                "soft_skills": ["analytical", "communication", "problem solving"]
            },
            "ml_engineer": {
                "programming_languages": ["python", "sql", "c++"],
                "frameworks": ["tensorflow", "pytorch", "scikit-learn", "keras"],
                "databases": ["sql", "mongodb", "redis"],
                "cloud": ["aws", "gcp", "azure"],
                "soft_skills": ["analytical", "problem solving", "mathematical"]
            },
            
            # DevOps Roles
            "devops_engineer": {
                "programming_languages": ["python", "go", "bash", "shell"],
                "frameworks": ["docker", "kubernetes", "terraform"],
                "databases": [],
                "cloud": ["aws", "azure", "gcp", "docker", "kubernetes"],
                "devops": ["ci/cd", "jenkins", "gitlab ci", "github actions", "monitoring", "logging"],
                "soft_skills": ["problem solving", "analytical", "communication"]
            },
            "site_reliability_engineer": {
                "programming_languages": ["python", "go", "bash", "shell"],
                "frameworks": ["docker", "kubernetes", "terraform"],
                "databases": [],
                "cloud": ["aws", "azure", "gcp"],
                "devops": ["ci/cd", "monitoring", "logging", "prometheus", "grafana"],
                "soft_skills": ["problem solving", "analytical", "communication"]
            },
            "cloud_engineer": {
                "programming_languages": ["python", "go", "bash"],
                "frameworks": ["terraform", "ansible"],
                "databases": [],
                "cloud": ["aws", "azure", "gcp", "docker", "kubernetes"],
                "devops": ["ci/cd", "infrastructure", "monitoring"],
                "soft_skills": ["analytical", "problem solving", "communication"]
            },
            
            # Mobile Roles
            "mobile_developer": {
                "programming_languages": ["swift", "kotlin", "dart", "javascript"],
                "frameworks": ["react native", "flutter", "swift", "kotlin"],
                "databases": ["firebase", "sqlite", "mongodb"],
                "cloud": ["aws", "firebase", "azure"],
                "soft_skills": ["problem solving", "communication", "adaptability"]
            },
            "ios_developer": {
                "programming_languages": ["swift", "objective-c"],
                "frameworks": ["swift", "xcode", "cocoapods", "swiftui"],
                "databases": ["core data", "sqlite", "firebase"],
                "cloud": ["aws", "firebase"],
                "soft_skills": ["problem solving", "communication", "attention to detail"]
            },
            "android_developer": {
                "programming_languages": ["kotlin", "java"],
                "frameworks": ["android studio", "jetpack compose", "kotlin"],
                "databases": ["room", "sqlite", "firebase"],
                "cloud": ["firebase", "aws"],
                "soft_skills": ["problem solving", "communication", "adaptability"]
            },
            
            # Security Roles
            "security_engineer": {
                "programming_languages": ["python", "bash", "go"],
                "frameworks": [],
                "databases": [],
                "cloud": ["aws", "azure", "gcp"],
                "security": ["cybersecurity", "penetration testing", "encryption", "owasp"],
                "soft_skills": ["analytical", "problem solving", "communication"]
            },
            "cybersecurity_analyst": {
                "programming_languages": ["python", "bash", "powershell"],
                "frameworks": [],
                "databases": [],
                "cloud": ["aws", "azure"],
                "security": ["cybersecurity", "penetration testing", "firewall", "vpn"],
                "soft_skills": ["analytical", "problem solving", "attention to detail"]
            },
            
            # Other Roles
            "software_engineer": {
                "programming_languages": ["python", "java", "javascript", "c++", "go"],
                "frameworks": [],
                "databases": ["sql", "postgresql", "mongodb"],
                "cloud": ["aws", "azure", "docker"],
                "soft_skills": ["problem solving", "communication", "teamwork", "adaptability"]
            },
            "software_developer": {
                "programming_languages": ["python", "java", "javascript", "c#", "ruby"],
                "frameworks": [],
                "databases": ["sql", "mysql", "postgresql"],
                "cloud": ["aws", "azure"],
                "soft_skills": ["problem solving", "communication", "teamwork"]
            },
            "data_engineer": {
                "programming_languages": ["python", "scala", "sql", "java"],
                "frameworks": ["spark", "airflow", "hadoop"],
                "databases": ["sql", "postgresql", "mongodb", "cassandra"],
                "cloud": ["aws", "gcp", "azure"],
                "soft_skills": ["analytical", "problem solving", "communication"]
            },
            "api_developer": {
                "programming_languages": ["python", "javascript", "go", "java"],
                "frameworks": ["fastapi", "express", "django", "spring"],
                "databases": ["sql", "postgresql", "mongodb", "redis"],
                "cloud": ["aws", "azure", "docker"],
                "apis": ["rest", "graphql", "grpc"],
                "soft_skills": ["problem solving", "communication", "analytical"]
            },
            "blockchain_developer": {
                "programming_languages": ["javascript", "python", "solidity", "rust"],
                "frameworks": ["web3.js", "ethers.js", "truffle"],
                "databases": ["ipfs", "mongodb"],
                "cloud": ["aws"],
                "soft_skills": ["problem solving", "analytical", "adaptability"]
            },
            "qa_engineer": {
                "programming_languages": ["python", "javascript", "java"],
                "frameworks": ["selenium", "cypress", "playwright"],
                "databases": ["sql"],
                "cloud": ["aws", "azure"],
                "soft_skills": ["attention to detail", "communication", "problem solving"]
            },
            "ai_engineer": {
                "programming_languages": ["python", "c++"],
                "frameworks": ["tensorflow", "pytorch", "keras", "scikit-learn"],
                "databases": ["sql", "mongodb"],
                "cloud": ["aws", "gcp", "azure"],
                "data_science": ["machine learning", "deep learning", "nlp", "computer vision"],
                "soft_skills": ["analytical", "problem solving", "mathematical"]
            }
        }
        
        return role_requirements.get(role.replace(" ", "_").lower(), role_requirements.get("software_engineer", {}))
    
    def calculate_skill_gap(self, current_skills: Dict, required_skills: Dict) -> Dict:
        skill_gap = {}
        
        for category, required in required_skills.items():
            if not required:  # Skip empty categories
                continue
            current = current_skills.get(category, [])
            missing = [skill for skill in required if skill not in current]
            if missing:
                skill_gap[category] = missing
        
        return skill_gap
    
    def calculate_match_percentage(self, current_skills: Dict, required_skills: Dict) -> float:
        total_required = sum(len(skills) for skills in required_skills.values() if skills)
        if total_required == 0:
            return 0
        
        matched = 0
        for category, required in required_skills.items():
            if not required:
                continue
            current = current_skills.get(category, [])
            matched += len([skill for skill in required if skill in current])
        
        return round((matched / total_required) * 100, 1)

class CareerRoadmapGenerator:
    def __init__(self):
        self.learning_resources = self.load_learning_resources()
        
    def load_learning_resources(self):
        return {
            # Programming Languages
            "python": {
                "courses": [
                    "Python for Everybody (Coursera)",
                    "Complete Python Bootcamp (Udemy)",
                    "Python Mastery (Frontend Masters)",
                    "FastAPI Course (TestDriven.io)"
                ],
                "platforms": ["Coursera", "Udemy", "Frontend Masters", "edX"],
                "projects": ["Web scraper", "REST API", "Automation scripts", "Data analysis"],
                "time_estimate": "2-3 months",
                "certifications": ["PCAP", "PCPP"]
            },
            "javascript": {
                "courses": [
                    "The Complete JavaScript Course (Udemy)",
                    "JavaScript: The Advanced Concepts (Udemy)",
                    "JavaScript.info",
                    "MDN JavaScript Guide"
                ],
                "platforms": ["Udemy", "Frontend Masters", "freeCodeCamp", "MDN"],
                "projects": ["Interactive website", "Chrome extension", "Game", "Web App"],
                "time_estimate": "2-3 months",
                "certifications": ["Oracle JavaScript Specialist"]
            },
            "typescript": {
                "courses": [
                    "TypeScript Course (Frontend Masters)",
                    "Typescript Deep Dive",
                    "Angular or React with TypeScript"
                ],
                "platforms": ["Udemy", "Frontend Masters", "Pluralsight"],
                "projects": ["Full-stack app with TypeScript", "Library/Framework development"],
                "time_estimate": "1-2 months"
            },
            "java": {
                "courses": [
                    "Java Programming (Coursera)",
                    "Spring Boot Masterclass (Udemy)",
                    "Java SE Certification Prep"
                ],
                "platforms": ["Coursera", "Udemy", "Oracle University"],
                "projects": ["Enterprise app", "Spring Boot REST API", "Android app"],
                "time_estimate": "3-4 months",
                "certifications": ["Oracle Certified Associate", "Oracle Certified Professional"]
            },
            "go": {
                "courses": [
                    "Go Programming Language (Udemy)",
                    "Go: The Complete Developer"
                ],
                "platforms": ["Udemy", "Golang.org"],
                "projects": ["CLI tool", "Microservices", "API"],
                "time_estimate": "2 months"
            },
            "rust": {
                "courses": [
                    "Rust Programming (RustLang.org)",
                    "Rust for Rustaceans"
                ],
                "platforms": ["Udemy", "Rust官方教程"],
                "projects": ["CLI tool", "WebAssembly", "Systems programming"],
                "time_estimate": "3-4 months"
            },
            "swift": {
                "courses": [
                    "iOS App Development with Swift (Apple)",
                    "SwiftUI Masterclass"
                ],
                "platforms": ["Apple Developer", "Udemy"],
                "projects": ["iOS app", "macOS app"],
                "time_estimate": "2-3 months"
            },
            "kotlin": {
                "courses": [
                    "Kotlin Bootcamp (Google)",
                    "Android Kotlin Fundamentals"
                ],
                "platforms": ["Google Developers", "Udemy"],
                "projects": ["Android app", "Kotlin Multiplatform"],
                "time_estimate": "2-3 months"
            },
            
            # Frameworks
            "react": {
                "courses": [
                    "React - The Complete Guide (Udemy)",
                    "Modern React with Redux (Udemy)",
                    "React Documentation",
                    "Epic React"
                ],
                "platforms": ["Udemy", "Scrimba", "Epic React", "Frontend Masters"],
                "projects": ["Portfolio website", "E-commerce app", "Dashboard", "Social app"],
                "time_estimate": "1-2 months",
                "certifications": ["React Certification"]
            },
            "angular": {
                "courses": [
                    "Angular - The Complete Guide (Udemy)",
                    "Angular Fundamentals"
                ],
                "platforms": ["Udemy", "Angular.io"],
                "projects": ["Enterprise app", "SPA"],
                "time_estimate": "2 months"
            },
            "vue": {
                "courses": [
                    "Vue.js 3 Complete Guide (Udemy)",
                    "Vue Mastery"
                ],
                "platforms": ["Udemy", "Vue Mastery"],
                "projects": ["Portfolio", "E-commerce"],
                "time_estimate": "1-2 months"
            },
            "next.js": {
                "courses": [
                    "Next.js Tutorial",
                    "Full-stack React with Next.js"
                ],
                "platforms": ["Vercel", "Udemy"],
                "projects": ["Full-stack app", "E-commerce", "Blog with CMS"],
                "time_estimate": "1-2 months"
            },
            "django": {
                "courses": [
                    "Django for Everybody (Coursera)",
                    "Django REST Framework"
                ],
                "platforms": ["Coursera", "Django Documentation"],
                "projects": ["Blog", "E-commerce", "REST API"],
                "time_estimate": "2 months"
            },
            "flask": {
                "courses": [
                    "Flask Mega-Tutorial",
                    "REST APIs with Flask"
                ],
                "platforms": ["Udemy", "Miguel Grinberg"],
                "projects": ["REST API", "Blog", "Microservices"],
                "time_estimate": "1-2 months"
            },
            "fastapi": {
                "courses": [
                    "FastAPI Course (TestDriven.io)",
                    "Building APIs with FastAPI"
                ],
                "platforms": ["TestDriven.io", "Udemy"],
                "projects": ["REST API", "Microservices", "ML API"],
                "time_estimate": "1 month"
            },
            "express": {
                "courses": [
                    "Node.js Express Course",
                    "Building REST APIs with Node and Express"
                ],
                "platforms": ["Udemy", "freeCodeCamp"],
                "projects": ["REST API", "Full-stack app"],
                "time_estimate": "1-2 months"
            },
            "spring": {
                "courses": [
                    "Spring Framework Masterclass",
                    "Spring Boot Complete Guide"
                ],
                "platforms": ["Udemy", "Spring Academy"],
                "projects": ["Enterprise app", "Microservices"],
                "time_estimate": "2-3 months"
            },
            
            # Databases
            "sql": {
                "courses": [
                    "SQL for Data Science (Coursera)",
                    "Advanced SQL (Mode)",
                    "PostgreSQL Course"
                ],
                "platforms": ["Coursera", "Mode", "Udemy"],
                "projects": ["Database design", "Query optimization"],
                "time_estimate": "1-2 months",
                "certifications": ["Google Data Analytics"]
            },
            "postgresql": {
                "courses": [
                    "PostgreSQL Course",
                    "Learn PostgreSQL"
                ],
                "platforms": ["PostgreSQL Tutorial", "Udemy"],
                "projects": ["Database design", "Performance optimization"],
                "time_estimate": "1 month"
            },
            "mongodb": {
                "courses": [
                    "MongoDB University",
                    "MongoDB with Node.js"
                ],
                "platforms": ["MongoDB University", "Udemy"],
                "projects": ["REST API", "Full-stack app"],
                "time_estimate": "1 month"
            },
            "redis": {
                "courses": [
                    "Redis Course",
                    "Redis for Developers"
                ],
                "platforms": ["Redis.io", "Udemy"],
                "projects": ["Caching layer", "Real-time features"],
                "time_estimate": "2 weeks"
            },
            
            # Cloud & DevOps
            "aws": {
                "courses": [
                    "AWS Solutions Architect (A Cloud Guru)",
                    "AWS Developer Associate",
                    "AWS Free Tier Tutorials"
                ],
                "platforms": ["A Cloud Guru", "Udemy", "AWS Official"],
                "projects": ["Cloud architecture", "Serverless app"],
                "time_estimate": "2-3 months",
                "certifications": ["AWS Solutions Architect", "AWS Developer", "AWS SysOps"]
            },
            "azure": {
                "courses": [
                    "Microsoft Azure Fundamentals",
                    "Azure Developer Associate"
                ],
                "platforms": ["Microsoft Learn", "Udemy"],
                "projects": ["Cloud deployment", "Serverless"],
                "time_estimate": "2-3 months",
                "certifications": ["AZ-900", "AZ-204"]
            },
            "gcp": {
                "courses": [
                    "Google Cloud Fundamentals",
                    "GCP Professional Certifications"
                ],
                "platforms": ["Google Cloud Skills Boost", "Coursera"],
                "projects": ["Cloud deployment", "Data pipeline"],
                "time_estimate": "2-3 months",
                "certifications": ["Cloud Engineer", "Data Engineer"]
            },
            "docker": {
                "courses": [
                    "Docker Mastery (Brett Fisher)",
                    "Docker & Kubernetes Guide"
                ],
                "platforms": ["Udemy", "Docker Official"],
                "projects": ["Containerize apps", "CI/CD pipeline"],
                "time_estimate": "1 month"
            },
            "kubernetes": {
                "courses": [
                    "Kubernetes Course (KodeKloud)",
                    "CKAD/CKA Certification"
                ],
                "platforms": ["KodeKloud", "Udemy", "CNCF"],
                "projects": ["Deploy microservices", "Cluster management"],
                "time_estimate": "2 months",
                "certifications": ["CKA", "CKAD", "KCNA"]
            },
            "terraform": {
                "courses": [
                    "Terraform Course",
                    "Infrastructure as Code"
                ],
                "platforms": ["HashiCorp Learn", "Udemy"],
                "projects": ["Infrastructure setup", "Multi-cloud"],
                "time_estimate": "1 month"
            },
            "jenkins": {
                "courses": [
                    "Jenkins Course",
                    "CI/CD with Jenkins"
                ],
                "platforms": ["Jenkins.io", "Udemy"],
                "projects": ["CI/CD pipeline", "Automation"],
                "time_estimate": "2 weeks"
            },
            
            # Data Science & ML
            "machine learning": {
                "courses": [
                    "Machine Learning (Andrew Ng - Coursera)",
                    "Machine Learning A-Z (Udemy)",
                    "Fast.ai Courses"
                ],
                "platforms": ["Coursera", "Udemy", "fast.ai"],
                "projects": ["Predictive model", "Classification", "Recommendation system"],
                "time_estimate": "3-4 months",
                "certifications": ["AWS ML Specialty", "Google ML"]
            },
            "deep learning": {
                "courses": [
                    "Deep Learning Specialization (Andrew Ng)",
                    "Deep Learning with TensorFlow"
                ],
                "platforms": ["Coursera", "deeplearning.ai"],
                "projects": ["Neural network", "Image classification", "NLP model"],
                "time_estimate": "3-4 months"
            },
            "tensorflow": {
                "courses": [
                    "TensorFlow Developer Certificate",
                    "Deep Learning with TensorFlow"
                ],
                "platforms": ["Coursera", "TensorFlow Official"],
                "projects": ["ML model", "Computer vision", "NLP"],
                "time_estimate": "2-3 months"
            },
            "pytorch": {
                "courses": [
                    "PyTorch for Deep Learning",
                    "Deep Learning with PyTorch"
                ],
                "platforms": ["Udemy", "PyTorch Official"],
                "projects": ["ML model", "Research project"],
                "time_estimate": "2-3 months"
            },
            "pandas": {
                "courses": [
                    "Pandas Course",
                    "Data Analysis with Python"
                ],
                "platforms": ["Kaggle", "Udemy"],
                "projects": ["Data cleaning", "Analysis"],
                "time_estimate": "1 month"
            },
            "tableau": {
                "courses": [
                    "Tableau Courses",
                    "Data Visualization with Tableau"
                ],
                "platforms": ["Tableau Learning", "Udemy"],
                "projects": ["Dashboard", "Data visualization"],
                "time_estimate": "1 month"
            },
            
            # Mobile
            "react native": {
                "courses": [
                    "React Native - The Complete Guide",
                    "React Native Expo"
                ],
                "platforms": ["Udemy", "React Native Expo"],
                "projects": ["Cross-platform app"],
                "time_estimate": "2 months"
            },
            "flutter": {
                "courses": [
                    "Flutter Bootcamp (Angela Yu)",
                    "Flutter Documentation"
                ],
                "platforms": ["Udemy", "Flutter Official"],
                "projects": ["Cross-platform app", "UI/UX app"],
                "time_estimate": "2 months"
            },
            "swift": {
                "courses": [
                    "iOS App Development with Swift",
                    "SwiftUI Masterclass"
                ],
                "platforms": ["Apple", "Udemy"],
                "projects": ["iOS app"],
                "time_estimate": "2-3 months"
            },
            "kotlin": {
                "courses": [
                    "Kotlin Bootcamp",
                    "Android Kotlin Fundamentals"
                ],
                "platforms": ["Google", "Udemy"],
                "projects": ["Android app"],
                "time_estimate": "2-3 months"
            },
            
            # Security
            "cybersecurity": {
                "courses": [
                    "CompTIA Security+",
                    "CEH Certification",
                    "Cybersecurity Specialization"
                ],
                "platforms": ["Coursera", "CompTIA", "EC-Council"],
                "projects": ["Security audit", "Penetration testing"],
                "time_estimate": "3-4 months",
                "certifications": ["Security+", "CEH", "CISSP"]
            },
            
            # APIs
            "rest": {
                "courses": [
                    "REST API Design Best Practices",
                    "API Design in Node.js"
                ],
                "platforms": ["Udemy", "Stoplight"],
                "projects": ["REST API design"],
                "time_estimate": "2 weeks"
            },
            "graphql": {
                "courses": [
                    "GraphQL Course",
                    "Apollo GraphQL"
                ],
                "platforms": ["Apollo", "Udemy"],
                "projects": ["GraphQL API"],
                "time_estimate": "1 month"
            }
        }
    
    def generate_roadmap(self, analysis_result: Dict, target_role: str) -> Dict:
        skill_gap = analysis_result.get("skill_gap", {})
        current_skills = analysis_result.get("current_skills", {})
        
        roadmap = {
            "target_role": target_role,
            "current_match": analysis_result.get("match_percentage", 0),
            "phases": [],
            "resources": [],
            "timeline": {},
            "projects": []
        }
        
        # Generate learning phases based on skill gap
        phase_number = 1
        priority_order = ["programming_languages", "frameworks", "databases", "cloud", "devops", "apis", "security", "data_science", "mobile", "soft_skills"]
        
        for category in priority_order:
            if category not in skill_gap:
                continue
                
            missing_skills = skill_gap[category]
            if missing_skills:
                phase = {
                    "phase": phase_number,
                    "category": category.replace("_", " ").title(),
                    "skills": missing_skills,
                    "learning_resources": [],
                    "duration": self.get_duration_for_category(category)
                }
                
                for skill in missing_skills:
                    if skill in self.learning_resources:
                        phase["learning_resources"].append({
                            "skill": skill,
                            "resources": self.learning_resources[skill]
                        })
                    else:
                        # Generic resources for unknown skills
                        phase["learning_resources"].append({
                            "skill": skill,
                            "resources": {
                                "courses": [f"{skill.title()} Fundamentals"],
                                "platforms": ["Udemy", "Coursera", "Documentation"],
                                "projects": [f"{skill.title()} project"],
                                "time_estimate": "2-4 weeks"
                            }
                        })
                
                roadmap["phases"].append(phase)
                phase_number += 1
        
        # Generate project suggestions
        roadmap["projects"] = self.generate_projects(target_role, skill_gap)
        
        # Calculate total timeline
        roadmap["timeline"] = self.calculate_timeline(skill_gap)
        
        return roadmap
    
    def get_duration_for_category(self, category: str) -> str:
        """Get estimated duration for learning a skill category."""
        duration_map = {
            "programming_languages": "2-3 months",
            "frameworks": "1-2 months",
            "databases": "1-2 months",
            "cloud": "2-3 months",
            "devops": "2-3 months",
            "data_science": "3-4 months",
            "mobile": "2-3 months",
            "security": "3-4 months",
            "apis": "1 month",
            "soft_skills": "ongoing",
            "version_control": "2 weeks"
        }
        return duration_map.get(category, "1-2 months")
    
    def generate_projects(self, target_role: str, skill_gap: Dict) -> List[Dict]:
        """Generate project suggestions based on target role and skill gap."""
        projects = []
        
        # Role-based project suggestions
        role_projects = {
            "frontend_developer": [
                {"name": "Portfolio Website", "description": "Build a responsive portfolio with React", "skills": ["react", "css", "html"]},
                {"name": "E-commerce Dashboard", "description": "Create an admin dashboard with charts", "skills": ["react", "charts", "api"]},
                {"name": "Task Management App", "description": "Build a Trello-like application", "skills": ["react", "drag-drop", "state management"]}
            ],
            "backend_developer": [
                {"name": "REST API", "description": "Build a RESTful API with authentication", "skills": ["python", "fastapi", "jwt"]},
                {"name": "Microservices", "description": "Create a microservices architecture", "skills": ["docker", "kubernetes", "message queue"]},
                {"name": "Real-time Chat", "description": "Build a chat application with WebSockets", "skills": ["websocket", "redis", "socket.io"]}
            ],
            "full_stack_developer": [
                {"name": "Full-stack App", "description": "Build a complete web application", "skills": ["react", "node.js", "mongodb"]},
                {"name": "Blog Platform", "description": "Create a blog with CMS", "skills": ["next.js", "prisma", "postgresql"]},
                {"name": "E-commerce Platform", "description": "Build a full e-commerce solution", "skills": ["react", "stripe", "payment gateway"]}
            ],
            "data_scientist": [
                {"name": "Predictive Model", "description": "Build a machine learning model", "skills": ["python", "scikit-learn", "pandas"]},
                {"name": "Data Visualization", "description": "Create interactive dashboards", "skills": ["tableau", "python", "data analysis"]},
                {"name": "NLP Project", "description": "Build a text analysis tool", "skills": ["nlp", "transformers", "python"]}
            ],
            "devops_engineer": [
                {"name": "CI/CD Pipeline", "description": "Set up automated deployment", "skills": ["jenkins", "docker", "github actions"]},
                {"name": "Infrastructure as Code", "description": "Create Terraform templates", "skills": ["terraform", "aws", "ansible"]},
                {"name": "Monitoring System", "description": "Set up Prometheus and Grafana", "skills": ["prometheus", "grafana", "monitoring"]}
            ],
            "mobile_developer": [
                {"name": "Mobile App", "description": "Build a cross-platform mobile app", "skills": ["react native", "firebase", "api"]},
                {"name": "Fitness Tracker", "description": "Create a health tracking app", "skills": ["flutter", "sensors", "local storage"]}
            ]
        }
        
        # Get projects for target role
        role_key = target_role.replace(" ", "_").lower()
        if role_key in role_projects:
            projects.extend(role_projects[role_key])
        else:
            # Default projects for unknown roles
            projects.extend([
                {"name": "Portfolio Project", "description": "Build a personal portfolio", "skills": ["html", "css", "javascript"]},
                {"name": "REST API", "description": "Create a RESTful API", "skills": ["api", "database", "authentication"]},
                {"name": "Dashboard", "description": "Build an analytics dashboard", "skills": ["visualization", "data", "frontend"]}
            ])
        
        return projects
    
    def calculate_timeline(self, skill_gap: Dict) -> Dict:
        """Calculate estimated timeline for completing the roadmap."""
        total_weeks = 0
        category_timelines = {}
        
        for category, skills in skill_gap.items():
            duration = self.get_duration_for_category(category)
            # Parse duration to weeks
            if "month" in duration:
                months = int(duration.split("-")[0]) if "-" in duration else int(duration.split()[0])
                weeks = months * 4
            elif "week" in duration:
                weeks = int(duration.split("-")[0]) if "-" in duration else int(duration.split()[0])
            else:
                weeks = 4  # Default to 1 month
            
            total_weeks += weeks
            category_timelines[category] = {"duration": duration, "weeks": weeks}
        
        # Estimate total timeline
        if total_weeks <= 4:
            total_timeline = "1 month"
        elif total_weeks <= 8:
            total_timeline = "2 months"
        elif total_weeks <= 12:
            total_timeline = "3 months"
        elif total_weeks <= 16:
            total_timeline = "4 months"
        elif total_weeks <= 24:
            total_timeline = "6 months"
        else:
            total_timeline = "6-12 months"
        
        return {
            "total_timeline": total_timeline,
            "total_weeks": total_weeks,
            "category_timelines": category_timelines,
            "advice": "Learn at your own pace. Focus on one skill at a time."
        }
    
    def generate_roadmap_from_skills(self, current_skills: List[str], target_role: str, experience_level: str = "entry") -> Dict:
        """Generate a career roadmap from current skills to target role."""
        # Convert current skills to skill dictionary format
        skills_dict = {}
        for skill in current_skills:
            skill_lower = skill.lower()
            # Categorize the skill
            for category, patterns in self.load_skill_patterns().items():
                if skill_lower in patterns:
                    if category not in skills_dict:
                        skills_dict[category] = []
                    if skill_lower not in skills_dict[category]:
                        skills_dict[category].append(skill_lower)
                    break
        
        # Get required skills for target role
        analyzer = ResumeAnalyzer()
        required_skills = analyzer.get_required_skills(target_role)
        
        # Calculate skill gap
        skill_gap = analyzer.calculate_skill_gap(skills_dict, required_skills)
        
        # Generate roadmap
        analysis_result = {
            "current_skills": skills_dict,
            "skill_gap": skill_gap,
            "match_percentage": analyzer.calculate_match_percentage(skills_dict, required_skills),
            "target_role": target_role
        }
        
        return self.generate_roadmap(analysis_result, target_role)
