# Chronicles of Bharat — batch 5 (run 2026-12-10)
# Text syntax: {display|spoken} shows the left part in captions and speaks the right part.
# Sources (checked 2026-12-10):
#  b05_madhava: MacTutor "Madhava" (1350-1425, near Cochin; pi/4 = 1 - 1/3 + 1/5 - ...; sin, cos, arctan series around 1400;
#              pi correct to 11 places 3.14159265359; Yuktibhasa by Jyesthadeva); Wikipedia "Madhava of Sangamagrama" (c. 1340 - c. 1425,
#              founded the Kerala school; Madhava-Leibniz series; 11 decimals) and "Madhava series" (no surviving work of Madhava states
#              them explicitly, known via later Kerala writers; Newton 1669, Gregory 1671, Leibniz 1673).
#  b05_konark: Britannica "Konark Sun Temple" (Narasimha I, r. 1238-1264, Eastern Ganga dynasty, built c. 1250; 12 pairs of wheels; chariot
#              of Surya; seven horses; tower ~69 m collapsed by the 19th c.; UNESCO 1984; "Black Pagoda").
#  b05_quitindia: Britannica "Quit India movement" (Cripps offer March 1942 rejected; "Do or Die. We shall either free India or die in the
#              attempt"; leaders arrested the next morning; ~60,000 arrests in first months; Gandhi released 6 May 1944);
#              Wikipedia "Quit India speech" / "Gowalia Tank" (8 Aug 1942, Gowalia Tank Maidan, Bombay, renamed August Kranti Maidan;
#              ~20,000 arrests per Wikipedia, so script says "tens of thousands").
#  b05_aadhaar: PIB/UIDAI 18 Mar 2026 ("world's largest biometric identity system", ~134 crore live holders, >17,000 crore
#              authentications); Digital India release (231 crore authentications Nov 2025, 219.51 crore Oct 2025);
#              Wikipedia "Tembhli" + IndiaTV/PTI 29 Sep 2010 (first ten numbers to Tembhli tribals, Nandurbar, by Manmohan Singh and Sonia Gandhi).
#  b05_thumba: ISRO diamond-jubilee page (Nike-Apache from TERLS, 21 Nov 1963); Wikipedia "Thumba" (TERLS 1962 near magnetic equator,
#              dedicated to UN 2 Feb 1968, Kalam in initial team); The Better India (St Mary Magdalene church as workshop, bishop's house as office,
#              parts by bullock cart and bicycle, Sarabhai father of the space programme).
#  b05_ajanta: Wikipedia "Ajanta Caves" (about 30 Buddhist caves, 2nd c. BCE to c. 480 CE, second phase mostly under Vakataka Harishena;
#              Waghur gorge, Maharashtra; 28 Apr 1819 John Smith, tiger hunting, shown Cave 10; UNESCO 1983); National Geographic 2022
#              (horseshoe cliff, UNESCO 1983, Padmapani in Cave 1).
#  b05_jcbose: Britannica "Jagadish Chandra Bose" (b. 30 Nov 1858 Mymensingh; Cambridge 1884; Presidency College 1885-1915; plant response;
#              founded Bose Institute); IEEE Milestone (ETHW): 1895 Presidency College, 60 GHz, 23 m, two walls, bell and gunpowder,
#              wavelengths 2.5 cm to 5 mm, dedicated 15 Sep 2012; Bose Institute founder page (founded 30 Nov 1917).

INDIA = [67, 98, 6, 37]
SOUTH_ASIA = [62, 98, 4, 37]

REELS = [
{ "id": "b05_madhava", "era": "akhand", "music": "sitar.mp3", "moff": 60, "title": "Pi as an Endless Sum", "pillar": "Ancient science",
  "scenes": [
   ("Centuries before Europe, a mathematician in Kerala wrote pi as a sum that never ends.",
    {"t":"icon","icon":"book","head":"Madhava","sub":"of Sangamagrama, Kerala"}),
   ("Madhava of Sangamagrama lived around {1400|fourteen hundred}, near Cochin, and founded the Kerala school of mathematics.",
    {"t":"map","box":INDIA,"pins":[[76.27,9.93,"Cochin · Kerala"]],"hl":["IND"]}),
   ("He showed that pi over four equals one, minus a third, plus a fifth, minus a seventh, and so on forever.",
    {"t":"big","text":"1 − 1/3 + 1/5 − …","sub":"= pi ÷ 4","small":True}),
   ("He also found endless series for the sine, the cosine and the arctangent.",
    {"t":"icon","icon":"scroll","head":"sin · cos · arctan","sub":"infinite series, around 1400","tr":"wipe"}),
   ("With them, he worked out pi correct to eleven decimal places.",
    {"t":"big","text":"3.14159265359","sub":"pi to 11 decimal places","small":True}),
   ("His results survive through later Kerala texts, like the Yuktibhasha.",
    {"t":"icon","icon":"book","head":"Yuktibhasha","sub":"a 16th-century Kerala text"}),
   ("Europe found the same series only with Newton, Gregory and Leibniz, between {1669|sixteen sixty-nine} and {1673|sixteen seventy-three}.",
    {"t":"timeline","head":"Infinite series","items":[["c. 1400","Madhava"],["1669","Newton"],["1671","Gregory"],["1673","Leibniz"]],"hi":0}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b05_konark", "era": "akhand", "music": "traditional.mp3", "moff": 5, "title": "The Chariot of the Sun", "pillar": "History",
  "scenes": [
   ("In India, an entire temple was carved as a giant stone chariot for the Sun god.",
    {"t":"icon","icon":"wheel","head":"Konark Sun Temple","sub":"the chariot of Surya"}),
   ("The Sun Temple at Konark, on the coast of Odisha, was built around {1250|twelve fifty}.",
    {"t":"map","box":INDIA,"pins":[[86.09,19.89,"Konark · Odisha"]],"hl":["IND"]}),
   ("It was built by King Narasimha the First, of the Eastern Ganga dynasty.",
    {"t":"icon","icon":"seal","head":"Narasimha I","sub":"Eastern Ganga dynasty"}),
   ("Its walls carry twelve pairs of huge carved stone wheels: twenty-four in all.",
    {"t":"big","text":"24","sub":"carved stone wheels","count":24}),
   ("Seven stone horses were carved to pull the chariot of Surya.",
    {"t":"icon","icon":"sun","head":"Seven horses","sub":"pulling Surya's chariot","tr":"iris"}),
   ("Its great tower, about sixty-nine metres high, had collapsed by the nineteenth century.",
    {"t":"big","text":"69 m","sub":"the lost tower","small":True}),
   ("In {1984|nineteen eighty-four}, the temple became a UNESCO World Heritage Site.",
    {"t":"timeline","head":"Konark Sun Temple","items":[["c. 1250","Built"],["1800s","Tower fallen"],["1984","UNESCO site"]],"hi":2}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b05_quitindia", "era": "undivided", "music": "flute.mp3", "moff": 115, "title": "Do or Die: Quit India", "pillar": "Freedom struggle",
  "scenes": [
   ("In {1942|nineteen forty-two}, Gandhi gave India a mantra of just three words: Do or Die.",
    {"t":"icon","icon":"mic","head":"Do or Die","sub":"Karo ya maro"}),
   ("Earlier that year, India had rejected the British offer brought by Stafford Cripps.",
    {"t":"icon","icon":"scroll","head":"Cripps offer","sub":"March 1942, rejected"}),
   ("On the {8th|eighth} of August, at Gowalia Tank Maidan in Bombay, Gandhi called on the British to quit India.",
    {"t":"map","box":INDIA,"pins":[[72.81,18.96,"Gowalia Tank · Bombay"]],"hl":["IND"]}),
   ("He said: we shall either free India, or die in the attempt.",
    {"t":"icon","icon":"walk","head":"Free India or die","sub":"Gandhi, 8 August 1942","tr":"wipe"}),
   ("By the next morning, Gandhi and almost the entire Congress leadership had been arrested.",
    {"t":"icon","icon":"seal","head":"9 August 1942","sub":"the leaders are jailed"}),
   ("Protests spread across India, and tens of thousands were jailed.",
    {"t":"timeline","head":"Quit India","items":[["Mar 1942","Cripps offer"],["8 Aug 1942","Do or Die"],["9 Aug 1942","Arrests"],["May 1944","Gandhi freed"],["1947","Independence"]],"hi":1}),
   ("The ground in Mumbai is now called August Kranti Maidan, the August Revolution Ground.",
    {"t":"icon","icon":"sunrise","head":"August Kranti Maidan","sub":"Mumbai"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b05_aadhaar", "music": "sitarflute.mp3", "moff": 170, "title": "134 Crore Identities", "pillar": "Tech",
  "scenes": [
   ("India runs the world's largest biometric identity system.",
    {"t":"icon","icon":"qr","head":"Aadhaar","sub":"world's largest biometric ID"}),
   ("The first Aadhaar numbers were handed out on the {29th|twenty-ninth} of September, {2010|twenty ten}.",
    {"t":"icon","icon":"seal","head":"29 September 2010","sub":"the first numbers"}),
   ("Ten villagers of Tembhli, in Maharashtra's Nandurbar district, were the very first to receive them.",
    {"t":"map","box":INDIA,"pins":[[74.30,21.50,"Tembhli · Nandurbar"]],"hl":["IND"]}),
   ("Each Aadhaar is a twelve-digit number, linked to a person's fingerprints, iris scans and photo.",
    {"t":"big","text":"12","sub":"digits in every Aadhaar","count":12,"tr":"zoom"}),
   ("By March {2026|twenty twenty-six}, about {134 crore|one hundred and thirty-four crore} people held a live Aadhaar.",
    {"t":"big","text":"134 crore","sub":"live Aadhaar holders, Mar 2026","small":True}),
   ("In November {2025|twenty twenty-five} alone, it was used for {231 crore|two hundred and thirty-one crore} identity checks.",
    {"t":"bars","items":[["Oct 2025",220],["Nov 2025",231]],"head":"Authentications (crore)","unit":"","dec":0,"source":"UIDAI / Digital India"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b05_thumba", "music": "sitar.mp3", "moff": 115, "title": "A Rocket on a Bicycle", "pillar": "Space",
  "scenes": [
   ("India's space programme began with rocket parts carried on a bicycle.",
    {"t":"icon","icon":"bicycle","head":"Thumba, 1963","sub":"where it all began"}),
   ("On the {21st|twenty-first} of November, {1963|nineteen sixty-three}, a Nike-Apache rocket lifted off from Thumba, in Kerala.",
    {"t":"map","box":INDIA,"pins":[[76.87,8.53,"Thumba · Kerala"]],"hl":["IND"],"hl2":["PAK","BGD"]}),
   ("Thumba was chosen because it lies very close to Earth's magnetic equator.",
    {"t":"icon","icon":"earth","head":"Magnetic equator","sub":"why Thumba was chosen"}),
   ("A small church of Saint Mary Magdalene became the workshop, and the bishop's house became the office.",
    {"t":"icon","icon":"university","head":"St Mary Magdalene church","sub":"the first workshop","tr":"wipe"}),
   ("Rocket parts and payloads went to the launch pad by bullock cart and bicycle.",
    {"t":"icon","icon":"rocket","head":"21 November 1963","sub":"India's first rocket launch"}),
   ("Vikram Sarabhai led the young team, and one of its early recruits was A. P. J. Abdul Kalam.",
    {"t":"icon","icon":"atom","head":"Vikram Sarabhai","sub":"with young A. P. J. Abdul Kalam"}),
   ("In {1968|nineteen sixty-eight}, the Thumba station was dedicated to the United Nations.",
    {"t":"timeline","head":"Thumba","items":[["1962","Station founded"],["1963","First launch"],["1968","Dedicated to UN"]],"hi":1}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b05_ajanta", "era": "akhand", "music": "flute.mp3", "moff": 5, "title": "The Hidden Caves of Ajanta", "pillar": "Culture",
  "scenes": [
   ("In {1819|eighteen nineteen}, a tiger hunt led to one of the greatest treasures of Indian art.",
    {"t":"icon","icon":"cave","head":"Ajanta Caves","sub":"Maharashtra"}),
   ("On the {28th|twenty-eighth} of April, a British officer, John Smith, was shown the entrance of Cave Ten.",
    {"t":"icon","icon":"scroll","head":"28 April 1819","sub":"John Smith finds Cave 10"}),
   ("The caves are cut into a horseshoe-shaped cliff above the Waghur river, in Maharashtra.",
    {"t":"map","box":INDIA,"pins":[[75.70,20.55,"Ajanta · Maharashtra"]],"hl":["IND"]}),
   ("There are about thirty rock-cut Buddhist caves.",
    {"t":"big","text":"30","sub":"rock-cut Buddhist caves","count":30}),
   ("The first were carved around the second century {BCE|B C E}, and most of the rest in the fifth century, under the Vakataka king Harishena.",
    {"t":"timeline","head":"Ajanta","items":[["2nd c. BCE","First caves"],["5th c. CE","Harishena's era"],["1819","Rediscovered"],["1983","UNESCO site"]],"hi":1}),
   ("Their paintings, like the lotus-holding Padmapani in Cave One, are masterpieces of Indian art.",
    {"t":"icon","icon":"temple","head":"Padmapani","sub":"Cave 1 painting","tr":"iris"}),
   ("Since {1983|nineteen eighty-three}, Ajanta has been a UNESCO World Heritage Site.",
    {"t":"big","text":"1983","sub":"UNESCO World Heritage Site"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b05_jcbose", "era": "british", "music": "traditional.mp3", "moff": 220, "title": "Waves Through Two Walls", "pillar": "Modern science",
  "scenes": [
   ("In {1895|eighteen ninety-five}, an Indian scientist rang a bell with invisible waves, through two walls.",
    {"t":"icon","icon":"atom","head":"Jagadish Chandra Bose","sub":"1858 – 1937"}),
   ("Jagadish Chandra Bose was born on the {30th|thirtieth} of November, {1858|eighteen fifty-eight}, in Mymensingh, now in Bangladesh.",
    {"t":"map","box":[78,96,15,30],"pins":[[90.40,24.75,"Mymensingh",2],[88.36,22.57,"Calcutta",1]],"hl":["IND"]}),
   ("After studying at Cambridge, he became a professor at Presidency College, Calcutta.",
    {"t":"icon","icon":"university","head":"Presidency College","sub":"Calcutta, from 1885"}),
   ("There, his waves travelled twenty-three metres, through two walls, to ring a bell and set off gunpowder.",
    {"t":"big","text":"23 m","sub":"through two walls","small":True,"tr":"zoom"}),
   ("Some of his waves were just five millimetres long, about sixty gigahertz.",
    {"t":"big","text":"5 mm","sub":"millimetre waves, about 60 GHz","small":True}),
   ("He later studied how plants respond to stimuli, and in {1917|nineteen seventeen} founded the Bose Institute in Calcutta.",
    {"t":"icon","icon":"plant","head":"Bose Institute","sub":"founded 30 November 1917"}),
   ("In {2012|twenty twelve}, the {IEEE|I triple E} named his work a milestone: the first millimetre-wave communication experiments.",
    {"t":"timeline","head":"J. C. Bose","items":[["1858","Born"],["1895","Waves demo"],["1917","Bose Institute"],["2012","IEEE Milestone"]],"hi":1}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
]

# ---- cover banner (first frame) and post texts ----
COVERS = {
 "b05_madhava": ("PI BEFORE", "EUROPE KNEW IT"),
 "b05_konark": ("A TEMPLE BUILT", "AS A CHARIOT"),
 "b05_quitindia": ("THREE WORDS", "THAT SHOOK INDIA"),
 "b05_aadhaar": ("134 CRORE", "IDENTITIES"),
 "b05_thumba": ("A ROCKET ON", "A BICYCLE"),
 "b05_ajanta": ("A TIGER HUNT", "FOUND THIS"),
 "b05_jcbose": ("WAVES THROUGH", "TWO WALLS"),
}
for _r in REELS: _r["cover"] = COVERS[_r["id"]]

FOLLOW = "Follow Chronicles of Bharat for more stories from India's history."
POSTS = {
 "b05_madhava": dict(
  yt_title="Pi as an Endless Sum, Centuries Before Europe ♾️ #shorts #maths",
  yt_desc="Around 1400, Madhava of Sangamagrama in Kerala described infinite series for pi, sine, cosine and arctangent, and computed pi to 11 decimal places. Europe found the same series with Newton, Gregory and Leibniz between 1669 and 1673.\n\n"+FOLLOW+"\n\n#Madhava #Mathematics #Pi #Kerala #India #Bharat #Shorts",
  ig="Pi as an endless sum, centuries before Europe. ♾️\nMadhava of Kerala found pi/4 = 1 - 1/3 + 1/5 - ... around 1400.\nDid you learn his name at school? 👇\n#madhava #mathematics #kerala #india #bharat",
  tt_title="Madhava of Kerala wrote pi as an endless sum centuries before Europe"),
 "b05_konark": dict(
  yt_title="Konark: The Temple Built as the Sun's Chariot ☀️ #shorts #india",
  yt_desc="Built around 1250 by King Narasimha I of the Eastern Ganga dynasty, the Konark Sun Temple in Odisha is shaped as the chariot of Surya, with 24 carved stone wheels and seven horses. It is a UNESCO World Heritage Site since 1984.\n\n"+FOLLOW+"\n\n#Konark #SunTemple #Odisha #India #Bharat #IndianHistory #Shorts",
  ig="An entire temple carved as the Sun god's chariot. ☀️\nKonark's Sun Temple has 24 giant stone wheels and was built around 1250.\nHave you seen these wheels? 👇\n#konark #suntemple #odisha #india #bharat",
  tt_title="Konark Sun Temple: a whole temple carved as the Sun god's chariot"),
 "b05_quitindia": dict(
  yt_title="Do or Die: The 1942 Quit India Speech ✊ #shorts #india #history",
  yt_desc="On 8 August 1942, at Gowalia Tank Maidan in Bombay, Gandhi launched the Quit India movement with the mantra 'Do or Die'. By the next morning almost the entire Congress leadership was in jail.\n\n"+FOLLOW+"\n\n#QuitIndia #Gandhi #FreedomStruggle #India #Bharat #IndianHistory #Shorts",
  ig="Three words that shook the British Raj: Do or Die. ✊\nGandhi launched Quit India on 8 August 1942 in Bombay.\nWhich freedom fighter inspires you? 👇\n#quitindia #gandhi #freedomstruggle #india #bharat",
  tt_title="Do or Die: the 1942 speech that launched Quit India"),
 "b05_aadhaar": dict(
  yt_title="Aadhaar: The World's Largest Biometric ID 🪪 #shorts #india #tech",
  yt_desc="The first Aadhaar numbers were handed out in Tembhli, Maharashtra, on 29 September 2010. By March 2026 about 134 crore people held a live Aadhaar, and in November 2025 alone it was used for 231 crore authentications.\n\n"+FOLLOW+"\n\n#Aadhaar #DigitalIndia #Tech #India #Bharat #UIDAI #Shorts",
  ig="134 crore people, one 12-digit number each. 🪪\nAadhaar is the world's largest biometric identity system.\nWhat do you use Aadhaar for most? 👇\n#aadhaar #digitalindia #tech #india #bharat",
  tt_title="Aadhaar: how India built the world's largest biometric ID system"),
 "b05_thumba": dict(
  yt_title="India's First Rocket Went to the Pad by Bicycle 🚀 #shorts #isro",
  yt_desc="On 21 November 1963 a Nike-Apache sounding rocket lifted off from Thumba in Kerala, close to the magnetic equator. A church became the workshop, parts were moved by bicycle and bullock cart, and the team led by Vikram Sarabhai included young A. P. J. Abdul Kalam.\n\n"+FOLLOW+"\n\n#ISRO #Thumba #VikramSarabhai #Space #India #Bharat #Shorts",
  ig="India's space story began with rocket parts on a bicycle. 🚀\nThe first launch from Thumba, Kerala, was on 21 November 1963.\nWhere should ISRO go next? 👇\n#isro #thumba #space #india #bharat",
  tt_title="India's first rocket launch: parts carried by bicycle, a church as workshop"),
 "b05_ajanta": dict(
  yt_title="A Tiger Hunt Found the Ajanta Caves 🐅 #shorts #india #history",
  yt_desc="In April 1819 a British officer on a tiger hunt was shown Cave 10 at Ajanta. The about 30 Buddhist caves, carved from the 2nd century BCE to the 5th century CE, hold masterpieces like the Padmapani painting and are a UNESCO site since 1983.\n\n"+FOLLOW+"\n\n#Ajanta #AjantaCaves #Maharashtra #India #Bharat #IndianArt #Shorts",
  ig="A tiger hunt in 1819 led to this. 🐅\nAjanta's 30 Buddhist caves hold some of India's greatest ancient paintings.\nHave you visited Ajanta? 👇\n#ajanta #ajantacaves #maharashtra #india #indianart",
  tt_title="A tiger hunt in 1819 revealed the Ajanta Caves"),
 "b05_jcbose": dict(
  yt_title="J. C. Bose Sent Waves Through Two Walls in 1895 📡 #shorts #science",
  yt_desc="In 1895 at Presidency College, Calcutta, Jagadish Chandra Bose sent millimetre waves 23 metres through two walls to ring a bell and set off gunpowder. The IEEE named it a milestone in 2012.\n\n"+FOLLOW+"\n\n#JCBose #Science #Physics #India #Bharat #IndianScientists #Shorts",
  ig="In 1895 an Indian scientist rang a bell through two walls. 📡\nJ. C. Bose used millimetre waves at Presidency College, Calcutta.\nWhich Indian scientist should we cover next? 👇\n#jcbose #science #physics #india #bharat",
  tt_title="J. C. Bose rang a bell with invisible waves through two walls in 1895"),
}
