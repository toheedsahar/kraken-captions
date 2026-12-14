from romanizer import romanize, romanize_words

CASES = {
    "अगरेज": "agrej",
    "चलना": "chalna",
    "मुहमिल": "muhmil",
    "बनकर": "bankar",
    "पर": "par",
    "नहीं": "nahin",
    "है": "hai",
    "और": "aur",
    "जरूरी": "jaroori",
}


def test_known_words():
    for deva, roman in CASES.items():
        assert romanize(deva) == roman, (deva, romanize(deva), roman)


def test_english_and_punctuation_pass_through():
    assert romanize("test") == "test"
    assert romanize("OK ठीक है।") == "OK theek hai."


def test_timings_are_kept():
    out = romanize_words([{"word": "और", "start": 1.0, "end": 1.5}])
    assert out == [{"word": "aur", "start": 1.0, "end": 1.5}]
