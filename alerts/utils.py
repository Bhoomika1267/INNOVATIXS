import re

def credibility_score(text='', has_media=False, geotag=False, user_reputation=0.5):
    score = 0.3
    if has_media: score += 0.25
    if geotag: score += 0.2
    score += (user_reputation * 0.2)
    if re.search(r'!!!|HELP|TRAPPED|URGENT', (text or '').upper()):
        score += 0.05
    score = max(0.0, min(score, 1.0))
    return round(score, 2)
