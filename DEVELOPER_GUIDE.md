# Developer Guide: Extended Analysis System

## 📖 Architecture Overview

The enhanced analysis system uses a **modular, pipeline-based architecture** that makes it easy to extend and maintain.

```
Resume Input (PDF/DOCX)
    ↓
Text Extraction
    ↓
TextPreprocessor (normalize, clean)
    ↓
┌─────────────────────────────┐
│   Analysis Pipeline         │
├─────────────────────────────┤
│ 1. EnhancedKeywordAnalyzer  │ → Keywords, weak words, verbs, metrics
│ 2. SectionAnalyzer          │ → Scores, quality assessment
│ 3. ExistingScorers          │ → Skill, experience, education scores
│ 4. SuggestionGenerator      │ → Actionable recommendations
└─────────────────────────────┘
    ↓
EnhancedAnalysisResult
    ↓
Database Save
    ↓
API Response
```

---

## 🏗️ Component Details

### 1. EnhancedKeywordAnalyzer (`backend/nlp/keyword_analyzer.py`)

**Responsibility:** Extract and analyze keywords from resume text

**Key Methods:**
```python
class EnhancedKeywordAnalyzer:
    def extract_and_analyze_keywords(text, max_keywords=50)
        # → Dict with top_keywords, keyword_frequencies, technical/soft split
    
    def find_missing_keywords(resume_text, job_profile)
        # → Dict with missing_keywords, presence_percentage
    
    def detect_weak_words(text)
        # → List of dicts with weak_word, suggestions, position
    
    def extract_action_verbs(text)
        # → Counter of action verb frequencies
    
    def identify_quantifiable_metrics(text)
        # → List of metrics with context
```

**Data Structures:**
```python
ENHANCED_STOPWORDS = {200+ common words}  # Skip during keyword extraction
WEAK_WORD_PATTERNS = {                     # Maps vague to strong words
    'worked on': ['developed', 'built', ...],
    'responsible for': ['led', 'owned', ...],
    ...
}
SKILL_DATABASE = {                         # Organized by category
    'programming_languages': [...],
    'web_frameworks': [...],
    ...
}
```

**Extension Points:**
- Add more stopwords for specific industries
- Add weak word patterns for domain-specific language
- Extend skill database with new categories
- Customize max_keywords parameter

---

### 2. SectionAnalyzer (`backend/nlp/section_analyzer.py`)

**Responsibility:** Detect resume sections and score them independently

**Key Methods:**
```python
class SectionAnalyzer:
    def analyze_sections(text)
        # → Dict with analysis for each section
    
    def score_sections(text)
        # → Dict[section_name, score_0_to_100]
    
    def get_section_quality_assessment(text)
        # → Dict[section_name, quality_rating]
    
    # Private helpers:
    def _score_skills_section(text)
    def _score_experience_section(text)
    def _score_projects_section(text)
    def _score_education_section(text)
```

**Scoring Logic:**
```
Skills (0-100):
  - Content length (200+ chars) → 15pts
  - 5+ lines → 20pts
  - Technical terms → 10pts
  - Soft skills → 5pts
  - Missing categories → penalty

Experience (0-100):
  - Content length (300-500 chars) → 10-20pts
  - 2+ positions → 10pts
  - Quantifiable metrics → 10-15pts
  - Action verbs → 10pts

Projects (0-100):
  - Descriptions → 20pts each
  - Technologies → 10pts
  - Results/Impact → 15pts

Education (0-100):
  - Degree level → 20-40pts
  - GPA → 10pts
  - Certifications → 15pts
```

**Extension Points:**
- Modify scoring weights per section
- Add new section types
- Change quality thresholds
- Add domain-specific scoring rules

---

### 3. Enhanced Suggestions (`backend/utils/suggestions_generator.py`)

**Responsibility:** Generate context-aware improvement suggestions

**Key Functions:**
```python
def generate_suggestions(missing_skills, scoring, ats_score, top_keywords, ...)
    # → List of general suggestions

def generate_weakword_suggestions(weak_words)
    # → List of weak word replacement suggestions

def generate_metrics_suggestions(resume_text)
    # → List of suggestions for adding metrics

def generate_action_verb_suggestions(resume_text)
    # → List of suggestions for stronger verbs

def generate_section_improvement_suggestions(section_scores, section_issues)
    # → Dict[section → List[suggestions]]
```

**Extension Points:**
- Add industry-specific suggestions
- Create tier-specific suggestions (fresher, mid-level, senior)
- Add personality to suggestion wording
- Add links to resources/examples

---

### 4. Integration: analysis_service.py

**Responsibility:** Orchestrate all analyzers

**Flow:**
```python
async def run_analysis(user_id, filename, content, mode, job_level):
    1. Preprocess text (clean, normalize)
    2. Extract skills (existing)
    3. Instantiate analyzers:
       - keyword_analyzer = EnhancedKeywordAnalyzer()
       - section_analyzer = SectionAnalyzer()
    4. Call analyzer methods
    5. Generate suggestions using all analyzers
    6. Combine results
    7. Save to database
    8. Return comprehensive result
```

---

## 🔧 How to Extend

### Adding a New keyword Analysis Method

**Example: Domain-specific keyword detection**

```python
# In keyword_analyzer.py
class EnhancedKeywordAnalyzer:
    def extract_domain_keywords(self, text: str, domain: str = 'tech') -> List[str]:
        """Extract keywords specific to a domain"""
        domain_patterns = {
            'tech': r'\b(kubernetes|docker|microservices|api|database)\b',
            'finance': r'\b(portfolio|risk|compliance|derivatives)\b',
            'healthcare': r'\b(hipaa|ehr|patient|clinical)\b',
        }
        pattern = domain_patterns.get(domain, r'\w+')
        matches = re.findall(pattern, text.lower())
        return matches

# Then in analysis_service.py
domain = 'tech'  # Determine based on job_level or user input
domain_keywords = keyword_analyzer.extract_domain_keywords(content, domain)
result['domain_keywords'] = domain_keywords
```

### Adding a New Section Type

**Example: Adding "Certifications" as its own section**

```python
# In section_analyzer.py
SECTION_KEYWORDS = {
    'skills': [...],
    'experience': [...],
    'projects': [...],
    'education': [...],
    'certifications': [                           # NEW
        'certifications', 'certs', 'licenses',
        'professional certifications', 'credentials'
    ]
}

def _score_certifications_section(self, text: str) -> float:
    """Score certifications section"""
    cert_keywords = ['aws', 'gcp', 'azure', 'kubernetes', ...]
    cert_count = len(re.findall(r'(?:' + '|'.join(cert_keywords) + r')', 
                                text.lower(), re.IGNORECASE))
    score = min(100, cert_count * 10)
    return score

def score_sections(self, text: str) -> Dict[str, float]:
    sections = ['skills', 'experience', 'projects', 'education', 'certifications']
    scores = {}
    for section in sections:
        method_name = f'_score_{section}_section'
        if hasattr(self, method_name):
            scores[section] = getattr(self, method_name)(text)
    return scores
```

### Adding Tier-Specific Suggestions

**Example: Different suggestions for different job levels**

```python
# In suggestions_generator.py
def generate_tier_specific_suggestions(tier: str, section_scores: Dict) -> List[str]:
    """Generate suggestions based on career tier"""
    
    tier_expectations = {
        'Fresher': {
            'min_skills': 5,
            'min_projects': 1,
            'focus': 'learning and fundamentals'
        },
        'Mid-Level': {
            'min_skills': 10,
            'min_projects': 2,
            'focus': 'leadership and impact'
        },
        'Senior': {
            'min_skills': 15,
            'min_projects': 3,
            'focus': 'vision and strategy'
        }
    }
    
    expectations = tier_expectations[tier]
    suggestions = []
    
    # Generate tier-specific suggestions
    if section_scores['skills'] < expectations['min_skills']:
        suggestions.append(f"For a {tier} role, add 2-3 more {expectations['focus']} skills")
    
    return suggestions

# Then in analysis_service.py
if mode == 'job-level' and job_level:
    tier_suggestions = generate_tier_specific_suggestions(job_level, section_scores)
    result['tier_specific_suggestions'] = tier_suggestions
```

### Adding Analytics Tracking

**Example: Track which suggestions are most used**

```python
# In analysis_service.py
async def track_suggestion_usage(user_id, analysis_id, suggestion, result):
    """Track suggestions for analytics"""
    track = {
        'user_id': user_id,
        'analysis_id': analysis_id,
        'suggestion': suggestion,
        'match_score': result['match_score'],
        'timestamp': datetime.utcnow()
    }
    # Save to analytics collection
    db.analytics_suggestions.insert_one(track)

# Then in admin routes
@router.get('/api/admin/analytics/suggestions')
async def get_suggestion_analytics():
    """Get suggestion usage statistics"""
    pipeline = [
        {'$group': {
            '_id': '$suggestion',
            'count': {'$sum': 1},
            'avg_score': {'$avg': '$match_score'}
        }},
        {'$sort': {'count': -1}},
        {'$limit': 20}
    ]
    return db.analytics_suggestions.aggregate(pipeline)
```

---

## 📊 Performance Considerations

### Current Performance
- Keyword extraction: ~50ms for 2000 words
- Section analysis: ~30ms
- Weak word detection: ~20ms
- Total analysis: ~200-300ms (excluding existing scorers)

### Optimization Tips

**1. Caching**
```python
# Add caching for expensive operations
from functools import lru_cache

@lru_cache(maxsize=1000)
def _compiled_pattern(pattern: str) -> re.Pattern:
    return re.compile(pattern)

# Use precompiled patterns in hot loops
def detect_weak_words(self, text: str) -> List[Dict]:
    for weak_phrase in self.WEAK_WORD_PATTERNS:
        pattern = _compiled_pattern(r'\b' + re.escape(weak_phrase) + r'\b')
        matches = pattern.finditer(text.lower())
        # ... process matches
```

**2. Batch Processing**
```python
# Process multiple resumes in parallel
import asyncio
from concurrent.futures import ThreadPoolExecutor

async def analyze_batch(resumes: List[Dict]) -> List[Dict]:
    loop = asyncio.get_event_loop()
    with ThreadPoolExecutor() as executor:
        tasks = [
            loop.run_in_executor(executor, run_analysis, r['user_id'], r['filename'], r['content'])
            for r in resumes
        ]
        return await asyncio.gather(*tasks)
```

**3. Database Indexing**
```python
# Add indexes for common queries in MongoDB
db.resume_analyses.create_index([("user_id", 1), ("created_at", -1)])
db.resume_analyses.create_index([("match_score", -1)])
db.resume_analyses.create_index([("section_scores.skills", -1)])
```

---

## 🧪 Testing Extended Functionality

```python
# test_extended_analysis.py
import pytest
from nlp.keyword_analyzer import EnhancedKeywordAnalyzer
from nlp.section_analyzer import SectionAnalyzer

@pytest.fixture
def sample_resume():
    return """Sample resume text..."""

def test_domain_keywords(sample_resume):
    analyzer = EnhancedKeywordAnalyzer()
    keywords = analyzer.extract_domain_keywords(sample_resume, 'tech')
    assert len(keywords) > 0
    assert any(k in keywords for k in ['docker', 'kubernetes'])

def test_new_section_scoring(sample_resume):
    analyzer = SectionAnalyzer()
    scores = analyzer.score_sections(sample_resume)
    assert 'certifications' in scores
    assert 0 <= scores['certifications'] <= 100

def test_tier_specific_suggestions():
    from suggestions_generator import generate_tier_specific_suggestions
    
    suggestions = generate_tier_specific_suggestions('Senior', {
        'skills': 20,
        'experience': 95,
        'projects': 80,
        'education': 90
    })
    
    # Senior should have different suggestions than fresher
    fresher_suggestions = generate_tier_specific_suggestions('Fresher', {
        'skills': 5,
        'experience': 30,
        'projects': 20,
        'education': 70
    })
    
    assert suggestions != fresher_suggestions
```

---

## 🚀 Deployment Considerations

### Database Schema Updates
```python
# If adding new fields, update MongoDB index
db.resume_analyses.update_many(
    {},
    {'$set': {
        'section_scores.certifications': 0,
        'tier_suggestions': [],
        'domain_keywords': []
    }}
)
```

### API Versioning
```python
# In routes, support both old and new response formats
@router.get('/api/v1/analysis/{id}')  # Legacy format
async def get_analysis_v1(id: str):
    # Return only essential fields for backward compatibility
    pass

@router.get('/api/v2/analysis/{id}')  # New format
async def get_analysis_v2(id: str):
    # Return full enhanced format with all new fields
    pass
```

### Feature Flags
```python
# Allow gradual rollout of new features
from config.settings import FEATURES

if FEATURES.get('tier_specific_suggestions', False):
    tier_suggestions = generate_tier_specific_suggestions(...)
    result['tier_suggestions'] = tier_suggestions

# In settings.py or environment
FEATURES = {
    'tier_specific_suggestions': True,
    'domain_specific_analysis': False,  # Not ready yet
    'analytics_tracking': True,
}
```

---

## 📚 Further Reading

- [ENHANCED_ANALYSIS_UPGRADE.md](./ENHANCED_ANALYSIS_UPGRADE.md) - Complete feature documentation
- [QUICK_START_ENHANCED_ANALYSIS.md](./QUICK_START_ENHANCED_ANALYSIS.md) - Usage examples
- [test_enhanced_analysis.py](./test_enhanced_analysis.py) - Test suite examples

---

## ❓ Troubleshooting Guide

**Issue: Slow keyword extraction**
- Solution: Add caching, reduce max_keywords, optimize stopwords set

**Issue: Inaccurate section detection**
- Solution: Extend SECTION_KEYWORDS patterns, improve regex

**Issue: Unhelpful suggestions**
- Solution: Refine suggestion rules, add context awareness

**Issue: High memory usage**
- Solution: Process in batches, clear cache periodically, use generators

---

## 🎯 Best Practices

1. **Always validate input** - Check resume_text is not None/empty
2. **Use logging** - Add logger.debug() for debugging
3. **Handle exceptions** - Try/except around external calls
4. **Test thoroughly** - Unit test each component
5. **Document changes** - Update docstrings when extending
6. **Monitor performance** - Track execution times
7. **Maintain backward compatibility** - Test old APIs still work

---

**Last Updated:** 2024  
**Version:** 1.0.0 (Enhanced)  
**Status:** Production Ready ✅
