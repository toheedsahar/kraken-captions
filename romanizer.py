"""Turn Devanagari words into Roman letters (Roman Urdu / Hinglish style).

Whisper and Deepgram write Hindi-mode speech with full vowels, so Hindi mode is the
route to Roman captions for Urdu and Hindi speech. Latin words (English) pass through.
The spelling is a simple draft style, not a fixed standard.
"""
import unicodedata

CONSONANTS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "ng",
    "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "ny",
    "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n",
    "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m",
    "य": "y", "र": "r", "ल": "l", "व": "w", "श": "sh",
    "ष": "sh", "स": "s", "ह": "h",
}
NUKTA = "़"
NUKTA_FORMS = {"ज": "z", "फ": "f", "क": "q", "ख": "kh", "ग": "gh", "ड": "r", "ढ": "rh"}
MATRAS = {
    "ा": "a", "ि": "i", "ी": "ee", "ु": "u", "ू": "oo",
    "ृ": "ri", "े": "e", "ै": "ai", "ो": "o", "ौ": "au",
    "ॉ": "o", "ॅ": "e",
}
INDEPENDENT = {
    "अ": "a", "आ": "a", "इ": "i", "ई": "ee", "उ": "u", "ऊ": "oo", "ऋ": "ri",
    "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "ऑ": "o",
}
HALANT = "्"
NASALS = {"ं", "ँ"}
DIGITS = {chr(0x0966 + i): str(i) for i in range(10)}


def _is_deva(ch: str) -> bool:
    return "ऀ" <= ch <= "ॿ"


def _romanize_run(run: str) -> str:
    """Romanize one run of Devanagari characters (one word)."""
    run = unicodedata.normalize("NFD", run)
    units = []  # each unit: [consonants, vowel] ; vowel None = no vowel yet
    pending = ""  # consonants waiting for a vowel (cluster)
    i = 0
    n = len(run)
    while i < n:
        ch = run[i]
        if ch in CONSONANTS:
            roman = CONSONANTS[ch]
            if i + 1 < n and run[i + 1] == NUKTA:
                roman = NUKTA_FORMS.get(ch, roman)
                i += 1
            pending += roman
            nxt = run[i + 1] if i + 1 < n else ""
            if nxt == HALANT:
                i += 1
            elif nxt in MATRAS:
                units.append([pending, MATRAS[nxt]])
                pending = ""
                i += 1
            else:
                units.append([pending, "a"])  # inherent a, may be dropped below
                units[-1].append(True)
                pending = ""
        elif ch in INDEPENDENT:
            units.append([pending, INDEPENDENT[ch]])
            pending = ""
        elif ch in NASALS:
            if units:
                units[-1][1] = (units[-1][1] or "") + "\x00"
        elif ch in DIGITS:
            units.append([pending + DIGITS[ch], ""])
            pending = ""
        elif ch in ("।", "॥"):
            units.append(["", "."])
        i += 1
    if pending:
        units.append([pending, ""])

    # drop the inherent "a" at the end, and in the middle between two vowels
    for k, unit in enumerate(units):
        if len(unit) < 3 or len(units) == 1:
            continue
        is_last = k == len(units) - 1
        if is_last:
            unit[1] = ""
            continue
        prev_has_vowel = k > 0 and units[k - 1][1] != ""
        nxt = units[k + 1]
        next_is_dropped_end = len(nxt) == 3 and k + 1 == len(units) - 1
        next_has_vowel = nxt[1] != "" and not next_is_dropped_end
        if k > 0 and prev_has_vowel and next_has_vowel:
            unit[1] = ""

    out = []
    for k, unit in enumerate(units):
        cons, vowel = unit[0], unit[1]
        nasal = "\x00" in vowel
        vowel = vowel.replace("\x00", "")
        if vowel == "ee" and k == len(units) - 1:
            vowel = "i"
        out.append(cons + vowel + ("n" if nasal else ""))
    return "".join(out)


def romanize(text: str) -> str:
    """Romanize the Devanagari parts of text. Everything else stays as it is."""
    result = []
    run = ""
    for ch in text:
        if _is_deva(ch):
            run += ch
        else:
            if run:
                result.append(_romanize_run(run))
                run = ""
            result.append(ch)
    if run:
        result.append(_romanize_run(run))
    return "".join(result)


def romanize_words(words: list) -> list:
    """Romanize a list of {"word", "start", "end"} items. Timings are kept."""
    return [{**w, "word": romanize(w.get("word", ""))} for w in words]
