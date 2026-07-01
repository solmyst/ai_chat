"""
Keyword lexicon for milestone/timeline detection. Same philosophy as
app/topics/lexicon.py: cheap, local, keyword-based — a candidate list for
the user to skim, not an authoritative life-events extractor.
"""
from __future__ import annotations

MILESTONE_KEYWORDS: dict[str, list[str]] = {
    "birthday": [
        "happy birthday", "hbd", "birthday", "bday", "many happy returns",
    ],
    "exam": [
        "exam", "midterm", "finals", "viva", "board exam", "results are out",
        "result is out", "entrance exam",
    ],
    "placement": [
        "placement", "offer letter", "got the job", "got selected", "internship offer",
        "package", "got placed", "job offer", "new job",
    ],
    "festival": [
        "diwali", "holi", "christmas", "eid", "navratri", "durga puja", "raksha bandhan",
        "new year", "thanksgiving", "hanukkah", "ganesh chaturthi", "onam", "pongal",
    ],
    "trip_vacation": [
        "trip to", "vacation", "flight booked", "tickets booked", "road trip",
        "roadtrip", "backpacking", "itinerary", "we're going to", "off to",
    ],
    "achievement": [
        "got promoted", "promotion", "passed the exam", "cleared the exam", "i got selected",
        "won the", "achievement", "proud of", "graduated", "graduation",
    ],
    "breakup": [
        "broke up", "breakup", "break up with", "we broke up", "single now", "it's over between",
    ],
}
