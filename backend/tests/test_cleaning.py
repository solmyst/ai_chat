from app.cleaning.detectors import (
    analyze_message,
    has_laughter,
    is_greeting,
    is_question,
    is_sarcastic,
    profanity_count,
    sentiment_compound,
)
from app.cleaning.normalize import normalize_message_text


def test_is_question_trailing_mark():
    assert is_question("are we still on for tonight?")
    assert not is_question("we are still on for tonight")


def test_is_question_wh_word_no_mark():
    assert is_question("how are you doing today")


def test_is_greeting():
    assert is_greeting("Hey! what's up")
    assert is_greeting("good morning everyone")
    assert not is_greeting("I need to go now")


def test_has_laughter():
    assert has_laughter("hahaha that's hilarious")
    assert has_laughter("lmaooo")
    assert has_laughter("😂😂😂")
    assert not has_laughter("that's not funny at all")


def test_sarcasm_marker():
    assert is_sarcastic("yeah right, sure")
    assert not is_sarcastic("I genuinely appreciate that")


def test_profanity_count():
    assert profanity_count("what the hell is going on, damn") == 2
    assert profanity_count("have a nice day") == 0


def test_sentiment_direction():
    pos = sentiment_compound("I love this so much, amazing day!")
    neg = sentiment_compound("This is terrible, I hate it, worst day ever")
    assert pos > 0
    assert neg < 0


def test_analyze_message_bundles_signals():
    signals = analyze_message("why are you like this? hahaha")
    assert signals.is_question is True
    assert signals.has_laughter is True


def test_normalize_collapses_whitespace_and_extracts_urls():
    result = normalize_message_text("check   this   out\n\n\n\nhttps://example.com/path cool right?")
    assert "  " not in result.normalized
    assert result.urls == ["https://example.com/path"]
    assert result.word_count > 0


def test_normalize_extracts_emoji():
    result = normalize_message_text("great job 🎉🔥")
    assert "🎉" in result.emojis
    assert "🔥" in result.emojis


def test_normalize_empty_text():
    result = normalize_message_text("")
    assert result.normalized == ""
    assert result.urls == []
