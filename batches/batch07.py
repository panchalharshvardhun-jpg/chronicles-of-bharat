# Chronicles of Bharat — batch 7 (run 2026-12-17)
# Text syntax: {display|spoken} shows the left part in captions and speaks the right part.
# Sources (checked 2026-12-17):
#  b07_pingala: Wikipedia "Pingala" (c. 3rd-2nd c. BCE, Chandahshastra, all combinations of laghu/guru, 2^n metres, "binary representation");
#              P. Singh, Historia Mathematica 12 (1985) (Virahanka between 6th and 8th c. explicit rule; Hemachandra c. 1150: "sum of the last and
#              the last but one"; laghu 1 mora, guru 2); MacTutor "Hemchandra" (c. 1150, ~50 years before Liber Abaci 1202). Pingala's date varies
#              (500 BCE ... 2nd c. BCE) -> "more than two thousand years ago". Not a positional number system -> "like the zeros and ones".
#  b07_trident: Wikipedia "Operation Trident (1971)", USI of India article, Tribune, Open magazine (night of 4-5 Dec 1971; Nipat, Nirghat, Veer;
#              Cdr Babru Bhan Yadav, 25th squadron; Khaibar and Muhafiz sunk; oil tanks/installations hit; first anti-ship missiles in combat in the
#              region; no Indian losses in the task group; Navy Day 4 Dec; Python 8 Dec). Casualty counts and the disputed details left out.
#  b07_constitution: PIB factsheet 148584 (adopted 26 Nov 1949, in force 26 Jan 1950, 395 articles, "close to three years", Nandalal Bose and
#              Shantiniketan artists, Raizada's calligraphy, 284 signatories); ThePrint/PTI 26 Nov 2024 (first met 9 Dec 1946, 2 y 11 m 18 d, Ambedkar
#              chaired drafting committee); Deccan Herald (24 Jan 1950, 284 members); The Better India (six months, no fee).
#  b07_bigtemple: UNESCO periodic report/SOUV (Rajaraja I, 1003-04 to 1009-10, vimana 59.82 m, 13 talas, 81 of 108 karanas, 1987); ASI (single granite
#              block of 80 tons under the sikhara, 1987); Wikipedia "Brihadisvara Temple" (over 600 names in the 1011 inscription).
#              Shadow myth: no authoritative source either way -> left out. Other heights (63-66 m) exist; UNESCO figure used.
#  b07_railways: PIB 15 Apr 2026 "From Steam to Speed" (16 Apr 1853, ~400 passengers, 14 carriages, 34-35 km, 21-gun salute; first electric train 1925
#              Bombay VT-Kurla Harbour; 99.6% of broad gauge electrified Mar 2026, ~20% before 2014; 741 crore passengers 2025-26); Tribune, Quint, FPJ,
#              Google Arts & Culture (3.30 pm; Sahib, Sindh, Sultan). "Fourth-largest network" unsourced -> not used.
#  b07_sanskrit: text of Jones's Third Anniversary Discourse, 2 Feb 1786 (units.it); Linda Hall Library (justice, Supreme Court, Calcutta, 1783); Knowable
#              2024 (pitar/pater/father, bhratar/frater/brother; "almost half of all people"; Jones "wasn't actually the first"); Wikipedia
#              "Indo-European vocabulary" (matar, mater, meter). Sanskrit is presented as a sister language, not the parent.
#  b07_bhabha: V. Singh (TIFR) arXiv 0906.3356 (born Bombay 1909, Cambridge 1927 engineering, 1935 paper = Bhabha scattering, stranded 1939, TIFR 1945,
#              AEC 1948, Apsara 4 Aug 1956, Mont Blanc 24 Jan 1966); Google Arts & Culture TIFR story; BARC "About". "First in Asia" (BARC) not used: "India's first".

INDIA = [67, 98, 6, 37]

REELS = [
{ "id": "b07_constitution", "era": "undivided", "music": "sitarflute.mp3", "moff": 60, "title": "Written Entirely by Hand", "pillar": "Independence",
  "scenes": [
   ("The original Constitution of India was not typed or printed. It was written by hand.",
    {"t":"icon","icon":"pen","head":"The Constitution of India","sub":"the handwritten original"}),
   ("The Constituent Assembly first met in Delhi, on the {9th|ninth} of December, {1946|nineteen forty-six}.",
    {"t":"map","box":INDIA,"pins":[[77.21,28.61,"Delhi"]],"hl":["IND"]}),
   ("Doctor B. R. Ambedkar chaired the committee that drafted it.",
    {"t":"icon","icon":"book","head":"Dr. B. R. Ambedkar","sub":"chairman, drafting committee","tr":"wipe"}),
   ("It took almost three years, and began with three hundred and ninety-five articles.",
    {"t":"big","text":"395","sub":"articles in the original","count":395}),
   ("Calligrapher Prem Behari Narain Raizada wrote it out in about six months, and is said to have refused any fee.",
    {"t":"icon","icon":"pen","head":"Prem Behari Narain Raizada","sub":"the calligrapher"}),
   ("Artists from Shantiniketan, guided by Nandalal Bose, decorated its pages.",
    {"t":"icon","icon":"scroll","head":"Art on every page","sub":"Nandalal Bose and his students","tr":"iris"}),
   ("Two hundred and eighty-four members signed it on the {24th|twenty-fourth} of January, {1950|nineteen fifty}. Two days later, India was a republic.",
    {"t":"timeline","head":"The Constitution","items":[["1946","Assembly meets"],["1949","Adopted 26 Nov"],["1950","Republic 26 Jan"]],"hi":2}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b07_pingala", "era": "akhand", "music": "flute.mp3", "moff": 115, "title": "The Maths Inside Poetry", "pillar": "Ancient science",
  "scenes": [
   ("Indian poets worked with Fibonacci's famous numbers centuries before Fibonacci.",
    {"t":"big","text":"1 2 3 5 8 13","sub":"numbers hidden in Sanskrit poetry","small":True}),
   ("It began with Pingala, a scholar of Sanskrit verse, more than two thousand years ago.",
    {"t":"icon","icon":"scroll","head":"Pingala","sub":"author of the Chandahshastra"}),
   ("He listed every pattern of light and heavy syllables, two choices each time, much like zeros and ones.",
    {"t":"bars","items":[["1 syllable",2],["2 syllables",4],["3 syllables",8]],"head":"Possible patterns","unit":"","dec":0,"source":"Pingala, Chandahshastra"}),
   ("Later scholars asked a new question. If a light syllable lasts one beat and a heavy one lasts two, how many rhythms fit a line?",
    {"t":"icon","icon":"mic","head":"Laghu = 1 · Guru = 2","sub":"how many rhythms fit?","tr":"wipe"}),
   ("The answers run one, two, three, five, eight. Each is the sum of the two before it.",
    {"t":"big","text":"3 + 5 = 8","sub":"each number adds the two before it","small":True}),
   ("Virahanka gave the rule between the sixth and eighth centuries, and Hemachandra of Gujarat again around {1150|eleven fifty}.",
    {"t":"map","box":INDIA,"pins":[[72.12,23.85,"Hemachandra · Gujarat"]],"hl":["IND"]}),
   ("Fibonacci's book came out in {1202|twelve-oh-two}.",
    {"t":"timeline","head":"Who came first?","items":[["6th–8th c.","Virahanka"],["c. 1150","Hemachandra"],["1202","Fibonacci"]],"hi":0}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b07_trident", "music": "traditional.mp3", "moff": 170, "title": "The Night of the Missile Boats", "pillar": "Wars",
  "scenes": [
   ("In a single night, three small Indian missile boats changed the war at sea.",
    {"t":"icon","icon":"warship","head":"Operation Trident","sub":"4 December 1971"}),
   ("It was the {4th|fourth} of December, {1971|nineteen seventy-one}, one day after war broke out between India and Pakistan.",
    {"t":"big","text":"4 Dec 1971","sub":"the second day of the war","small":True}),
   ("The boats were Nipat, Nirghat and Veer, led by Commander Babru Bhan Yadav.",
    {"t":"icon","icon":"rocket","head":"Nipat · Nirghat · Veer","sub":"Commander Babru Bhan Yadav","tr":"wipe"}),
   ("After dark, they closed in on Karachi from the south.",
    {"t":"map","box":[61,79,16,32],"pins":[[67.0,24.85,"Karachi",1],[68.97,22.24,"Dwarka",2]],"hl":["IND"],"hl2":["PAK","BGD"],"route":[[68.6,21.6],[67.4,22.2],[66.8,23.4],[66.9,24.4]]}),
   ("Their missiles sank the destroyer Khaibar and the minesweeper Muhafiz, and oil tanks at the port were set ablaze.",
    {"t":"icon","icon":"warship","head":"Khaibar and Muhafiz","sub":"sunk off Karachi","tr":"iris"}),
   ("It was the first combat use of anti-ship missiles in the region, and the Indian task group returned without a loss.",
    {"t":"big","text":"0","sub":"Indian losses in the task group"}),
   ("That is why India celebrates Navy Day every year on the {4th|fourth} of December.",
    {"t":"timeline","head":"December 1971","items":[["3 Dec","War begins"],["4 Dec","Operation Trident"],["8 Dec","Operation Python"],["16 Dec","Surrender in Dhaka"]],"hi":1}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b07_railways", "era": "undivided", "music": "sitar.mp3", "moff": 60, "title": "India's First Train", "pillar": "Economy",
  "scenes": [
   ("India's first passenger train set off to a twenty-one gun salute.",
    {"t":"icon","icon":"train","head":"16 April 1853","sub":"India's first passenger train"}),
   ("At half past three on the {16th|sixteenth} of April, {1853|eighteen fifty-three}, it left Bori Bunder in Bombay for Thane.",
    {"t":"map","box":INDIA,"pins":[[72.88,19.0,"Bombay → Thane"]],"hl":["IND"]}),
   ("Around four hundred guests rode in fourteen carriages, pulled by engines remembered as Sahib, Sindh and Sultan.",
    {"t":"big","text":"400","sub":"guests in 14 carriages","count":400,"tr":"zoom"}),
   ("The whole journey was about thirty-four kilometres.",
    {"t":"big","text":"34 km","sub":"Bombay to Thane","small":True}),
   ("In {1925|nineteen twenty-five}, Bombay also got the country's first electric train.",
    {"t":"timeline","head":"Indian Railways","items":[["1853","First train"],["1925","First electric"],["2026","99.6% electrified"]],"hi":1}),
   ("By March {2026|twenty twenty-six}, {99.6%|ninety-nine point six percent} of the broad gauge network was electrified, up from about a fifth before {2014|twenty fourteen}.",
    {"t":"bars","items":[["March 2026",99.6],["Before 2014",20]],"head":"Railway electrification (%)","dec":1,"unit":"%","source":"PIB, Govt. of India, April 2026"}),
   ("And in one year, it carried seven hundred and forty-one crore passengers.",
    {"t":"big","text":"741 crore","sub":"passengers in 2025–26","small":True}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b07_bigtemple", "era": "akhand", "music": "traditional.mp3", "moff": 60, "title": "The Chola Skyscraper", "pillar": "Empires",
  "scenes": [
   ("A thousand years ago, the Cholas raised a granite tower almost sixty metres high.",
    {"t":"icon","icon":"temple","head":"Brihadeeswara Temple","sub":"the Big Temple of Thanjavur"}),
   ("It stands in Thanjavur, in today's Tamil Nadu.",
    {"t":"map","box":INDIA,"pins":[[79.13,10.78,"Thanjavur"]],"hl":["IND"]}),
   ("Emperor Rajaraja Chola began it around {1003|ten-oh-three}, and consecrated it by about {1010|ten ten}.",
    {"t":"big","text":"c. 1010","sub":"consecrated by Rajaraja Chola I","small":True,"tr":"wipe"}),
   ("The tower rises in thirteen tiers, and near the top sits a granite block said to weigh eighty tonnes.",
    {"t":"icon","icon":"temple","head":"Thirteen tiers","sub":"and one 80-tonne block, per the ASI"}),
   ("Inside, eighty-one dance poses are carved in stone, still known today from Bharatanatyam.",
    {"t":"big","text":"81","sub":"dance poses carved in stone","count":81,"tr":"iris"}),
   ("One inscription names over six hundred temple staff: priests, dancers, musicians, lamp lighters, even washermen.",
    {"t":"icon","icon":"tablet","head":"600+ names in stone","sub":"the people who ran the temple"}),
   ("It has been a UNESCO World Heritage Site since {1987|nineteen eighty-seven}, and people still worship there.",
    {"t":"timeline","head":"The Big Temple","items":[["c. 1003","Work begins"],["c. 1010","Consecrated"],["1987","UNESCO site"]],"hi":1}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b07_bhabha", "music": "sitarflute.mp3", "moff": 170, "title": "The Man Behind India's Atom", "pillar": "Modern",
  "scenes": [
   ("A holiday at home turned this physicist into the father of India's nuclear programme.",
    {"t":"icon","icon":"nucleus","head":"Homi J. Bhabha","sub":"1909 – 1966"}),
   ("Homi Bhabha was born in Bombay in {1909|nineteen-oh-nine}, and left for Cambridge to study engineering.",
    {"t":"icon","icon":"university","head":"Bombay to Cambridge","sub":"engineering, then physics"}),
   ("In {1935|nineteen thirty-five}, he worked out how electrons and positrons scatter. Physicists still call it Bhabha scattering.",
    {"t":"icon","icon":"nucleus","head":"Bhabha scattering","sub":"electrons meet positrons, 1935","tr":"iris"}),
   ("In {1939|nineteen thirty-nine}, he was on holiday in India when the Second World War broke out. He stayed.",
    {"t":"big","text":"1939","sub":"the war keeps him in India"}),
   ("In {1945|nineteen forty-five}, he founded the Tata Institute of Fundamental Research.",
    {"t":"icon","icon":"book","head":"TIFR, 1945","sub":"Tata Institute of Fundamental Research","tr":"wipe"}),
   ("On the {4th|fourth} of August, {1956|nineteen fifty-six}, India's first nuclear reactor, Apsara, came to life at Trombay.",
    {"t":"map","box":INDIA,"pins":[[72.92,19.01,"Apsara · Trombay"]],"hl":["IND"]}),
   ("He died in an air crash on Mont Blanc in {1966|nineteen sixty-six}. India's atomic research centre now carries his name.",
    {"t":"timeline","head":"Homi Bhabha","items":[["1935","Bhabha scattering"],["1945","TIFR"],["1956","Apsara"],["1966","Mont Blanc"]],"hi":2}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b07_sanskrit", "era": "undivided", "music": "flute.mp3", "moff": 5, "title": "Sanskrit and English: Family", "pillar": "Culture", "theme": "lotus",
  "scenes": [
   ("Sanskrit and English are distant cousins, and you can still hear it.",
    {"t":"icon","icon":"globe","head":"One language family","sub":"from India to Europe"}),
   ("Mother is matar in Sanskrit, and mater in Latin.",
    {"t":"timeline","head":"Mother","items":[["matar","Sanskrit"],["mater","Latin"],["mother","English"]],"hi":0}),
   ("Brother is bhratar in Sanskrit, and frater in Latin.",
    {"t":"timeline","head":"Brother","items":[["bhratar","Sanskrit"],["frater","Latin"],["brother","English"]],"hi":0,"tr":"wipe"}),
   ("In {1786|seventeen eighty-six}, William Jones, a British judge in Calcutta, put it in a famous speech.",
    {"t":"map","box":INDIA,"pins":[[88.36,22.57,"Calcutta"]],"hl":["IND"]}),
   ("He called Sanskrit more perfect than Greek, and more copious than Latin.",
    {"t":"icon","icon":"scroll","head":"“More perfect than the Greek”","sub":"William Jones, 2 February 1786"}),
   ("Others had noticed the likeness before him. But he argued that all three came from one common source, perhaps long lost.",
    {"t":"icon","icon":"book","head":"“Some common source”","sub":"sisters, not mother and daughter","tr":"iris"}),
   ("Today, almost half the people in the world speak a language from this family.",
    {"t":"big","text":"~ half","sub":"of the world speaks an Indo-European language","small":True}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
]

# ---- cover banner (first frame) and post texts ----
COVERS = {
 "b07_constitution": ("WRITTEN ENTIRELY", "BY HAND"),
 "b07_pingala": ("INDIA KNEW IT", "BEFORE FIBONACCI"),
 "b07_trident": ("THREE BOATS", "ONE NIGHT"),
 "b07_railways": ("INDIA'S", "FIRST TRAIN"),
 "b07_bigtemple": ("1,000 YEARS OLD", "60 METRES HIGH"),
 "b07_bhabha": ("FATHER OF", "INDIA'S ATOM"),
 "b07_sanskrit": ("SANSKRIT AND", "ENGLISH: FAMILY"),
}
for _r in REELS: _r["cover"] = COVERS[_r["id"]]

FOLLOW = "Follow Chronicles of Bharat for more stories from India's history."
POSTS = {
 "b07_constitution": dict(
  yt_title="India's Constitution Was Written Entirely by Hand ✍️ #shorts #india",
  yt_desc="The original Constitution of India was handwritten by calligrapher Prem Behari Narain Raizada and decorated by Nandalal Bose and artists of Shantiniketan. 284 members signed it on 24 January 1950, and it came into force two days later.\n\n"+FOLLOW+"\n\n#Constitution #Ambedkar #RepublicDay #India #Bharat #IndianHistory #Shorts",
  ig="Not typed. Not printed. Written by hand. ✍️\nIndia's original Constitution had 395 articles, all in calligraphy.\nDid you know this? 👇\n#constitution #ambedkar #republicday #india #bharat",
  tt_title="The original Constitution of India was written entirely by hand"),
 "b07_pingala": dict(
  yt_title="Fibonacci Numbers in India, Before Fibonacci 🔢 #shorts #maths",
  yt_desc="Scholars of Sanskrit verse counted rhythms of light and heavy syllables and found the numbers 1, 2, 3, 5, 8, 13. Virahanka gave the rule between the 6th and 8th centuries and Hemachandra around 1150, before Fibonacci's book of 1202.\n\n"+FOLLOW+"\n\n#Pingala #Fibonacci #Mathematics #Sanskrit #India #Bharat #Shorts",
  ig="Fibonacci's numbers were hiding in Sanskrit poetry. 🔢\nHemachandra described the rule around 1150, Fibonacci's book came in 1202.\nWhat comes after 8 and 13? 👇\n#fibonacci #maths #sanskrit #india #bharat",
  tt_title="Indian poets worked with Fibonacci's numbers centuries before Fibonacci"),
 "b07_trident": dict(
  yt_title="Operation Trident 1971: The Night of the Missile Boats ⚓ #shorts",
  yt_desc="On the night of 4 December 1971, the Indian Navy missile boats Nipat, Nirghat and Veer struck off Karachi in the region's first combat use of anti-ship missiles. India celebrates Navy Day every year on 4 December.\n\n"+FOLLOW+"\n\n#OperationTrident #IndianNavy #NavyDay #1971War #India #Bharat #Shorts",
  ig="Three small boats. One night. ⚓\nOperation Trident, 4 December 1971, is why India has Navy Day.\nDid you know the story behind the date? 👇\n#operationtrident #indiannavy #navyday #india #bharat",
  tt_title="Operation Trident 1971: the story behind India's Navy Day"),
 "b07_railways": dict(
  yt_title="India's First Passenger Train, 16 April 1853 🚂 #shorts #railways",
  yt_desc="On 16 April 1853 India's first passenger train carried around 400 guests in 14 carriages from Bombay to Thane, about 34 km. In 2025-26 Indian Railways carried 741 crore passengers, with 99.6% of the broad gauge network electrified.\n\n"+FOLLOW+"\n\n#IndianRailways #FirstTrain #Mumbai #Thane #India #Bharat #Shorts",
  ig="It all started with 34 km of track. 🚂\nIndia's first passenger train ran from Bombay to Thane on 16 April 1853.\nWhat's your favourite train journey? 👇\n#indianrailways #mumbai #thane #india #bharat",
  tt_title="India's first passenger train left Bombay to a 21-gun salute in 1853"),
 "b07_bigtemple": dict(
  yt_title="The 1,000-Year-Old Chola Skyscraper of Thanjavur 🛕 #shorts #chola",
  yt_desc="Rajaraja Chola I consecrated the Brihadeeswara Temple in Thanjavur around 1010, with a granite tower almost 60 metres high. Its walls carry 81 dance poses and the names of over 600 temple staff.\n\n"+FOLLOW+"\n\n#Thanjavur #Chola #BrihadeeswaraTemple #TamilNadu #India #Bharat #Shorts",
  ig="A granite tower almost 60 metres high, built a thousand years ago. 🛕\nRajaraja Chola's Big Temple still stands in Thanjavur.\nHave you been there? 👇\n#thanjavur #chola #tamilnadu #india #bharat",
  tt_title="The Cholas built this granite tower almost 60 metres high, 1,000 years ago"),
 "b07_bhabha": dict(
  yt_title="Homi Bhabha: The Father of India's Nuclear Programme ⚛️ #shorts",
  yt_desc="Homi Bhabha was on holiday in India when war broke out in 1939, and he stayed. He founded TIFR in 1945, and on 4 August 1956 India's first nuclear reactor, Apsara, went critical at Trombay.\n\n"+FOLLOW+"\n\n#HomiBhabha #TIFR #BARC #Physics #India #Bharat #Shorts",
  ig="He came home for a holiday and stayed to build India's atomic science. ⚛️\nHomi Bhabha founded TIFR in 1945, and Apsara followed in 1956.\nWhich Indian scientist should we cover next? 👇\n#homibhabha #physics #science #india #bharat",
  tt_title="A holiday at home made Homi Bhabha the father of India's nuclear programme"),
 "b07_sanskrit": dict(
  yt_title="Sanskrit and English Are Distant Cousins 🗣️ #shorts #sanskrit",
  yt_desc="Mother is matar in Sanskrit and mater in Latin; brother is bhratar and frater. In 1786 William Jones argued in Calcutta that Sanskrit, Greek and Latin came from a common source, today called Proto-Indo-European.\n\n"+FOLLOW+"\n\n#Sanskrit #Languages #Linguistics #Etymology #India #Bharat #Shorts",
  ig="Matar, mater, mother. 🗣️\nSanskrit, Latin and English belong to the same language family.\nWhich matching words do you know? 👇\n#sanskrit #languages #linguistics #india #bharat",
  tt_title="Sanskrit and English are distant cousins, and you can still hear it"),
}
