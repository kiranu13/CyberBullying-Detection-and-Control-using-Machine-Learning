import re


HASHTAG_PATTERN = re.compile(r'(?<!\w)#([A-Za-z0-9_]+)')


def extract_hashtags(text):
    if not text:
        return []

    seen = set()
    hashtags = []

    for match in HASHTAG_PATTERN.findall(text):
        hashtag = f'#{match}'
        lowered = hashtag.lower()
        if lowered not in seen:
            seen.add(lowered)
            hashtags.append(hashtag)

    return hashtags
