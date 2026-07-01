from app.models.message import MessageType
from app.parsers.whatsapp import WhatsAppParser

ANDROID_SAMPLE = """\
12/31/23, 9:15 PM - Messages and calls are end-to-end encrypted.
12/31/23, 9:15 PM - Alice: Happy new year eve!! 🎉🎉
12/31/23, 9:16 PM - Bob: same to you
did we ever fix the Goa trip dates
12/31/23, 9:17 PM - Alice: not yet, ask @Bob Smith
12/31/23, 9:18 PM - Bob: <Media omitted>
12/31/23, 9:19 PM - Alice: This message was deleted
12/31/23, 9:20 PM - Bob added Charlie
"""

IOS_SAMPLE = """\
[12/31/23, 9:15:03 PM] Alice: hey
[12/31/23, 9:16:47 PM] Bob: hi there
"""


def test_can_parse_android_format():
    parser = WhatsAppParser()
    assert parser.can_parse(ANDROID_SAMPLE)


def test_can_parse_ios_format():
    parser = WhatsAppParser()
    assert parser.can_parse(IOS_SAMPLE)


def test_participants_exclude_system():
    parsed = WhatsAppParser().parse(ANDROID_SAMPLE)
    assert set(parsed.participants) == {"Alice", "Bob"}


def test_multiline_message_merged():
    parsed = WhatsAppParser().parse(ANDROID_SAMPLE)
    bob_msgs = [m for m in parsed.messages if m.sender == "Bob" and m.message_type == MessageType.TEXT]
    assert any("Goa trip dates" in m.text for m in bob_msgs)
    merged = next(m for m in bob_msgs if "Goa trip dates" in m.text)
    assert "same to you" in merged.text


def test_media_detected():
    parsed = WhatsAppParser().parse(ANDROID_SAMPLE)
    media = [m for m in parsed.messages if m.message_type == MessageType.MEDIA]
    assert len(media) == 1
    assert media[0].is_media is True
    assert media[0].text == ""


def test_deleted_detected():
    parsed = WhatsAppParser().parse(ANDROID_SAMPLE)
    deleted = [m for m in parsed.messages if m.message_type == MessageType.DELETED]
    assert len(deleted) == 1
    assert deleted[0].is_deleted is True


def test_system_message_detected():
    parsed = WhatsAppParser().parse(ANDROID_SAMPLE)
    system_msgs = [m for m in parsed.messages if m.message_type == MessageType.SYSTEM]
    # encryption notice + "Bob added Charlie"
    assert len(system_msgs) == 2


def test_mentions_extracted():
    parsed = WhatsAppParser().parse(ANDROID_SAMPLE)
    ask_msg = next(m for m in parsed.messages if "ask @Bob Smith" in m.text)
    assert "Bob Smith" in ask_msg.mentions


def test_ios_format_timestamps_parsed():
    parsed = WhatsAppParser().parse(IOS_SAMPLE)
    assert len(parsed.messages) == 2
    assert parsed.messages[0].timestamp.hour == 21
    assert parsed.messages[0].timestamp.minute == 15
