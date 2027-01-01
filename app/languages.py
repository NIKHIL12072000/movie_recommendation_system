"""Recognize language names in viewing requests using ISO language data."""
import re
import unicodedata
import pycountry

def normalize(text):
    return unicodedata.normalize("NFKC", text).casefold()

def language_names():
    names = {}
    for language in pycountry.languages:
        if getattr(language, "alpha_2", None):
            for name in [language.name, getattr(language, "common_name", "")]:
                if name:
                    names[normalize(name)] = language.alpha_3
    aliases = {
        "Punjabi": "pan", "Farsi": "fas", "Persian": "fas", "Mandarin": "cmn",
        "Cantonese": "yue", "Odia": "ori", "Oriya": "ori", "Chinese": "zho",
        "Bangla": "ben", "Bhojpuri": "bho", "English": "eng", "Hindi": "hin",
        "हिन्दी": "hin", "हिंदी": "hin", "தமிழ்": "tam", "తెలుగు": "tel",
        "മലയാളം": "mal", "বাংলা": "ben", "ಕನ್ನಡ": "kan", "मराठी": "mar",
    }
    names.update({normalize(name): code for name, code in aliases.items()})
    return names

NAMES = language_names()
PATTERN = re.compile(r"(?<!\w)(" + "|".join(re.escape(n) for n in sorted(NAMES, key=len, reverse=True)) + r")(?!\w)")

def label(code):
    language = pycountry.languages.get(alpha_3=code)
    return getattr(language, "common_name", language.name if language else code)

def detect_languages(text):
    text = normalize(text)
    included, excluded = [], []
    for match in PATTERN.finditer(text):
        code = NAMES[match.group()]
        prefix = text[max(0, match.start() - 35):match.start()]
        negative = re.search(r"\b(?:no|not|without|exclude|avoid|except)\s+(?:in\s+)?$", prefix)
        target = excluded if negative else included
        if code not in target:
            target.append(code)
    return [c for c in included if c not in excluded], excluded
