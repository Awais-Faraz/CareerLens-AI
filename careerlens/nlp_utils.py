"""Small, dependency-free NLP helpers (no NLTK/spaCy download needed).

Pipeline used everywhere in the project:
    raw text -> clean_text -> tokenize -> remove stop-words -> light stemming
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter

_BULLET_CHARS = "\u2022\u25cf\u25aa\u25a0\u25cb\u2023\u2043\u2219\uf0b7\uf0a7\uf076\u00b7\u25e6\u2756\u27a2"

STOPWORDS = set("""
a about above after again all also am an and any are as at be because been before being below between both but by
can could did do does doing down during each few for from further had has have having he her here hers him his how
i if in into is it its itself just me more most my no nor not of off on once only or other our out over own same
she should so some such than that the their them then there these they this those through to too under until up
very was we were what when where which while who whom why will with would you your yours yourself able etc via per
within across among
""".split())

# Words that appear in nearly every job post / resume and carry no signal.
DOMAIN_STOPWORDS = set("""
experience work working works years year ability strong team teams looking required requirements requirement preferred
candidate candidates responsibilities responsibility including include includes skills skill knowledge understanding
good excellent using use used role position job company join minimum plus bonus ideal opportunity must should
will etc related relevant like new help well need needs make building build develop developing development
responsible etc based degree seeking equivalent proven demonstrated familiarity familiar hands-on hands on
""".split())

_TOKEN_RE = re.compile(r"[a-z][a-z0-9+#]*(?:[.\-][a-z0-9+#]+)*")
_SENT_SPLIT = re.compile(r"[.!?\n]+")


def clean_text(text: str) -> str:
    """Normalise raw (often messy PDF) text while keeping line breaks."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text)
    for ch in _BULLET_CHARS:
        text = text.replace(ch, "- ")
    text = text.replace("\u00a0", " ").replace("\t", " ").replace("\r", "\n")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", text)
    text = re.sub(r"[ ]{2,}", " ", text)
    text = re.sub(r"(?m)^-[ ]*\n+(?=\S)", "- ", text)  # PDF bullets often sit on their own line
    text = re.sub(r"\n{3,}", "\n\n", text)
    return "\n".join(line.strip() for line in text.split("\n")).strip()


def tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall((text or "").lower())


def stem(word: str) -> str:
    """Very light suffix stemmer: good enough to match 'modeling' with 'models'."""
    w = word
    if len(w) <= 3:
        return w
    if w.endswith("ies") and len(w) > 4:
        w = w[:-3] + "y"
    elif w.endswith(("ss", "is", "us", "ics")):
        pass
    elif w.endswith("s"):
        w = w[:-1]
    for _ in range(2):
        for suf in ("ation", "ment", "ing", "er", "ed", "ly"):
            if w.endswith(suf) and len(w) - len(suf) >= 4:
                w = w[: -len(suf)]
                break
    return w


def content_tokens(text: str) -> list[str]:
    """Lower-case tokens without stop-words (not stemmed)."""
    return [t for t in tokenize(text) if len(t) > 1 and t not in STOPWORDS and t not in DOMAIN_STOPWORDS]


def stem_set(text: str) -> set[str]:
    return {stem(t) for t in content_tokens(text)}


def top_keywords(text: str, n: int = 20, exclude: set[str] | None = None) -> list[str]:
    """Most frequent meaningful words (display form), ties broken alphabetically."""
    exclude = {e.lower() for e in (exclude or set())}
    counts: Counter[str] = Counter()
    display: dict[str, Counter] = {}
    for tok in content_tokens(text):
        if tok.isdigit() or tok in exclude:
            continue
        s = stem(tok)
        counts[s] += 1
        display.setdefault(s, Counter())[tok] += 1
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:n]
    return [display[s].most_common(1)[0][0] for s, _ in ranked]


def sentence_word_counts(text: str) -> list[int]:
    out = []
    for seg in _SENT_SPLIT.split(text or ""):
        n = len(seg.split())
        if n >= 3:
            out.append(n)
    return out


def avg_sentence_length(text: str) -> float:
    counts = sentence_word_counts(text)
    return sum(counts) / len(counts) if counts else 0.0


def word_count(text: str) -> int:
    return len((text or "").split())
