"""Small, offline content-based search and recommendation engine."""

import math
import re
from collections import Counter

BOOKS = """The Design of Everyday Things|Don Norman|Design|usability products psychology interfaces human interaction
Dune|Frank Herbert|Fiction|desert ecology science fiction space politics
Clean Code|Robert C. Martin|Computing|software engineering programming refactoring testing
A Brief History of Time|Stephen Hawking|Science|physics cosmology universe space
Atomic Habits|James Clear|Psychology|behavior routines self improvement
The Alchemist|Paulo Coelho|Fiction|travel dreams desert adventure
Designing Data-Intensive Applications|Martin Kleppmann|Computing|databases software systems architecture distributed processing
Thinking, Fast and Slow|Daniel Kahneman|Psychology|behavior decisions economics cognition
The Pragmatic Programmer|David Thomas & Andrew Hunt|Computing|software engineering programming testing
Cosmos|Carl Sagan|Science|universe astronomy stars space physics
The Little Prince|Antoine de Saint-Exupéry|Fiction|space friendship desert adventure
The Psychology of Money|Morgan Housel|Psychology|finance economics behavior decisions
Don't Make Me Think|Steve Krug|Design|web usability interfaces products
Foundation|Isaac Asimov|Fiction|science fiction space politics civilization
Introduction to Algorithms|Thomas H. Cormen et al.|Computing|programming algorithms data structures complexity
The Selfish Gene|Richard Dawkins|Science|biology evolution genetics
Refactoring|Martin Fowler|Computing|software engineering programming design testing
A Room of One’s Own|Virginia Woolf|Literature|writing women essays independence
The Elements of Typographic Style|Robert Bringhurst|Design|typography books print layout
The Hobbit|J.R.R. Tolkien|Fiction|fantasy adventure travel
Deep Learning|Ian Goodfellow et al.|Computing|machine learning neural networks artificial intelligence
The Martian|Andy Weir|Fiction|space science fiction survival
Silent Spring|Rachel Carson|Science|biology nature ecology environment
The Art of Color|Johannes Itten|Design|painting art theory color""".splitlines()

GROUPS = [
    "coding programming developer software code برمجة البرمجة حاسوب",
    "psychology behavior mindset habits عادات نفس",
    "space astronomy cosmos universe فضاء فلك",
    "design ux usability تصميم",
    "fiction novels stories روايات رواية",
    "science sciences علوم",
    "data databases sql بيانات",
    "biology nature أحياء",
    "ai neural intelligence machine ذكاء",
    "physics فيزياء",
    "finance money مال",
]


def tokens(text):
    words = re.findall(r"\w+", text.casefold())
    return Counter(
        words
        + [
            f"group{i}"
            for i, group in enumerate(GROUPS)
            if set(words).intersection(group.split())
        ]
    )


def rank(books, query="", history=()):
    """Fit TF-IDF on this catalog, then compare to a query or a reader profile."""

    def describe(b):
        return " ".join(b[k] for k in ("title", "author", "category", "tags"))

    docs = [tokens(describe(b)) for b in books]
    df = Counter(term for d in docs for term in d)

    def vector(d):
        v = {k: n * (1 + math.log((1 + len(docs)) / (1 + df[k]))) for k, n in d.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        return {k: x / norm for k, x in v.items()}

    profile = vector(
        tokens(query)
        if query
        else sum((d for b, d in zip(books, docs) if b["id"] in history), Counter())
    )
    scores = []
    for b, d in zip(books, docs):
        if b["id"] in history:
            continue
        score = sum(profile.get(k, 0) * v for k, v in vector(d).items())
        if query and query.casefold() in describe(b).casefold():
            score += 1
        if score or not (query or history):
            scores.append((score, b))
    return [b for _, b in sorted(scores, key=lambda x: -x[0])]
