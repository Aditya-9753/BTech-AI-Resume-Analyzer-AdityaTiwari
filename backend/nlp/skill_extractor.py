import re
from typing import Tuple, List

COMMON_SKILLS = [
    'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'golang', 'rust',
    'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch',
    'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform',
    'react', 'vue', 'angular', 'node', 'express', 'fastapi', 'django', 'flask',
    'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy',
    'git', 'gitlab', 'github', 'bitbucket', 'jira', 'trello',
    'linux', 'windows', 'macos', 'unix', 'bash', 'powershell',
    'excel', 'tableau', 'power bi', 'looker', 'grafana',
    'html', 'css', 'sass', 'bootstrap', 'tailwind',
    'rest', 'graphql', 'api', 'soap', 'grpc',
    'agile', 'scrum', 'kanban', 'devops', 'ci/cd',
    'microservices', 'architecture', 'design patterns', 'solid principles',
    'junit', 'pytest', 'selenium', 'cypress', 'postman',
    'apache', 'nginx', 'load balancing', 'caching'
]


def extract_skills(text: str) -> Tuple[List[str], List[str]]:
    """Extract skills from text using pattern matching."""
    if not text:
        return [], COMMON_SKILLS
    
    found = set()
    text_lower = text.lower()
    
    for skill in COMMON_SKILLS:
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower, flags=re.IGNORECASE):
            found.add(skill)
    
    return sorted(found), COMMON_SKILLS


def extract_experience_years(text: str) -> float:
    """Extract years of experience from text."""
    if not text:
        return 0.0
    
    matches = re.findall(r'(\d+(?:\.\d+)?)\s*(?:years|yrs|year)', text, flags=re.IGNORECASE)
    if not matches:
        return 0.0
    
    values = [float(x) for x in matches]
    return max(values)


def extract_education_level(text: str) -> str:
    """Extract education level from text."""
    if not text:
        return 'high school'
    
    text_lower = text.lower()
    levels = {
        'phd': 5,
        'ph.d': 5,
        'doctorate': 5,
        'doctor': 5,
        'master': 4,
        'msc': 4,
        'm.s': 4,
        'mba': 4,
        'bachelor': 3,
        'bsc': 3,
        'b.s': 3,
        'b.tech': 3,
        'diploma': 2,
        'high school': 1,
        'secondary': 1,
    }
    
    best_level = ('high school', 0)
    
    for keyword, score in levels.items():
        if keyword in text_lower and score > best_level[1]:
            best_level = (keyword, score)
    
    return best_level[0]
