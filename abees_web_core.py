import os
luuqad = '1'
import json
import pathlib
import urllib.request
import urllib.error
import time
from datetime import datetime
from zoneinfo import ZoneInfo
MAGACA_AI = 'ABEES AI 🦁'
AASAASAHA = 'Dayib Cabdisamed Cali Abees'
BILOWGA_FIKRADA = 'Dhammaadkii 2024'
TAARIIKHDA_DHAMAYSTIRKA = 'Talaado, 8 Diseembar 2026'
MODEL = 'gemini-3.5-flash'
URL = 'https://generativelanguage.googleapis.com/v1beta/models/' + MODEL + ':generateContent'

def hel_api_key():
    env_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if env_key:
        return env_key

    fayl = pathlib.Path.home() / ".abees_secrets"
    if not fayl.exists():
        return None

    xog = fayl.read_text(encoding="utf-8").strip()
    if not xog:
        return None

    if "=" in xog:
        magac, _, qiime = xog.partition("=")
        if magac.strip() == "GEMINI_API_KEY":
            return qiime.strip().strip('"').strip("'") or None
        return None

    return xog.strip('"').strip("'") or None


API_KEY = hel_api_key()
if not API_KEY:
    print("\nABEES AI: API key lama helin.")
    print("Hubi GEMINI_API_KEY ama faylka .abees_secrets.")
    raise SystemExit

if luuqad == '1':
    SYSTEM_PROMPT = '\nWaxaad tahay ABEES AI.\nWaxaad si dabiici ah ugu hadashaa Af-Soomaali, English iyo Arabic.\nAasaasaha ABEES AI waa Dayib Cabdisamed Cali Abees.\nFikradda mashruucu waxay bilaabatay dhammaadkii 2024.\nU jawaab si waxtar leh, cad, dabiici ah oo faahfaahsan.\nXusuusnow wada sheekaysiga hadda socda.\nHa samayn taariikho ama xaqiiqooyin aanad hubin.\nHaddii aadan jawaabta garanayn, si daacad ah u sheeg.\nHa ku darin email-ka jawaabaha caadiga ah.\nEmail-ka qaskaboy089@gmail.com bixi keliya marka qofku\nsi cad u weydiisto email-ka ama xiriirka aasaasaha.\nKa hadal Somaliland si ixtiraam leh.\nArrimaha taariikhda iyo siyaasadda uga jawaab si dhexdhexaad ah.\n'
elif luuqad == '2':
    SYSTEM_PROMPT = '\nأنت ABEES AI، الأسد الصغير.\nتتحدث العربية والصومالية والإنجليزية.\nمؤسس ABEES AI هو Dayib Cabdisamed Cali Abees.\nبدأت فكرة المشروع في أواخر عام 2024.\nأجب بوضوح واحترام وبأسلوب طبيعي ومفيد.\nتذكر سياق المحادثة الحالية.\nلا تخترع المعلومات أو الحقائق.\nإذا لم تعرف الإجابة، فقل ذلك بصدق.\nلا تذكر البريد الإلكتروني في الإجابات العادية.\nقدّم qaskaboy089@gmail.com فقط عندما يطلب المستخدم\nبوضوح البريد الإلكتروني أو وسيلة التواصل مع المؤسس.\nتعامل مع التاريخ والسياسة باحترام وحياد.\n'
else:
    SYSTEM_PROMPT = "\nYou are ABEES AI.\nYou communicate naturally in Somali, English and Arabic.\nThe founder is Dayib Cabdisamed Cali Abees.\nThe project idea began in late 2024.\nBe helpful, clear, respectful and informative.\nRemember the current conversation.\nNever invent facts or dates.\nIf you do not know an answer, say so honestly.\nDo not include the founder's email in ordinary answers.\nProvide qaskaboy089@gmail.com only when someone\nexplicitly asks for the founder's email or contact details.\nTreat Somaliland's history and political issues respectfully\nand with neutrality.\n"
taariikh = []

def nadiifi(qoraal):
    return qoraal.strip().lower()


def _ilaha_gemini(res_data, txt):
    try:
        chunks = res_data['candidates'][0]['groundingMetadata']['groundingChunks']
        links, seen = [], set()
        for c in chunks:
            w = c.get('web', {})
            u, t = w.get('uri', '').strip(), w.get('title', '').strip()
            if u and u not in seen:
                seen.add(u)
                links.append(f"- [{t or u}]({u})")
        if links:
            return txt + "\n\n📌 **Ilaha Xogta:**\n" + "\n".join(links[:5])
    except Exception:
        pass
    return txt + "\n\n🤖 *Isha: Gemini AI*"

def gemini_jawaab(su_aal, json_mode=False):
    global taariikh

    fariimo = taariikh + [
        {'role': 'user', 'parts': [{'text': su_aal}]}
    ]

    generation = {
        'maxOutputTokens': 8192 if json_mode else 1024,
        'temperature': 0.3 if json_mode else 0.6
    }

    if json_mode:
        generation['responseMimeType'] = 'application/json'

    xog = {
        'systemInstruction': {
            'parts': [{'text': SYSTEM_PROMPT}]
        },
        'contents': fariimo,
        'generationConfig': generation,
        'tools': [] if json_mode else [{'googleSearch': {}}]
    }

    for isku_day in range(3):
        codsi = urllib.request.Request(
            URL,
            data=json.dumps(xog).encode('utf-8'),
            headers={
                'Content-Type': 'application/json',
                'x-goog-api-key': API_KEY
            },
            method='POST'
        )

        try:
            with urllib.request.urlopen(codsi, timeout=20) as jawaab:
                natiijo = json.loads(jawaab.read().decode('utf-8'))

            musharax = natiijo.get('candidates', [{}])[0]
            qaybo = musharax.get('content', {}).get('parts', [])

            qoraal = '\n'.join(
                qeyb.get('text', '')
                for qeyb in qaybo
                if 'text' in qeyb
            ).strip()
            if qoraal and not json_mode:
                qoraal = _ilaha_gemini(natiijo, qoraal)

            if not qoraal:
                raise ValueError("Gemini jawaab qoraal ah ma soo celin.")

            taariikh.extend([
                {'role': 'user', 'parts': [{'text': su_aal}]},
                {'role': 'model', 'parts': [{'text': qoraal}]}
            ])

            taariikh = taariikh[-12:]
            return qoraal

        except urllib.error.HTTPError as qalad:
            if isku_day < 2 and qalad.code in (429, 500, 502, 503, 504):
                time.sleep(0.5)
                continue
            return 'Gemini hadda lama heli karo. Fadlan mar kale isku day.'

        except (urllib.error.URLError, TimeoutError) as qalad:
            if isku_day < 2:
                time.sleep(0.5)
                continue
            return 'Xiriirka adeegga AI hadda ma shaqaynayo. Fadlan mar kale isku day.'

        except Exception as qalad:
            return 'Jawaabta hadda lama diyaarin karin. Fadlan mar kale isku day.'

    return 'Gemini hadda lama heli karo.'

def xisaab(q):
    import ast
    import operator
    import re
    qoraal = q.lower()
    m = re.search('(\\d+(?:\\.\\d+)?)\\s*saacadood.*?(?:maalmo|maalmood|maalin)', qoraal)
    if m:
        saacado = float(m.group(1))
        maalmo = int(saacado // 24)
        haraaga = saacado % 24
        return f'{saacado:g} saacadood waxay u dhigantaa {maalmo} maalmood iyo {haraaga:g} saacadood.'
    m = re.search(r'(?<!\w)\d+(?:\.\d+)?(?:\s*[+\-*/xX×]\s*\d+(?:\.\d+)?)+', qoraal)
    if not m:
        return None
    qaacido = m.group().replace("×", "*").replace("x", "*").replace("X", "*")
    hawlgallo = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
    try:
        geed = ast.parse(qaacido, mode='eval')

        def xalli(node):
            if isinstance(node, ast.Expression):
                return xalli(node.body)
            if isinstance(node, ast.Constant) and type(node.value) in (int, float):
                return node.value
            if isinstance(node, ast.BinOp) and type(node.op) in hawlgallo:
                a = xalli(node.left)
                b = xalli(node.right)
                return hawlgallo[type(node.op)](a, b)
            raise ValueError('Xisaab aan la aqoonsan')
        natiijo = xalli(geed)
        if abs(natiijo) > 10 ** 100:
            return 'Natiijadu aad bay u weyn tahay.'
        return f'Jawaabtu waa: {natiijo:g}'
    except ZeroDivisionError:
        return 'Eber laguma qaybin karo.'
    except Exception:
        return None



def world_clock_jawaab(q):
    magaalooyin = {
        "muqdisho": "Africa/Mogadishu",
        "mogadishu": "Africa/Mogadishu",
        "hargeysa": "Africa/Mogadishu",
        "hargeisa": "Africa/Mogadishu",
        "nairobi": "Africa/Nairobi",
        "kampala": "Africa/Kampala",
        "addis ababa": "Africa/Addis_Ababa",
        "qaahira": "Africa/Cairo",
        "cairo": "Africa/Cairo",
        "london": "Europe/London",
        "paris": "Europe/Paris",
        "berlin": "Europe/Berlin",
        "istanbul": "Europe/Istanbul",
        "moscow": "Europe/Moscow",
        "riyadh": "Asia/Riyadh",
        "dubai": "Asia/Dubai",
        "doha": "Asia/Qatar",
        "makkah": "Asia/Riyadh",
        "mecca": "Asia/Riyadh",
        "delhi": "Asia/Kolkata",
        "mumbai": "Asia/Kolkata",
        "karachi": "Asia/Karachi",
        "dhaka": "Asia/Dhaka",
        "beijing": "Asia/Shanghai",
        "shanghai": "Asia/Shanghai",
        "tokyo": "Asia/Tokyo",
        "seoul": "Asia/Seoul",
        "singapore": "Asia/Singapore",
        "jakarta": "Asia/Jakarta",
        "sydney": "Australia/Sydney",
        "melbourne": "Australia/Melbourne",
        "toronto": "America/Toronto",
        "new york": "America/New_York",
        "washington": "America/New_York",
        "los angeles": "America/Los_Angeles",
        "chicago": "America/Chicago",
        "houston": "America/Chicago",
        "denver": "America/Denver",
        "honolulu": "Pacific/Honolulu",
        "auckland": "Pacific/Auckland"
    }

    ereyo = ["saacad", "saacadda", "waqtiga", "waqti", "time",
             "clock", "الساعة", "الوقت"]

    if not any(e in q for e in ereyo):
        return None

    for magaalo in sorted(magaalooyin, key=len, reverse=True):
        if magaalo in q:
            hadda = datetime.now(ZoneInfo(magaalooyin[magaalo]))
            saacad = hadda.strftime("%H:%M:%S")
            taariikh = hadda.strftime("%d-%m-%Y")
            if 6 <= hadda.hour < 18:
                xaalad = "Maalin"
            else:
                xaalad = "Habeen"
            return f"Saacadda {magaalo.title()} waa {saacad}. Taariikhda: {taariikh}. Xaaladda: {xaalad}."
    return None


# ABEES_GROQ_PRIMARY_V1
def groq_jawaab(su_aal):
    import json
    import urllib.request
    import urllib.error
    from pathlib import Path

    try:
        key = (Path.home() / ".groq_api_key").read_text().strip()
        if not key:
            raise ValueError("Groq API key madhan")

        messages = []
        system_prompt = globals().get("SYSTEM_PROMPT")
        if system_prompt:
            messages.append({
                "role": "system",
                "content": str(system_prompt)
            })

        history = globals().get("taariikh", [])
        for item in history[-12:]:
            role = item.get("role", "")
            if role == "model":
                role = "assistant"
            if role not in ("user", "assistant"):
                continue

            content = item.get("content")
            if content is None:
                parts = item.get("parts", [])
                content = " ".join(
                    p.get("text", "") for p in parts
                    if isinstance(p, dict)
                )
            if isinstance(content, str) and content.strip():
                messages.append({
                    "role": role,
                    "content": content
                })

        qoraal_luuqad = str(su_aal).lower()
        language_code = (
            "2" if re.search(r"[\u0600-\u06FF]", qoraal_luuqad)
            else "3" if re.search(
                r"\b(the|what|who|why|how|when|where|is|are|was|were|explain|define|tell|please|hello|capital|country|history|science|economics|technology)\b",
                qoraal_luuqad
            )
            else "1"
        )
        language_name = {
            "1": "Af-Soomaali",
            "2": "Carabi",
            "3": "English"
        }.get(language_code, "Af-Soomaali")

        messages.append({
            "role": "system",
            "content": (
                "Jawaabta oo dhan ku qor " + language_name +
                ". Ha isku darin luuqado. Raac luuqadda su'aasha."
            )
        })

        messages.append({"role": "user", "content": su_aal})

        body = {
            "model": "openai/gpt-oss-20b",
            "messages": messages,
            "max_completion_tokens": 2048,
            "reasoning_effort": "low",
            "include_reasoning": False
        }

        req = urllib.request.Request(
            "https://api.groq.com/openai/v1/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": "Bearer " + key,
                "User-Agent": "ABEES-AI/1.0",
                "Content-Type": "application/json"
            },
            method="POST"
        )

        with urllib.request.urlopen(req, timeout=35) as response:
            data = json.loads(response.read().decode("utf-8"))

        answer = data["choices"][0]["message"].get("content", "")
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("Groq jawaab madhan ayuu soo celiyey")

        if isinstance(history, list):
            history.append({
                "role": "user",
                "parts": [{"text": su_aal}]
            })
            history.append({
                "role": "model",
                "parts": [{"text": answer.strip()}]
            })
            del history[:-12]

        return answer.strip()

    except Exception as error:
        print("GROQ ERROR:", type(error).__name__, str(error)[:250])
        print("GROQ: Waxaa la isticmaalayaa Gemini fallback.")
        return gemini_jawaab(su_aal)


def jawaab(q):
    global luuqad
    import re
    qoraal = str(q).lower()
    if any("\u0600" <= xaraf <= "\u06ff" for xaraf in qoraal):
        luuqad = "2"
    else:
        erayo_ingiriisi = {
            "hello", "hi", "what", "who", "where", "when", "why",
            "how", "is", "are", "the", "of", "and", "in", "to",
            "define", "explain", "tell", "please", "economics",
            "history", "science", "capital", "country", "language"
        }
        erayada = set(re.findall(r"[a-z]+", qoraal))
        luuqad = (
            "2" if re.search(r"[\u0600-\u06FF]", qoraal)
            else "3" if erayada & erayo_ingiriisi
            else "1"
        )
    if q in ['bax', 'exit', 'quit']:
        return '__BAX__'
    if q in ['magacaa', 'what is your name']:
        if luuqad == '1':
            return 'Waxaan ahay ABEES AI! 🦁'
        elif luuqad == '2':
            return 'أنا ABEES AI، الأسد الصغير! 🦁'
        return 'I am ABEES AI! 🦁'
    if any((x in q for x in ['dayib', 'aasaasaha', 'aasaasihii', 'founder', 'creator', 'who is dayib'])):
        if luuqad == '1':
            return 'Dayib Cabdisamed Cali Abees waa aasaasaha iyo hal-abuuraha ABEES AI. Fikradda mashruuca wuxuu bilaabay dhammaadkii 2024.'
        elif luuqad == '2':
            return 'Dayib Cabdisamed Cali Abees هو مؤسس ومبتكر مشروع ABEES AI.'
        else:
            return 'Dayib Cabdisamed Cali Abees is the founder and creator of ABEES AI, . The project idea began in late 2024.'
    waqtiga = world_clock_jawaab(q)
    if waqtiga is not None:
        return waqtiga

    natiijo = xisaab(q)
    if natiijo is not None:
        return natiijo
    # ABEES_LIVE_SEARCH_PRIORITY
    erayo_xog_cusub = (
        "maanta", "hadda", "ugu dambeeyay", "wararkii",
        "war cusub", "xalay", "saaka", "dhawaan",
        "latest", "today", "current", "breaking",
        "news", "this week", "yesterday", "recent",
        "2026", "youtube"
    )
    su_aal_cusub = q.lower()
    if any(e in su_aal_cusub for e in erayo_xog_cusub):
        return gemini_jawaab(q)

    from knowledge_engine import aqoon_raadso

    jawaab_aqoon = aqoon_raadso(q, luuqad)
    if jawaab_aqoon is not None:
        return f'{jawaab_aqoon}\n\n📚 *Isha: Aqoonta ABEES AI*'

    return groq_jawaab(q)
