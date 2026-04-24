import sys
sys.path.append('.')
from backend.nlp.similarity import TextSimilarity
import re

ts = TextSimilarity()
query = 'machine learning experience'
text = 'I have experience in machine learning and artificial intelligence.'

phrases = re.split(r'[.!?;:]', text)
phrases = [p.strip() for p in phrases if p.strip()]
print('Phrases:', phrases)

for phrase in phrases:
    print(f'Phrase: "{phrase}" (len={len(phrase.split())})')
    if len(phrase.split()) >= 3:
        sim = ts.combined_similarity(query, phrase)['weighted_average']
        print(f'  Similarity: {sim}')