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

    qoraal = str(su_aal).lower()
    erayo = set(re.findall(r"[\w\u0600-\u06FF]+", qoraal))

    raadinta = set(erayo)

    for eray in list(erayo):
        raadinta.update(SYNONYMS.get(eray, []))

    natiijo = None
    dhibco_ugu_sarreeya = 0

    for qodob in xog.get("entries", []):
        keywords = qodob.get("keywords", [])
        subject = str(qodob.get("subject", ""))
        topic = str(qodob.get("topic", ""))

        dhibco = 0

        for keyword in keywords:
            keyword = str(keyword).lower().strip()
            if not keyword:
                continue

            if keyword in qoraal:
                dhibco += 3
            elif keyword in raadinta:
                dhibco += 2
            else:
                qaybo = set(re.findall(r"[\w\u0600-\u06FF]+", keyword))
                if qaybo.intersection(raadinta):
                    dhibco += 1

        for magac in [subject, topic]:
            magac = magac.lower().strip()
            if magac and magac in qoraal:
                dhibco += 10
            else:
                qaybo = set(re.findall(r"[\w\u0600-\u06FF]+", magac))
                if qaybo.intersection(raadinta):
                    dhibco += 5

        if dhibco > dhibco_ugu_sarreeya:
            dhibco_ugu_sarreeya = dhibco
            natiijo = qodob

    if natiijo is None or dhibco_ugu_sarreeya < 2:
        return None

    luqado = {
        "1": "somali",
        "2": "arabic",
        "3": "english"
    }

    luqad = luqado.get(str(luuqad), "somali")
    jawaabo = natiijo.get("answers", {})

    return jawaabo.get(luqad) or jawaabo.get("somali")
