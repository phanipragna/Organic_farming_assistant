import json
from functools import lru_cache
from pathlib import Path


SUPPORTED_LANGUAGES = {
    'en': 'English',
    'te': 'తెలుగు',
    'hi': 'हिन्दी',
}

TRANSLATIONS_DIR = Path(__file__).resolve().parent / 'translations'


@lru_cache(maxsize=len(SUPPORTED_LANGUAGES))
def load_catalog(language):
    if language not in SUPPORTED_LANGUAGES:
        language = 'en'

    path = TRANSLATIONS_DIR / f'{language}.json'
    with path.open(encoding='utf-8') as catalog_file:
        return json.load(catalog_file)


def translate_text(request, text):
    language = getattr(request, 'LANGUAGE_CODE', 'en')
    return load_catalog(language).get(text, text)


def translate_message(request, text, **values):
    return translate_text(request, text).format(**values)
