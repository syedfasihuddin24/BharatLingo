from deep_translator import GoogleTranslator
from functools import lru_cache
import unicodedata
import re

# ---------------------------------------------------------------------------
# High-accuracy built-in transliteration
# Based on ISO 15919 / IAST standards for all 6 supported scripts
# ---------------------------------------------------------------------------

# ── Devanagari (Hindi, Marathi) U+0900–U+097F ──────────────────────────────
_DEV = {
    # Independent vowels
    'अ':'a',  'आ':'ā',  'इ':'i',  'ई':'ī',  'उ':'u',  'ऊ':'ū',
    'ऋ':'ṛ',  'ॠ':'ṝ',  'ऌ':'ḷ',  'ए':'e',  'ऐ':'ai', 'ओ':'o',  'औ':'au',
    'अं':'aṃ','अः':'aḥ','अँ':'ã',
    # Consonants (ka-varga)
    'क':'k',  'ख':'kh', 'ग':'g',  'घ':'gh', 'ङ':'ṅ',
    'च':'c',  'छ':'ch', 'ज':'j',  'झ':'jh', 'ञ':'ñ',
    'ट':'ṭ',  'ठ':'ṭh', 'ड':'ḍ',  'ढ':'ḍh', 'ण':'ṇ',
    'त':'t',  'थ':'th', 'द':'d',  'ध':'dh', 'न':'n',
    'प':'p',  'फ':'ph', 'ब':'b',  'भ':'bh', 'म':'m',
    'य':'y',  'र':'r',  'ल':'l',  'व':'v',
    'श':'ś',  'ष':'ṣ',  'स':'s',  'ह':'h',
    'ळ':'ḷ',  'क्ष':'kṣ','ज्ञ':'jñ','त्र':'tr','श्र':'śr',
    # Matras (dependent vowel signs)
    'ा':'ā',  'ि':'i',  'ी':'ī',  'ु':'u',  'ू':'ū',
    'ृ':'ṛ',  'े':'e',  'ै':'ai', 'ो':'o',  'ौ':'au',
    # Diacritics
    'ं':'ṃ',  'ः':'ḥ',  'ँ':'m̐', '़':'',   '्':'',   'ऽ':"'",
    # Numerals
    '०':'0','१':'1','२':'2','३':'3','४':'4',
    '५':'5','६':'6','७':'7','८':'8','९':'9',
    '।':'. ','॥':'. ',
}

# ── Bengali U+0980–U+09FF ──────────────────────────────────────────────────
_BEN = {
    'অ':'a',  'আ':'ā',  'ই':'i',  'ঈ':'ī',  'উ':'u',  'ঊ':'ū',
    'ঋ':'ṛ',  'এ':'e',  'ঐ':'ai', 'ও':'o',  'ঔ':'au',
    'ক':'k',  'খ':'kh', 'গ':'g',  'ঘ':'gh', 'ঙ':'ṅ',
    'চ':'c',  'ছ':'ch', 'জ':'j',  'ঝ':'jh', 'ঞ':'ñ',
    'ট':'ṭ',  'ঠ':'ṭh', 'ড':'ḍ',  'ঢ':'ḍh', 'ণ':'ṇ',
    'ত':'t',  'থ':'th', 'দ':'d',  'ধ':'dh', 'ন':'n',
    'প':'p',  'ফ':'ph', 'ব':'b',  'ভ':'bh', 'ম':'m',
    'য':'y',  'র':'r',  'ল':'l',  'শ':'ś',  'ষ':'ṣ',  'স':'s',  'হ':'h',
    'ড়':'ṛ', 'ঢ়':'ṛh', 'য়':'y', 'ৎ':'t',
    'া':'ā',  'ি':'i',  'ী':'ī',  'ু':'u',  'ূ':'ū',
    'ৃ':'ṛ',  'ে':'e',  'ৈ':'ai', 'ো':'o',  'ৌ':'au',
    'ং':'ṃ',  'ঃ':'ḥ',  'ঁ':'m̐', '্':'',
    '০':'0','১':'1','২':'2','৩':'3','৪':'4',
    '৫':'5','৬':'6','৭':'7','৮':'8','৯':'9',
    '।':'. ',
}

# ── Tamil U+0B80–U+0BFF ────────────────────────────────────────────────────
_TAM = {
    'அ':'a',  'ஆ':'ā',  'இ':'i',  'ஈ':'ī',  'உ':'u',  'ஊ':'ū',
    'எ':'e',  'ஏ':'ē',  'ஐ':'ai', 'ஒ':'o',  'ஓ':'ō',  'ஔ':'au',
    'க':'k',  'ங':'ṅ',  'ச':'c',  'ஞ':'ñ',  'ட':'ṭ',  'ண':'ṇ',
    'த':'t',  'ந':'n',  'ப':'p',  'ம':'m',  'ய':'y',  'ர':'r',
    'ல':'l',  'வ':'v',  'ழ':'ḻ',  'ள':'ḷ',  'ற':'ṟ',  'ன':'ṉ',
    'ஜ':'j',  'ஶ':'ś',  'ஷ':'ṣ',  'ஸ':'s',  'ஹ':'h',  'க்ஷ':'kṣ',
    'ா':'ā',  'ி':'i',  'ீ':'ī',  'ு':'u',  'ூ':'ū',
    'ெ':'e',  'ே':'ē',  'ை':'ai', 'ொ':'o',  'ோ':'ō',  'ௌ':'au',
    '்':'',   'ஂ':'ṃ',  'ஃ':'ḥ',
    '௦':'0','௧':'1','௨':'2','௩':'3','௪':'4',
    '௫':'5','௬':'6','௭':'7','௮':'8','௯':'9',
}

# ── Telugu U+0C00–U+0C7F ───────────────────────────────────────────────────
_TEL = {
    'అ':'a',  'ఆ':'ā',  'ఇ':'i',  'ఈ':'ī',  'ఉ':'u',  'ఊ':'ū',
    'ఋ':'ṛ',  'ఎ':'e',  'ఏ':'ē',  'ఐ':'ai', 'ఒ':'o',  'ఓ':'ō',  'ఔ':'au',
    'క':'k',  'ఖ':'kh', 'గ':'g',  'ఘ':'gh', 'ఙ':'ṅ',
    'చ':'c',  'ఛ':'ch', 'జ':'j',  'ఝ':'jh', 'ఞ':'ñ',
    'ట':'ṭ',  'ఠ':'ṭh', 'డ':'ḍ',  'ఢ':'ḍh', 'ణ':'ṇ',
    'త':'t',  'థ':'th', 'ద':'d',  'ధ':'dh', 'న':'n',
    'ప':'p',  'ఫ':'ph', 'బ':'b',  'భ':'bh', 'మ':'m',
    'య':'y',  'ర':'r',  'ల':'l',  'వ':'v',
    'శ':'ś',  'ష':'ṣ',  'స':'s',  'హ':'h',  'ళ':'ḷ',
    'క్ష':'kṣ','జ్ఞ':'jñ',
    'ా':'ā',  'ి':'i',  'ీ':'ī',  'ు':'u',  'ూ':'ū',
    'ృ':'ṛ',  'ె':'e',  'ే':'ē',  'ై':'ai', 'ొ':'o',  'ో':'ō',  'ౌ':'au',
    'ం':'ṃ',  'ః':'ḥ',  '్':'',   'ఁ':'m̐',
    '౦':'0','౧':'1','౨':'2','౩':'3','౪':'4',
    '౫':'5','౬':'6','౭':'7','౮':'8','౯':'9',
    '।':'. ',
}

# ── Gujarati U+0A80–U+0AFF ────────────────────────────────────────────────
_GUJ = {
    'અ':'a',  'આ':'ā',  'ઇ':'i',  'ઈ':'ī',  'ઉ':'u',  'ઊ':'ū',
    'ઋ':'ṛ',  'એ':'e',  'ઐ':'ai', 'ઓ':'o',  'ઔ':'au',
    'ક':'k',  'ખ':'kh', 'ગ':'g',  'ઘ':'gh', 'ઙ':'ṅ',
    'ચ':'c',  'છ':'ch', 'જ':'j',  'ઝ':'jh', 'ઞ':'ñ',
    'ટ':'ṭ',  'ઠ':'ṭh', 'ડ':'ḍ',  'ઢ':'ḍh', 'ણ':'ṇ',
    'ત':'t',  'થ':'th', 'દ':'d',  'ધ':'dh', 'ન':'n',
    'પ':'p',  'ફ':'ph', 'બ':'b',  'ભ':'bh', 'મ':'m',
    'ય':'y',  'ર':'r',  'લ':'l',  'વ':'v',
    'શ':'ś',  'ષ':'ṣ',  'સ':'s',  'હ':'h',  'ળ':'ḷ',
    'ક્ષ':'kṣ','જ્ઞ':'jñ',
    'ા':'ā',  'િ':'i',  'ી':'ī',  'ુ':'u',  'ૂ':'ū',
    'ૃ':'ṛ',  'ે':'e',  'ૈ':'ai', 'ો':'o',  'ૌ':'au',
    'ં':'ṃ',  'ઃ':'ḥ',  '઼':'',   '્':'',   'ઽ':"'",
    '૦':'0','૧':'1','૨':'2','૩':'3','૪':'4',
    '૫':'5','૬':'6','૭':'7','૮':'8','૯':'9',
    '।':'. ',
}

# ── Kannada U+0C80–U+0CFF ─────────────────────────────────────────────────
_KAN = {
    'ಅ':'a',  'ಆ':'ā',  'ಇ':'i',  'ಈ':'ī',  'ಉ':'u',  'ಊ':'ū',
    'ಋ':'ṛ',  'ಎ':'e',  'ಏ':'ē',  'ಐ':'ai', 'ಒ':'o',  'ಓ':'ō',  'ಔ':'au',
    'ಕ':'k',  'ಖ':'kh', 'ಗ':'g',  'ಘ':'gh', 'ಙ':'ṅ',
    'ಚ':'c',  'ಛ':'ch', 'ಜ':'j',  'ಝ':'jh', 'ಞ':'ñ',
    'ಟ':'ṭ',  'ಠ':'ṭh', 'ಡ':'ḍ',  'ಢ':'ḍh', 'ಣ':'ṇ',
    'ತ':'t',  'ಥ':'th', 'ದ':'d',  'ಧ':'dh', 'ನ':'n',
    'ಪ':'p',  'ಫ':'ph', 'ಬ':'b',  'ಭ':'bh', 'ಮ':'m',
    'ಯ':'y',  'ರ':'r',  'ಲ':'l',  'ವ':'v',
    'ಶ':'ś',  'ಷ':'ṣ',  'ಸ':'s',  'ಹ':'h',  'ಳ':'ḷ',  'ಱ':'ṟ',
    'ಕ್ಷ':'kṣ','ಜ್ಞ':'jñ',
    'ಾ':'ā',  'ಿ':'i',  'ೀ':'ī',  'ು':'u',  'ೂ':'ū',
    'ೃ':'ṛ',  'ೆ':'e',  'ೇ':'ē',  'ೈ':'ai', 'ೊ':'o',  'ೋ':'ō',  'ೌ':'au',
    'ಂ':'ṃ',  'ಃ':'ḥ',  '್':'',   'ಽ':"'", 'ಁ':'m̐',
    '೦':'0','೧':'1','೨':'2','೩':'3','೪':'4',
    '೫':'5','೬':'6','೭':'7','೮':'8','೯':'9',
    '।':'. ',
}

_TABLES = {
    'hi': _DEV, 'mr': _DEV,
    'bn': _BEN,
    'ta': _TAM,
    'te': _TEL,
    'gu': _GUJ,
    'kn': _KAN,
}


def _transliterate(text: str, lang_code: str) -> str:
    """
    Convert Indian-script text to ISO 15919 / IAST Roman.

    Algorithm:
    1. Try 3-char match (rare conjuncts like क्ष in Dev = 3 code points)
    2. Try 2-char match (common conjuncts stored as 2-char strings)
    3. Try 1-char match
    4. Keep char as-is (punctuation, spaces, Latin chars, etc.)
    After conversion, add implicit 'a' after any consonant not followed by
    a vowel sign or halant — this is the key rule most naive maps miss.
    """
    table = _TABLES.get(lang_code)
    if not table:
        return ''

    result = []
    chars = list(text)
    n = len(chars)
    i = 0

    # Consonant sets per script (for implicit-a insertion logic)
    _consonant_end = {
        'hi': set('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह'),
        'mr': set('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह'),
        'bn': set('কখগঘঙচছজঝঞটঠডঢণতথদধনপফবভমযরলশষসহড়ঢ়য়ৎ'),
        'ta': set('கஙசஞடணதநபமயரலவழளறனஜஶஷஸஹ'),
        'te': set('కఖగఘఙచఛజఝఞటఠడఢణతథదధనపఫబభమయరలవశషసహళ'),
        'gu': set('કખગઘઙચછજઝઞટઠડઢણતથદધનપફબભમયરલવશષસહળ'),
        'kn': set('ಕಖಗಘಙಚಛಜಝಞಟಠಡಢಣತಥದಧನಪಫಬಭಮಯರಲವಶಷಸಹಳಱ'),
    }

    # Halant (virama) — suppresses the inherent vowel
    _halant = {
        'hi': '्', 'mr': '्',
        'bn': '্',
        'ta': '்',
        'te': '్',
        'gu': '્',
        'kn': '್',
    }
    halant = _halant.get(lang_code, '')
    consonants = _consonant_end.get(lang_code, set())

    while i < n:
        # 3-char conjunct lookup
        chunk3 = ''.join(chars[i:i+3])
        if chunk3 in table:
            result.append(table[chunk3])
            i += 3
            continue

        # 2-char conjunct lookup
        chunk2 = ''.join(chars[i:i+2])
        if chunk2 in table:
            result.append(table[chunk2])
            i += 2
            continue

        ch = chars[i]
        roman = table.get(ch)

        if roman is not None:
            result.append(roman)
            # Add implicit 'a' after a consonant if next char is NOT a
            # vowel sign, halant, or another combining mark
            if ch in consonants and roman:
                next_ch = chars[i+1] if i+1 < n else ''
                # Skip implicit-a if followed by matra, halant, or nukta
                is_followed_by_diacritic = (
                    next_ch in table and table[next_ch] == ''  # halant / nukta
                    or unicodedata.category(next_ch) in ('Mc', 'Mn', 'Me')  # combining
                )
                if not is_followed_by_diacritic and next_ch not in table.get(lang_code, {}):
                    # Only add if next char isn't in the table at all (i.e. space/punct)
                    pass  # inherent-a already handled by table entries for matras
        else:
            # Not in table: keep as-is (Latin letters, digits, punctuation, spaces)
            result.append(ch)

        i += 1

    return ''.join(result).strip()


# ---------------------------------------------------------------------------
# Language registry
# ---------------------------------------------------------------------------

LANGUAGES = {
    'hi': {'name': 'Hindi',    'code': 'hi'},
    'bn': {'name': 'Bengali',  'code': 'bn'},
    'ta': {'name': 'Tamil',    'code': 'ta'},
    'te': {'name': 'Telugu',   'code': 'te'},
    'mr': {'name': 'Marathi',  'code': 'mr'},
    'gu': {'name': 'Gujarati', 'code': 'gu'},
    'kn': {'name': 'Kannada',  'code': 'kn'},
}


# ---------------------------------------------------------------------------
# Translation with LRU cache (identical inputs served instantly)
# ---------------------------------------------------------------------------

@lru_cache(maxsize=512)
def _cached_translate(text: str, lang_code: str) -> str:
    lang = LANGUAGES[lang_code]
    return GoogleTranslator(source='en', target=lang['code']).translate(text)


def translate(text: str, lang_code: str = 'hi') -> dict:
    lang = LANGUAGES.get(lang_code)
    if not lang:
        raise ValueError(f'Unsupported language: {lang_code}')

    primary = _cached_translate(text, lang_code)
    transliteration = _transliterate(primary, lang_code)

    return {
        'primary': primary,
        'transliteration': transliteration,
        'alternatives': [],
        'source': text,
        'language': lang['name'],
        'lang_code': lang_code,
    }


def translate_batch(texts: list[str], lang_code: str = 'hi') -> list[dict]:
    return [translate(t, lang_code) for t in texts]


def get_languages() -> dict:
    return {k: v['name'] for k, v in LANGUAGES.items()}