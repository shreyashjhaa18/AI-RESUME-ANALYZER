"""Compare a resume and a job description using TF-IDF and cosine similarity."""

import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Rough bands used only to give the number a friendly label.
STRONG_THRESHOLD = 45.0
MODERATE_THRESHOLD = 25.0


def clean_text(text):
    """Lowercase the text and remove punctuation so that 'Python,' and 'python' look the same."""
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r"[^a-z0-9+#\s]", " ", text)  # keep + and # so c++ and c# survive
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def calculate_similarity_score(resume_text, job_text):
    """Return a similarity percentage between 0.0 and 100.0.

    Steps:
    1. Clean both texts.
    2. TF-IDF turns each text into a vector of word weights. Words that are
       rare across the two texts get a higher weight than common words.
    3. Cosine similarity measures the angle between the two vectors:
       1.0 means identical word usage, 0.0 means no shared words.
    """
    resume_clean = clean_text(resume_text)
    job_clean = clean_text(job_text)

    if not resume_clean or not job_clean:
        return 0.0

    # Single words and two-word phrases (e.g. "machine learning") are both used.
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    try:
        matrix = vectorizer.fit_transform([resume_clean, job_clean])
    except ValueError:
        # Happens when a text contains only stop words, so there is nothing to compare.
        return 0.0

    score = cosine_similarity(matrix[0], matrix[1])[0][0]
    return round(min(max(float(score), 0.0), 1.0) * 100, 1)


def get_similarity_label(score):
    """Turn the number into a short, honest label."""
    if score >= STRONG_THRESHOLD:
        return "Strong wording overlap"
    if score >= MODERATE_THRESHOLD:
        return "Moderate wording overlap"
    return "Low wording overlap"
