import pytest
from nlp.preprocessing import text_preprocessor
from nlp.skill_extractor import extract_skills, extract_experience_years
from nlp.resume_scorer import compute_score, compute_selection_probability
from nlp.ats_checker import compute_ats_score
from nlp.similarity import text_similarity


class TestTextPreprocessor:
    """Test text preprocessing functionality."""

    def test_clean_text_basic(self):
        """Test basic text cleaning."""
        text = "Hello, World! This is a test."
        cleaned = text_preprocessor.clean_text(text)
        assert cleaned == "hello world this is a test"

    def test_clean_text_with_noise(self):
        """Test cleaning text with noise patterns."""
        text = "Contact: test@example.com | Page 1/5 | www.example.com"
        cleaned = text_preprocessor.clean_text(text)
        assert "test@example.com" not in cleaned
        assert "page" not in cleaned
        assert "www.example.com" not in cleaned

    def test_tokenize_sentences(self):
        """Test sentence tokenization."""
        text = "This is sentence one. This is sentence two! What about this?"
        sentences = text_preprocessor.tokenize_sentences(text)
        assert len(sentences) == 3
        assert "sentence one" in sentences[0].lower()

    def test_extract_key_phrases(self):
        """Test key phrase extraction."""
        text = "Python developer with experience in machine learning and data science."
        phrases = text_preprocessor.extract_key_phrases(text, max_phrases=5)
        assert len(phrases) > 0
        assert any("python developer" in phrase.lower() for phrase in phrases)


class TestSkillExtractor:
    """Test skill extraction functionality."""

    def test_extract_skills_basic(self):
        """Test basic skill extraction."""
        text = "I am proficient in Python, Java, and SQL databases."
        found_skills, _ = extract_skills(text)
        assert "python" in found_skills
        assert "java" in found_skills
        assert "sql" in found_skills

    def test_extract_skills_case_insensitive(self):
        """Test case-insensitive skill extraction."""
        text = "Experience with PYTHON and javascript."
        found_skills, _ = extract_skills(text)
        assert "python" in found_skills
        assert "javascript" in found_skills

    def test_extract_experience_years(self):
        """Test experience years extraction."""
        text = "5 years of experience in software development."
        years = extract_experience_years(text)
        assert years == 5.0

    def test_extract_experience_years_multiple(self):
        """Test extraction with multiple year mentions."""
        text = "2 years as junior developer, 3 years as senior developer."
        years = extract_experience_years(text)
        assert years == 3.0  # Should return maximum

    def test_extract_experience_years_no_match(self):
        """Test extraction when no years mentioned."""
        text = "No experience mentioned here."
        years = extract_experience_years(text)
        assert years == 0.0


class TestResumeScorer:
    """Test resume scoring functionality."""

    def test_compute_score_normal_mode(self):
        """Test score computation in normal mode."""
        result = compute_score(
            skill_score=80.0,
            experience_score=70.0,
            education_score=90.0,
            mode="normal"
        )

        assert "skills" in result
        assert "experience" in result
        assert "education" in result
        assert "final" in result
        assert 0 <= result["final"] <= 100

    def test_compute_score_job_level_mode(self):
        """Test score computation in job-level mode."""
        result = compute_score(
            skill_score=85.0,
            experience_score=75.0,
            education_score=95.0,
            mode="job-level",
            job_level="senior"
        )

        assert result["final"] > 0
        assert "weights" in result

    def test_compute_selection_probability(self):
        """Test selection probability computation."""
        prob = compute_selection_probability(
            match_score=85.0,
            ats_score=90.0,
            semantic_score=80.0
        )

        assert 0 <= prob <= 100
        # Should be around (85*0.65) + (90*0.20) + (80*0.15) = 55.25 + 18 + 12 = 85.25
        assert abs(prob - 85.25) < 1

    def test_compute_score_bounds_checking(self):
        """Test that scores are bounded correctly."""
        result = compute_score(
            skill_score=150.0,  # Over 100
            experience_score=-10.0,  # Under 0
            education_score=75.0,
            mode="normal"
        )

        assert result["skills"] == 100.0
        assert result["experience"] == 0.0
        assert result["education"] == 75.0


class TestATSChecker:
    """Test ATS compatibility checking."""

    def test_compute_ats_score_clean_resume(self):
        """Test ATS score for clean resume."""
        text = "Professional software developer with experience in Python and Java."
        score = compute_ats_score(text)
        assert score == 100  # No problematic elements

    def test_compute_ats_score_with_tables(self):
        """Test ATS score penalty for tables."""
        text = "Experience | Years | Skills table data here"
        score = compute_ats_score(text)
        assert score == 80  # 20 point penalty for table

    def test_compute_ats_score_with_images(self):
        """Test ATS score penalty for images."""
        text = "Check out this image of my work experience."
        score = compute_ats_score(text)
        assert score == 80  # 20 point penalty for image

    def test_compute_ats_score_multiple_penalties(self):
        """Test multiple ATS penalties."""
        text = "Table data | Figure 1 | Chart showing experience | Image attached"
        score = compute_ats_score(text)
        assert score == 50  # table -20, figure/image -20, chart -10 = 50

    def test_compute_ats_score_minimum_score(self):
        """Test minimum ATS score."""
        text = "Table | Figure | Chart | Graph | Image | Diagram"
        score = compute_ats_score(text)
        assert score == 50  # table -20, figure/image -20, chart/graph -10 = 50


class TestTextSimilarity:
    """Test text similarity functionality."""

    def test_jaccard_similarity_identical(self):
        """Test Jaccard similarity for identical texts."""
        text = "Python developer with experience"
        similarity = text_similarity.jaccard_similarity(text, text)
        assert similarity == 1.0

    def test_jaccard_similarity_different(self):
        """Test Jaccard similarity for different texts."""
        text1 = "Python developer"
        text2 = "Java programmer"
        similarity = text_similarity.jaccard_similarity(text1, text2)
        assert similarity < 1.0
        assert similarity >= 0.0

    def test_cosine_similarity(self):
        """Test cosine similarity."""
        text1 = "machine learning engineer"
        text2 = "machine learning developer"
        similarity = text_similarity.cosine_similarity(text1, text2)
        assert 0 <= similarity <= 1

    def test_levenshtein_similarity(self):
        """Test Levenshtein similarity."""
        text1 = "developer"
        text2 = "develper"  # One character different
        similarity = text_similarity.levenshtein_similarity(text1, text2)
        assert similarity > 0.8  # Should be very similar

    def test_ngram_similarity(self):
        """Test n-gram similarity."""
        text1 = "python skills required for job"
        text2 = "python skills needed for project"
        bigram_sim = text_similarity.ngram_similarity(text1, text2, n=2)
        assert bigram_sim > 0  # Should have common "python skills" bigram

    def test_combined_similarity(self):
        """Test combined similarity metrics."""
        text1 = "Python web developer"
        text2 = "Python web programmer"
        result = text_similarity.combined_similarity(text1, text2)

        assert "jaccard" in result
        assert "cosine" in result
        assert "levenshtein" in result
        assert "final_score" in result
        assert 0 <= result["final_score"] <= 100

    def test_find_similar_phrases(self):
        """Test finding similar phrases."""
        query = "machine learning experience"
        text = "I have experience in machine learning and artificial intelligence."
        similar = text_similarity.find_similar_phrases(query, text, threshold=0.4)
        assert len(similar) > 0
        assert any("machine learning" in phrase["phrase"].lower() for phrase in similar)