#
#  Copyright 2024 The InfiniFlow Authors. All Rights Reserved.
#
#  Licensed under the Apache License, Version 2.0 (the "License");
#  you may not use this file except in compliance with the License.
#  You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
#  Unless required by applicable law or agreed to in writing, software
#  distributed under the License is distributed on an "AS IS" BASIS,
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#  See the License for the specific language governing permissions and
#  limitations under the License.
#

import re

try:
    from camel_tools.tokenizers.word import simple_word_tokenize
    _CAMEL_AVAILABLE = True
except ImportError:
    _CAMEL_AVAILABLE = False

# Split on whitespace, Arabic punctuation (، ؛ ؟) and common ASCII punctuation.
# Hyphens are escaped with backslash; no implicit ranges are used.
_SPLIT_RE = re.compile(
    r'[\s،؛؟!"#$%&\'()*+,\-\./:;<=>?@\[\\\]^_`{|}~]+'
)

# Tokens that are only punctuation / digits (no Arabic or Latin letter)
_PUNCT_ONLY_RE = re.compile(r'^[\W\d]+$', re.UNICODE)

ARABIC_STOPWORDS = {
    # Prepositions and conjunctions
    "من", "إلى", "عن", "على", "في", "مع", "عند", "بعد", "قبل", "فوق",
    "تحت", "بين", "حول", "خلال", "ضد", "منذ", "رغم", "وفق", "نحو",
    "لدى", "حتى", "إذا", "لو", "كي", "بل", "أو", "أم", "ثم", "حيث",
    "كما", "مثل", "و", "ف", "ب", "ل", "ك",
    # Demonstratives and relative pronouns
    "هذا", "هذه", "ذلك", "تلك", "التي", "الذي", "الذين",
    # Personal pronouns
    "هو", "هي", "هم", "هن", "أنا", "نحن", "أنت", "أنتم", "أنتن",
    # Common auxiliaries
    "كان", "كانت", "كانوا", "يكون", "تكون", "ليس", "لست", "لسنا",
    # Particles
    "أن", "إن", "لأن", "لكن", "قد", "قط", "لا", "لن", "لم",
    "ما", "مما", "مهما", "كل", "بعض",
    # Degree adverbs
    "أكثر", "أقل", "جداً", "جدا",
    # Definite article and single-letter clitics
    "ال", "ا",
}


def is_arabic(text: str) -> bool:
    """Return True when more than 20 % of characters fall in the Arabic block (U+0600–U+06FF)."""
    if not text:
        return False
    arabic_count = sum(1 for c in text if '؀' <= c <= 'ۿ')
    return arabic_count / max(len(text), 1) > 0.2


def normalize(text: str) -> str:
    """Apply standard Arabic orthographic normalizations."""
    # Remove tatweel (kashida — decorative elongation U+0640)
    text = re.sub('ـ', '', text)
    # Unify alef variants (آ U+0622, أ U+0623, إ U+0625, ٱ U+0671) to bare alef (ا U+0627)
    text = re.sub('[آأإٱ]', 'ا', text)
    # Normalize teh marbuta (ة U+0629) to heh (ه U+0647) for suffix-agnostic matching
    text = re.sub('ة', 'ه', text)
    # Remove diacritics / harakat (U+064B–U+065F, U+0670 superscript alef)
    text = re.sub('[ً-ٰٟ]', '', text)
    return text


def split_sentences(text: str) -> list:
    """Split Arabic text into sentences on Arabic and Latin sentence-ending marks."""
    return [s.strip() for s in re.split(r'[؟؛\n.!?]+', text) if s.strip()]


def tokenize(text: str) -> str:
    """Normalize and tokenize Arabic text; return a space-joined token string.

    The returned format is compatible with rag_tokenizer.tokenize() —
    a single string of space-separated lowercase tokens.

    Uses camel-tools simple_word_tokenize when the package is installed;
    otherwise falls back to whitespace-and-punctuation splitting.
    """
    text = normalize(text)
    if _CAMEL_AVAILABLE:
        raw_tokens = simple_word_tokenize(text)
    else:
        raw_tokens = _SPLIT_RE.split(text)
    tokens = [t for t in raw_tokens if t and not _PUNCT_ONLY_RE.match(t)]
    return ' '.join(tokens)
