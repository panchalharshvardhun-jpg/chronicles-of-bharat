"""Indian-English voice: Kokoro Hindi voices + pronunciation dictionary for Indian words."""
import re, numpy as np

# Indian pronunciations (Kokoro IPA symbol set)
LEX = {
 "muziris": "muːzˈiːɹɪs", "berenike": "bˌɛɹənˈaɪki", "sesterces": "sˈɛstəɹsˌiz",
 "bharat": "bʰˈɑːɾət", "sanskrit": "sˈənskɾɪt", "ayurveda": "ˌɑːjʊɾʋˈeːdə", "ayurvedic": "ˌɑːjʊɾʋˈeːdɪk",
 "aryabhata": "ˈɑːɾjəbʰəʈə", "aryabhatiya": "ˌɑːɾjəbʰəʈˈiːjə", "brahmagupta": "bɾˈəhməɡʊptə",
 "bakhshali": "bəkʃˈɑːliː", "sushruta": "sˈʊʃɾʊtə", "samhita": "sˈəmhɪtɑː", "nalanda": "nɑːlˈəndɑː",
 "gupta": "ɡˈʊptə", "xuanzang": "ɕwˈɛndzɑŋ", "bihar": "bɪhˈɑːɾ", "chola": "tʃˈoːlə", "cholas": "tʃˈoːləz",
 "rajendra": "ɾɑːdʒˈeːndɾə", "srivijaya": "ʃɾiːʋˈɪdʒəjə", "brihadeeswara": "bɾɪhədˈiːʃʋəɾə",
 "thanjavur": "tˈəndʒɑːʋuːɾ", "moksha": "mˈoːkʃə", "patam": "pˈəʈəm", "gyan": "ɡjˈɑːn", "chaupar": "tʃˈaʊpəɾ",
 "karma": "kˈəɾmə", "mohenjo-daro": "moːhˈeːndʒoː dˈɑːɾoː", "harappa": "həɾˈəppɑː", "lothal": "lˈoːtʰəl",
 "dholavira": "dʰoːlɑːʋˈiːɾɑː", "gujarat": "ɡʊdʒəɾˈɑːt", "wootz": "wˈuːts", "pune": "pˈuːɳeː",
 "mahatma": "məhˈɑːtmɑː", "gandhi": "ɡˈɑːndʰiː", "ahmedabad": "ˈəhmədɑːbɑːd", "dandi": "dˈɑːɳɖiː",
 "jawaharlal": "dʒəʋˈɑːhəɾlɑːl", "nehru": "nˈeːhɾuː", "mukti": "mˈʊktiː", "bahini": "bˈɑːhɪniː",
 "vijay": "ʋˈɪdʒəj", "diwas": "dɪʋˈɑːs", "dhaka": "dʰˈɑːkɑː", "vikram": "ʋˈɪkɾəm", "pragyan": "pɾˈəɡjɑːn",
 "aditya-l1": "ˈɑːdɪtjə ˈɛl wˈən", "patanjali": "pətˈəndʒəliː", "yoga": "jˈoːɡə", "sutras": "sˈuːtɾəz",
 "swami": "swˈɑːmiː", "vivekananda": "ʋɪʋˈeːkɑːnəndə", "chakra": "tʃˈəkɾə", "veda": "ʋˈeːdə", "vedas": "ʋˈeːdəz",
 "mangalyaan": "mˈəŋɡəljɑːn", "sriharikota": "ʃɾiːhəɾɪkˈoːʈɑː", "chandra": "tʃˈəndɾə", "chandragupta": "tʃˈəndɾəɡʊptə",
 "qutb": "kˈʊtʊb", "mehrauli": "mˈɛhɾɔːliː", "balasubramaniam": "bɑːləsʊbɾəmˈəɳɪjəm", "kanpur": "kˈɑːnpʊɾ",
 "kailasa": "kɛːlˈɑːsə", "ellora": "eːlˈoːɾɑː", "rashtrakuta": "ɾɑːʃʈɾəkˈuːʈə", "krishna": "kɾˈɪʃɳə", "shiva": "ʃˈɪʋə",
 "maharashtra": "məhɑːɾˈɑːʃʈɾə", "crore": "kɾˈoːɾ", "minar": "miːnˈɑːɾ",
 "ashoka": "əʃˈoːkə", "kalinga": "kəlˈɪŋɡə", "odisha": "oːɖˈiːʃɑː", "pataliputra": "pɑːʈəlɪpˈʊtɾə", "dhamma": "dʰˈəmmə",
 "maurya": "mˈaʊɾjə", "raman": "ɾˈɑːmən", "calcutta": "kəlkˈəttɑː", "kurien": "kˈʊɾjən", "verghese": "ʋˈəɾɡiːs",
 "anand": "ˈɑːnənd", "amul": "ˈəmʊl", "cartosat": "kˈɑːɾtoːsɛt", "saragarhi": "sɑːɾɑːɡˈəɾhiː", "samana": "sˈəmɑːnɑː",
 "havildar": "həʋˈɪldɑːɾ", "ishar": "ˈiːʃəɾ", "singh": "sˈɪŋɡʰ", "sikh": "sˈɪkʰ", "sikhs": "sˈɪkʰs", "afridi": "əfɾˈiːdiː",
 "orakzai": "oːɾəkzˈɛː", "gurmukh": "ɡˈʊɾmʊkʰ", "chaturanga": "tʃətʊɾˈəŋɡə", "ashtapada": "əʃʈˈɑːpədə", "shatranj": "ʃətɾˈəndʒ",
 "sardar": "səɾdˈɑːɾ", "vallabhbhai": "ʋəllˈəbʰbʰɑːiː", "patel": "pəʈˈeːl", "menon": "mˈeːnən", "junagadh": "dʒuːnɑːɡˈəɽʰ",
 "kashmir": "kˈəʃmiːɾ", "hyderabad": "hˈɛːdəɾɑːbɑːd", "gujarat": "ɡʊdʒəɾˈɑːt",
 "jantar": "dʒˈəntəɾ", "mantar": "mˈəntəɾ", "sawai": "səʋˈɑːiː", "jai": "dʒˈɛː", "jaipur": "dʒˈɛːpʊɾ", "yantra": "jˈəntɾə",
 "samrat": "sˈəmɾɑːʈ", "ujjain": "ˈʊddʒɛːn", "mathura": "mˈətʰʊɾɑː", "varanasi": "ʋɑːɾˈɑːɳəsiː", "hampi": "hˈəmpiː",
 "vijayanagara": "ʋɪdʒəjənˈəɡəɾə", "harihara": "həɾɪhˈəɾə", "bukka": "bˈʊkkə", "sangama": "sˈəŋɡəmə", "krishnadeva": "kɾɪʃɳədˈeːʋə",
 "raya": "ɾˈɑːjə", "talikota": "tɑːlɪkˈoːʈə", "tungabhadra": "tʊŋɡəbʰˈədɾɑː", "karnataka": "kəɾnˈɑːʈəkə", "sukumar": "sʊkʊmˈɑːɾ",
 "chini": "tʃˈiːniː", "himachal": "hɪmˈɑːtʃəl", "pradesh": "pɾədˈeːʃ", "narasimha": "nəɾəsˈɪmhɑː", "rao": "ɾˈɑːʋ",
 "manmohan": "mənmˈoːhən", "aditya": "ˈɑːdɪtjə", "panchatantra": "pəntʃətˈəntɾə", "vishnusharman": "ʋɪʃɳʊʃˈəɾmən", "vishnu": "ʋˈɪʃɳuː",
 "kalila": "kəlˈiːlə", "dimna": "dˈɪmnə", "ramanujan": "ɾɑːmˈɑːnʊdʒən", "srinivasa": "ʃɾiːnɪʋˈɑːsə", "erode": "iːɾˈoːɖ",
 "kumbakonam": "kʊmbəkˈoːɳəm", "madras": "məɖɾˈɑːs", "bidpai": "bˈɪdpɛː", "raj": "ɾˈɑːdʒ", "burzoe": "bˈʊɾzoːeː", "muqaffa": "mʊkˈəffɑː",
 "madhava": "mˈɑːdʰəʋə", "sangamagrama": "səŋɡəmˈɑːɡɾɑːmə", "kerala": "kˈeːɾəɭə", "yuktibhasha": "jʊktɪbʰˈɑːʃɑː",
 "jyeshthadeva": "dʒjeːʃʈʰədˈeːʋə", "konark": "koːɳˈɑːɾk", "surya": "sˈuːɾjə", "ganga": "ɡˈəŋɡɑː", "aadhaar": "ˈɑːdʰɑːɾ",
 "nandurbar": "nəndʊɾbˈɑːɾ", "tembhli": "tˈeːmbʰliː", "sonia": "sˈoːnɪjɑː", "thumba": "tʊmbˈɑː", "sarabhai": "sɑːɾɑːbʰˈɑːiː",
 "ajanta": "ədʒˈəntɑː", "padmapani": "pədmɑːpˈɑːɳiː", "harishena": "həɾɪʃˈeːɳə", "vakataka": "ʋɑːkˈɑːʈəkə", "waghur": "ʋˈɑːɡʰʊɾ",
 "jagadish": "dʒəɡədˈiːʃ", "bose": "bˈoːs", "mymensingh": "məjmənsˈɪŋɡʰ", "kolkata": "koːlkˈɑːtɑː", "gowalia": "ɡoːʋˈɑːlɪjɑː",
 "maidan": "mɛːdˈɑːn", "abdul": "əbdˈʊl", "kalam": "kəlˈɑːm", "karo": "kˈəɾoː", "maro": "mˈəɾoː", "kranti": "kɾˈɑːntiː", "mumbai": "mʊmbˈɛː", "bombay": "bɔmbˈeː",
 "banga": "bˈəŋɡɑː", "lyallpur": "lˈɑːjəlpʊɾ", "rajguru": "ɾˈɑːdʒɡʊɾuː", "sukhdev": "sˈʊkʰdeːʋ", "batukeshwar": "bəʈʊkˈeːʃʋəɾ",
 "dutt": "dˈətt", "lahore": "lɑːhˈɔːɾ", "lala": "lˈɑːlɑː", "lajpat": "lˈɑːdʒpət", "rai": "ɾˈɑːj", "lathi": "lˈɑːʈʰiː", "shaheed": "ʃəhˈiːd",
 "sindhudurg": "sˈɪndʰʊdʊɾɡ", "malvan": "mˈɑːlʋəɳ", "shivaji": "ʃɪʋˈɑːdʒiː", "maharaj": "məhɑːɾˈɑːdʒ", "kurte": "kˈʊɾʈeː",
 "konkan": "kˈoːŋkəɳ", "janjira": "dʒəndʒˈiːɾɑː", "siddis": "sˈɪddiːz", "maratha": "məɾˈɑːʈʰɑː",
 "golconda": "ɡoːlkˈoːɳɖɑː", "kollur": "kˈoːlluːɾ", "koh-i-noor": "kˌoːhɪnˈuːɾ", "tavernier": "tɑːʋɛɾnjˈeː",
 "khanda": "kʰˈəɳɖə", "qand": "kˈənd", "qandi": "kˈəndiː", "sharkara": "ʃˈəɾkəɾɑː", "shakar": "ʃˈəkkəɾ",
 "kumbh": "kˈʊmbʰ", "mela": "mˈeːlɑː", "maha": "məhˈɑː", "prayagraj": "pɾəjˈɑːɡɾɑːdʒ", "haridwar": "həɾˈɪdʋɑːɾ", "nashik": "nˈɑːʃɪk",
 "yamuna": "jˈəmʊnɑː", "saraswati": "səɾˈəsʋətiː", "shipra": "ʃˈɪpɾɑː", "godavari": "ɡoːdˈɑːʋəɾiː",
 "dabbawala": "dˈəbbɑːʋɑːlɑː", "dabbawalas": "dˈəbbɑːʋɑːlɑːz", "mahadeo": "məhɑːdˈeːoː", "havaji": "həʋˈɑːdʒiː", "bachche": "bˈəttʃeː",
 "lakh": "lˈɑːkʰ", "rohini": "ɾˈoːhɪɳiː",
 "pingala": "pˈɪŋɡələ", "virahanka": "ʋɪɾəhˈɑːŋkə", "hemachandra": "heːmətʃˈəndɾə", "laghu": "lˈəɡʰʊ", "guru": "ɡˈʊɾuː",
 "nipat": "nɪpˈɑːt", "nirghat": "nɪɾɡʰˈɑːt", "veer": "ʋˈiːɾ", "babru": "bˈəbɾuː", "bhan": "bʰˈɑːn", "yadav": "jˈɑːdəʋ", "khaibar": "kʰˈɛːbəɾ",
 "muhafiz": "mʊhˈɑːfɪz", "karachi": "kəɾˈɑːtʃiː", "ambedkar": "əmbˈeːɖkəɾ", "prem": "pɾˈeːm", "behari": "bɪhˈɑːɾiː", "narain": "nɑːɾˈɑːjəɳ",
 "raizada": "ɾɑːjzˈɑːdɑː", "shantiniketan": "ʃɑːntɪnɪkˈeːtən", "nandalal": "nəndəlˈɑːl", "delhi": "dˈɪlliː",
 "rajaraja": "ɾɑːdʒəɾˈɑːdʒə", "bharatanatyam": "bʰəɾətənˈɑːʈjəm", "tamil": "tˈəmɪɭ", "nadu": "nˈɑːɖuː",
 "bori": "bˈoːɾiː", "thane": "ʈʰˈɑːɳeː", "sahib": "sˈɑːhɪb", "sindh": "sˈɪndʰ", "sultan": "sʊltˈɑːn",
 "matar": "mˈɑːtəɾ", "bhratar": "bʰɾˈɑːtəɾ", "homi": "hˈoːmiː", "bhabha": "bʰˈɑːbʰɑː", "apsara": "ˈəpsəɾɑː", "trombay": "ʈɾˈɔmbeː", "tata": "ʈˈɑːʈɑː",
 "bhaskara": "bʰˈɑːskəɾə", "lilavati": "liːlˈɑːʋətiː", "siddhanta": "sɪddʰˈɑːntə", "shiromani": "ʃɪɾˈoːməɳiː",
 "swaminathan": "swɑːmiːnˈɑːtʰən", "punjab": "pəndʒˈɑːb", "mumtaz": "mʊmtˈɑːz", "mahal": "məhˈəl", "shah": "ʃˈɑːh",
 "jahan": "dʒəhˈɑːn", "agra": "ˈɑːɡɾɑː", "makrana": "məkɾˈɑːnɑː", "rajasthan": "ɾɑːdʒəstʰˈɑːn", "kohima": "kˈoːhɪmɑː",
 "imphal": "ˈɪmpʰɑːl",
 "chanakya": "tʃɑːɳˈəkjə", "kautilya": "kaʊʈˈɪljə", "arthashastra": "əɾtʰəʃˈɑːstɾə", "nanda": "nˈəndə", "magadha": "mˈəɡədʰə",
 "patna": "pˈəʈnɑː", "jhansi": "dʒʰˈɑːnsiː", "lakshmibai": "lˈəkʃmiːbɑːiː", "manikarnika": "məɳɪkˈəɾɳɪkɑː", "gangadhar": "ɡˈəŋɡɑːdʰəɾ",
 "damodar": "dˈɑːmoːdəɾ", "kalpi": "kˈɑːlpiː", "gwalior": "ɡʋˈɑːlɪjəɾ", "tatya": "tˈɑːtjɑː", "tope": "tˈoːpeː", "rani": "ɾˈɑːniː",
 "mehrgarh": "mˈeːhəɾɡəɽ", "kozhikode": "koːɻɪkˈoːɖ", "calicut": "kˈælɪkət",
 "netaji": "neːtˈɑːdʒiː", "subhas": "sʊbʰˈɑːʃ", "abid": "ˈɑːbɪd", "hasan": "hˈəsən", "azad": "ɑːzˈɑːd", "hind": "hˈɪnd",
 "sabang": "sˈɑːbɑŋ", "cuttack": "kˈəʈʈək", "chalo": "tʃˈəloː", "dilli": "dˈɪlliː", "kiel": "kˈiːl",
 "khudadad": "kʰʊdɑːdˈɑːd", "khan": "kʰˈɑːn", "hollebeke": "hˈɔləbeːkə", "chhint": "tʃʰˈiːɳʈ",
 "kargil": "kˈəɾɡɪl", "safed": "səfˈeːd", "sagar": "sˈɑːɡəɾ", "tololing": "toːloːlˈɪŋ", "batra": "bˈətɾɑː", "yeh": "jˈeː", "dil": "dˈɪl",
 "maange": "mˈɑːŋɡeː", "param": "pˈəɾəm", "vir": "ʋˈiːɾ", "leh": "lˈeː", "ladakh": "lədˈɑːkʰ", "dras": "dɾˈɑːs",
 "shilabhadra": "ʃiːləbʰˈədɾə", "harsha": "hˈəɾʃə", "kanauj": "kənˈɔːdʒ", "gandhara": "ɡɑːndʰˈɑːɾə", "bamiyan": "bɑːmiːjˈɑːn",
 "malindi": "məlˈɪndiː", "zamorin": "zˈæmɔːɹɪn", "malabar": "mˈæləbɑːɹ", "vasco": "vˈæskoʊ", "gama": "ɡˈɑːmə",
}
# English phonemes -> Indian English (tapped r, v/w merger, dental th, monophthong o/e)
def indianise(ph):
    for a, b in [("ɚɹ", "əɾ"), ("ɹɹ", "ɹ"), ("ɚ", "əɾ"), ("ɝ", "əɾ"), ("ɜː", "əɾ"), ("oʊ", "oː"), ("eɪ", "eː"), ("ɹ", "ɾ"), ("θ", "t"), ("ð", "d"),
                 ("ɐ", "ə"), ("æ", "ɛ"), ("ɑː", "ɑː"), ("w", "ʋ"), ("ɾʋ", "ɾʋ")]:
        ph = ph.replace(a, b)
    return ph

WORD = re.compile(r"[A-Za-z][A-Za-z0-9'\-]*")
def to_phonemes(tok, text, accent=True):
    out = []; pos = 0; buf = ""
    def flush():
        nonlocal buf
        if buf.strip():
            p = tok.phonemize(buf, "en-us"); out.append(indianise(p) if accent else p)
        elif buf: out.append(" ")
        buf = ""
    for m in WORD.finditer(text):
        w = m.group(0); key = w.lower().rstrip("'")
        if key in LEX:
            buf += text[pos:m.start()]; flush(); out.append(" " + LEX[key] + " "); pos = m.end()
    buf += text[pos:]; flush()
    s = "".join(out)
    s = re.sub(r"\s+([,.;:!?])", r"\1", s); s = re.sub(r"\s{2,}", " ", s).strip()
    return s

VOICES = {  # id: (description, recipe, accent, speed)
 "v01": ("Indian male, warm (Omega)", {"hm_omega": 1.0}, True, 1.0),
 "v02": ("Indian male, clear (Psi)", {"hm_psi": 1.0}, True, 1.0),
 "v03": ("Indian female, bright (Alpha)", {"hf_alpha": 1.0}, True, 1.0),
 "v04": ("Indian female, calm (Beta)", {"hf_beta": 1.0}, True, 1.0),
 "v05": ("Indian male, deep storyteller (Omega + Fenrir)", {"hm_omega": 0.7, "am_fenrir": 0.3}, True, 0.97),
 "v06": ("Indian male, rich (Psi + Omega)", {"hm_psi": 0.6, "hm_omega": 0.4}, True, 1.0),
 "v07": ("Indian male, documentary (Omega + George)", {"hm_omega": 0.6, "bm_george": 0.4}, True, 0.97),
 "v08": ("Indian male, light accent (Omega)", {"hm_omega": 1.0}, False, 1.0),
 "v09": ("Indian female, soft (Alpha + Beta)", {"hf_alpha": 0.5, "hf_beta": 0.5}, True, 0.98),
 "v10": ("Fenrir with Indian pronunciation", {"am_fenrir": 1.0}, True, 1.0),
}

def style(k, recipe):
    return sum(k.get_voice_style(n) * w for n, w in recipe.items()).astype(np.float32)

def speak(k, text, vid):
    desc, recipe, accent, speed = VOICES[vid]
    ph = to_phonemes(k.tokenizer, text, accent)
    a, sr = k.create(ph, voice=style(k, recipe), speed=speed, is_phonemes=True)
    return a, sr, ph
