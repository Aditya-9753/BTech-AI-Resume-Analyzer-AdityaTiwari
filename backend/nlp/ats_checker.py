import re


def compute_ats_score(raw_text: str) -> float:
    score = 100
    if re.search(r'\btable\b', raw_text, flags=re.IGNORECASE):
        score -= 20
    if re.search(r'\bfigure\b|\bimage\b', raw_text, flags=re.IGNORECASE):
        score -= 20
    if re.search(r'\bchart\b|\bgraph\b', raw_text, flags=re.IGNORECASE):
        score -= 10
    if score < 20:
        score = 20
    return score
