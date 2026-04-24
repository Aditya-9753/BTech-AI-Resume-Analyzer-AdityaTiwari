# This file is deprecated. ATS checking functionality has been moved to backend/nlp/ats_checker.py
# Import from the new location for backward compatibility

from backend.nlp.ats_checker import compute_ats_score

__all__ = ['compute_ats_score']