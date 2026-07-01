import pytest

from app.ai.parse_manual import ManualResponseParseError, parse_manual_response


def test_parses_plain_json():
    result = parse_manual_response('{"overview": "hi", "count": 3}')
    assert result == {"overview": "hi", "count": 3}


def test_strips_json_code_fence():
    text = '```json\n{"overview": "hi"}\n```'
    result = parse_manual_response(text)
    assert result == {"overview": "hi"}


def test_strips_bare_code_fence():
    text = '```\n{"overview": "hi"}\n```'
    result = parse_manual_response(text)
    assert result == {"overview": "hi"}


def test_invalid_json_raises_clear_error():
    with pytest.raises(ManualResponseParseError, match="valid JSON"):
        parse_manual_response("this is not json at all")


def test_top_level_array_rejected():
    with pytest.raises(ManualResponseParseError, match="JSON object"):
        parse_manual_response("[1, 2, 3]")


def test_handles_leading_trailing_whitespace():
    result = parse_manual_response('   \n  {"a": 1}  \n  ')
    assert result == {"a": 1}
