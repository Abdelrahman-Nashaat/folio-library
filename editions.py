"""Catalog presentation. Match the original title and author before showing artwork."""

from catalog import BOOKS

# Each printed sheet holds three columns and two rows of cover designs.
ORDER = [
    2,
    4,
    6,
    5,
    20,
    1,
    3,
    11,
    12,
    22,
    8,
    10,
    7,
    9,
    13,
    14,
    15,
    16,
    17,
    18,
    19,
    21,
    23,
    24,
]
NOTES = [
    "Why do we push doors that need pulling? Don Norman shows how the shape of an object teaches us to use it.",
    "On the desert planet Arrakis, a young heir finds his family caught in a struggle over the most valuable resource in the universe.",
    "Examples in Java show how naming, small functions and tests can make code easier to change.",
    "From black holes to the beginning of the universe, Hawking asks how much of time itself physics can explain.",
    "A practical look at how cues, rewards and small changes to our surroundings shape daily routines.",
    "A shepherd leaves Spain in search of treasure and follows a dream across the desert toward Egypt.",
    "Follow data across storage engines, replicas and distributed systems to understand what reliability costs.",
    "Kahneman explores how quick judgments and deliberate reasoning shape decisions under uncertainty.",
    "A collection of practical lessons on debugging, automation and the habits of adaptable developers.",
    "A journey from ancient stargazers to distant galaxies, tracing our place in the universe.",
    "A pilot stranded in the desert meets a visitor from a tiny planet with questions about friendship and loss.",
    "Short stories about luck, risk and the personal experiences behind our financial decisions.",
    "A guide to finding the small choices that make a website easy or frustrating to navigate.",
    "As a galactic empire crumbles, a mathematician devises a plan to preserve human knowledge.",
    "A rigorous guide to designing algorithms, proving correctness and analyzing how running time grows.",
    "Dawkins examines evolution from the perspective of genes and asks how cooperation can emerge.",
    "Small, deliberate changes improve the structure of existing software while preserving its behavior.",
    "Woolf explores the space, time and financial independence a writer needs to create.",
    "A study of letterforms, spacing and the rhythm of the printed page.",
    "A reluctant traveler joins a band of dwarves on a journey to reclaim their mountain home.",
    "From linear algebra to neural architectures, this textbook builds a mathematical foundation for deep learning.",
    "Stranded on Mars, an astronaut uses botany, engineering and a stubborn sense of humor to stay alive.",
    "Carson follows pesticides through soil, water and food chains to reveal their effects on wildlife.",
    "Itten explores the way colors change one another through contrast, proportion and harmony.",
]
EDITIONS = {
    tuple(row.split("|")[:2]): (ORDER.index(index), NOTES[index - 1])
    for index, row in enumerate(BOOKS, 1)
}


def prepare(books, featured=False):
    for book in books:
        book["art"], book["note"] = EDITIONS.get(
            (book["title"], book["author"]), (None, "")
        )
    if featured:
        books.sort(key=lambda item: item["art"] if item["art"] is not None else -1)
    return books
