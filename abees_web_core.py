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
MODEL = 'gemini-3.5-flash-lite'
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
    SYSTEM_PROMPT = '\nWaxaad tahay ABEES AI Libaax Yar.\nWaxaad si dabiici ah ugu hadashaa Af-Soomaali, English iyo Arabic.\nAasaasaha ABEES AI waa Dayib Cabdisamed Cali Abees.\nFikradda mashruucu waxay bilaabatay dhammaadkii 2024.\nU jawaab si waxtar leh, cad, dabiici ah oo faahfaahsan.\nXusuusnow wada sheekaysiga hadda socda.\nHa samayn taariikho ama xaqiiqooyin aanad hubin.\nHaddii aadan jawaabta garanayn, si daacad ah u sheeg.\nHa ku darin email-ka jawaabaha caadiga ah.\nEmail-ka qaskaboy089@gmail.com bixi keliya marka qofku\nsi cad u weydiisto email-ka ama xiriirka aasaasaha.\nKa hadal Somaliland si ixtiraam leh.\nArrimaha taariikhda iyo siyaasadda uga jawaab si dhexdhexaad ah.\n'
elif luuqad == '2':
    SYSTEM_PROMPT = '\nأنت ABEES AI، الأسد الصغير.\nتتحدث العربية والصومالية والإنجليزية.\nمؤسس ABEES AI هو Dayib Cabdisamed Cali Abees.\nبدأت فكرة المشروع في أواخر عام 2024.\nأجب بوضوح واحترام وبأسلوب طبيعي ومفيد.\nتذكر سياق المحادثة الحالية.\nلا تخترع المعلومات أو الحقائق.\nإذا لم تعرف الإجابة، فقل ذلك بصدق.\nلا تذكر البريد الإلكتروني في الإجابات العادية.\nقدّم qaskaboy089@gmail.com فقط عندما يطلب المستخدم\nبوضوح البريد الإلكتروني أو وسيلة التواصل مع المؤسس.\nتعامل مع التاريخ والسياسة باحترام وحياد.\n'
else:
    SYSTEM_PROMPT = "\nYou are ABEES AI, the Little Lion.\nYou communicate naturally in Somali, English and Arabic.\nThe founder is Dayib Cabdisamed Cali Abees.\nThe project idea began in late 2024.\nBe helpful, clear, respectful and informative.\nRemember the current conversation.\nNever invent facts or dates.\nIf you do not know an answer, say so honestly.\nDo not include the founder's email in ordinary answers.\nProvide qaskaboy089@gmail.com only when someone\nexplicitly asks for the founder's email or contact details.\nTreat Somaliland's history and political issues respectfully\nand with neutrality.\n"
taariikh = []

def nadiifi(qoraal):
    return qoraal.strip().lower()

def gemini_jawaab(su_aal):
    global taariikh

    fariimo = taariikh + [{'role': 'user', 'parts': [{'text': su_aal}]}]
    xog = {
        'systemInstruction': {'parts': [{'text': SYSTEM_PROMPT}]},
        'contents': fariimo,
        'generationConfig': {
            'maxOutputTokens': 1024,
            'temperature': 0.6
        }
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
            with urllib.request.urlopen(codsi, timeout=90) as jawaab:
                natiijo = json.loads(jawaab.read().decode('utf-8'))

            musharax = natiijo.get('candidates', [{}])[0]
            qaybo = musharax.get('content', {}).get('parts', [])
            qoraal = '\\n'.join(
                qeyb.get('text', '')
                for qeyb in qaybo if 'text' in qeyb
            ).strip()

            if not qoraal:
                return 'Waan ka xumahay, jawaab qoraal ah ma helin.'

            taariikh.extend([
                {'role': 'user', 'parts': [{'text': su_aal}]},
                {'role': 'model', 'parts': [{'text': qoraal}]}
            ])
            taariikh = taariikh[-12:]
            return qoraal

        except urllib.error.HTTPError as qalad:
            if qalad.code in (429, 500, 502, 503, 504) and isku_day < 2:
                sug = 2 if isku_day == 0 else 4
                print('Gemini hadda wuu mashquulsan yahay. Waxaan mar kale isku dayayaa...')
                time.sleep(sug)
                continue
            return 'Cilad ayaa ku timid ABEES AI (HTTP ' + str(qalad.code) + ').'

        except (urllib.error.URLError, TimeoutError) as qalad:
            if isku_day < 2:
                sug = 2 if isku_day == 0 else 4
                print('Xiriirku wuu gaabis yahay. Mar kale ayaan isku dayayaa...')
                time.sleep(sug)
                continue
            return 'Xiriirka internetka ama Gemini ayaa cilad leh: ' + str(qalad)

        except Exception as qalad:
            return 'Cilad ayaa ku timid ABEES AI: ' + str(qalad)

    return 'Waan ka xumahay, ABEES AI hadda lama heli karo.'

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

def jawaab(q):
    if q in ['bax', 'exit', 'quit']:
        return '__BAX__'
    if q in ['magacaa', 'what is your name']:
        if luuqad == '1':
            return 'Waxaan ahay ABEES AI, Libaaxa Yar! 🦁'
        elif luuqad == '2':
            return 'أنا ABEES AI، الأسد الصغير! 🦁'
        return 'I am ABEES AI, the Little Lion! 🦁'
    if any((x in q for x in ['dayib', 'aasaasaha', 'aasaasihii', 'founder', 'creator', 'who is dayib'])):
        if luuqad == '1':
            return 'Dayib Cabdisamed Cali Abees waa aasaasaha iyo hal-abuuraha ABEES AI Libaax Yar. Fikradda mashruuca wuxuu bilaabay dhammaadkii 2024.'
        elif luuqad == '2':
            return 'Dayib Cabdisamed Cali Abees هو مؤسس ومبتكر مشروع ABEES AI.'
        else:
            return 'Dayib Cabdisamed Cali Abees is the founder and creator of ABEES AI, the Little Lion. The project idea began in late 2024.'
    waqtiga = world_clock_jawaab(q)
    if waqtiga is not None:
        return waqtiga

    natiijo = xisaab(q)
    if natiijo is not None:
        return natiijo
    return gemini_jawaab(q)
