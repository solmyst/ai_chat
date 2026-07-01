"""
Keyword lexicon for topic tagging.

Deliberately lexicon/keyword-based, not ML or LLM — the architecture's
pipeline sends topic *summaries* to the AI provider in Phase 4, not raw
messages, so topic extraction has to happen locally and cheaply before that.
Expect false positives/negatives; this is a "what's this chat generally
about" signal, not a precise classifier. Extend these lists freely.
"""
from __future__ import annotations

TOPIC_KEYWORDS: dict[str, list[str]] = {
    "college": [
        "college", "university", "campus", "semester", "professor", "lecture",
        "assignment", "homework", "exam", "midterm", "finals", "viva", "gpa",
        "hostel", "roommate", "classmate", "syllabus", "internship", "thesis",
    ],
    "work": [
        "office", "boss", "manager", "meeting", "deadline", "project", "client",
        "colleague", "coworker", "promotion", "salary", "resignation", "resign",
        "interview", "job", "workload", "overtime", "appraisal", "standup",
        "sprint", "layoff", "notice period",
    ],
    "family": [
        "mom", "dad", "mother", "father", "parents", "sister", "brother",
        "grandma", "grandpa", "grandmother", "grandfather", "cousin", "uncle",
        "aunt", "family", "wedding", "in-laws", "kids", "children", "nephew", "niece",
    ],
    "food": [
        "lunch", "dinner", "breakfast", "restaurant", "recipe", "cooking",
        "pizza", "biryani", "coffee", "cafe", "food", "hungry", "starving",
        "order food", "swiggy", "zomato", "dessert", "snack", "foodie",
    ],
    "gaming": [
        "valorant", "fortnite", "minecraft", "ps5", "playstation", "xbox",
        "steam", "gaming", "gamer", "controller", "esports", "gta", "csgo",
        "league of legends", "among us", "multiplayer", "respawn", "level up",
    ],
    "movies": [
        "movie", "film", "netflix", "cinema", "theatre", "theater", "trailer",
        "actor", "actress", "director", "series", "episode", "season finale",
        "binge", "imdb", "oscars", "boxoffice",
    ],
    "relationships": [
        "boyfriend", "girlfriend", "crush", "dating", "breakup", "broke up",
        "single", "relationship", "proposal", "engaged", "engagement", "married",
        "marriage", "divorce", "ex", "heartbroken", "situationship",
    ],
    "travel": [
        "trip", "vacation", "flight", "itinerary", "hotel", "booking", "passport",
        "visa", "airport", "backpacking", "roadtrip", "road trip", "tickets booked",
        "layover", "checkin", "check-in", "sightseeing", "goa", "manali",
    ],
    "politics": [
        "election", "vote", "voting", "government", "politician", "policy",
        "parliament", "minister", "protest", "campaign", "democracy", "senate",
        "president", "prime minister",
    ],
    "shopping": [
        "shopping", "sale", "discount", "cart", "checkout", "amazon", "flipkart",
        "order placed", "delivery", "return policy", "coupon", "mall", "online shopping",
    ],
    "sports": [
        "cricket", "football", "soccer", "match", "tournament", "ipl", "fifa",
        "world cup", "score", "goal", "wicket", "olympics", "marathon", "gym",
        "workout", "tennis", "basketball",
    ],
    "finance": [
        "salary", "budget", "savings", "investment", "stocks", "mutual fund",
        "loan", "emi", "rent", "expenses", "tax", "bank", "credit card",
        "debit card", "crypto", "bitcoin",
    ],
    "memes": [
        "meme", "memes", "lmao", "lmaoo", "based", "cringe", "viral", "trending",
        "reels", "tiktok", "shitpost", "goated", "no cap", "rizz",
    ],
}
