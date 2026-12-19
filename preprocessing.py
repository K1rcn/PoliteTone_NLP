
import re
from langdetect import detect, LangDetectException

def clean_text(text):
    text = str(text)
    text = re.sub(r'http\S+|www\S+', '', text)
    text = re.sub(r'@\w+', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def detect_language(text):
    # Urdu script detection
    if re.search(r'[\u0600-\u06FF]', text):
        return "Urdu"

    # Roman Urdu detection
    roman_words = ["tum", "tumhein", "karo", "nahi",
                   "hai", "ho", "mera", "aap", "ghalat"]

    words = text.lower().split()

    if any(word in roman_words for word in words):
        return "Roman Urdu"

    try:
        return detect(text)
    except LangDetectException:
        return "Unknown"


def preprocess_text(text):
    cleaned = clean_text(text)
    language = detect_language(cleaned)

    return cleaned, language
