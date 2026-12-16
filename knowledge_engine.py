import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_FILE = BASE_DIR / "knowledge_base" / "knowledge.json"

SYNONYMS = {
    "dhaqaale": ["dhaqaalaha", "economics", "economy", "finance", "business"],
    "dhaqaalaha": ["dhaqaale", "economics", "economy", "finance"],
    "economics": ["dhaqaalaha", "dhaqaale", "economy"],
    "beer": ["beeraha", "beerasho", "agriculture", "farming", "farming methods"],
    "beeraha": ["beer", "beerasho", "agriculture", "farming"],
    "agriculture": ["beeraha", "beer", "beerasho", "farming"],
    "caafimaad": ["caafimaadka", "health", "healthcare"],
    "taariikh": ["taariikhda", "history"],
    "saynis": ["sayniska", "science"],
}

def aqoon_raadso(su_aal, luuqad="1"):
    try:
        xog = json.loads(KNOWLEDGE_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None

    qoraal = str(su_aal or "").lower().strip()
    if not qoraal:
        return None

    erayo_joojin = {
        "what", "is", "the", "a", "an", "of", "in", "to", "for",
        "why", "how", "do", "does", "are", "some", "with", "and",
        "explain", "tell", "please", "about", "three", "sentences",
        "important", "waa", "maxay", "muxuu", "sidee", "iyo", "ah",
        "ma", "ayaa", "ku", "ka", "ee", "uu", "ay", "la",
        "نع", "يف", "نم", "يه", "وه", "ام", "ما", "هو", "هي",
        "من", "في", "على", "عن", "الى", "إلى"
    }

    def tokens(text):
        return set(re.findall(r"[\w\u0600-\u06FF]+", str(text).lower()))

    su_tokens = tokens(qoraal) - erayo_joojin
    if not su_tokens:
        return None

    # Erey kasta iyo ereyada la macnaha ah waxaa loo tixgeliyaa hal koox.
    kooxo = []
    for eray in su_tokens:
        la_mid = set(SYNONYMS.get(eray, []))
        kooxo.append({eray} | tokens(la_mid))

    natiijo = None
    dhibco_ugu_sarreeya = 0

    for qodob in xog.get("entries", []):
        if not isinstance(qodob, dict):
            continue

        keywords = qodob.get("keywords", [])
        if isinstance(keywords, str):
            keywords = [keywords]
        if not isinstance(keywords, list):
            keywords = []

        subject = str(qodob.get("subject", "")).lower().strip()
        topic = str(qodob.get("topic", "")).lower().strip()

        musharax_tokens = tokens(subject) | tokens(topic)

        for keyword in keywords:
            musharax_tokens.update(tokens(keyword))

        for field in ("question", "title"):
            musharax_tokens.update(tokens(qodob.get(field, "")))

        musharax_tokens -= erayo_joojin
        if not musharax_tokens:
            continue

        iswaafajin = sum(
            1 for koox in kooxo
            if koox.intersection(musharax_tokens)
        )

        coverage = iswaafajin / len(kooxo)

        # Isku-aaddin weedh buuxda oo ku saabsan mawduuca.
        weedho = [subject, topic] + [str(k).lower() for k in keywords]
        weedh_toos_ah = False
        for weedh in weedho:
            weedh_tokens = tokens(weedh) - erayo_joojin
            if len(weedh_tokens) >= 2:
                nadiif = " ".join(weedh.lower().split())
                if nadiif and nadiif in qoraal:
                    weedh_toos_ah = True
                    break

        dhibco = iswaafajin * 4
        if weedh_toos_ah:
            dhibco += 8

        # Jawaab aan si cad ula xiriirin su'aasha lama aqbalayo.
        sax = (
            (iswaafajin >= 3 and coverage >= 0.70)
            or (len(kooxo) == 1 and iswaafajin == 1)
        )

        if sax and dhibco > dhibco_ugu_sarreeya:
            natiijo = qodob
            dhibco_ugu_sarreeya = dhibco

    if natiijo is None:
        return None

    luuqado = {
        "1": "somali",
        "2": "arabic",
        "3": "english"
    }
    luuqad = luuqado.get(str(luuqad), "somali")
    jawaabo = natiijo.get("answers", {})

    if not isinstance(jawaabo, dict):
        return None

    jawaab = jawaabo.get(luuqad) or jawaabo.get("somali")
    return jawaab if isinstance(jawaab, str) and jawaab.strip() else None
