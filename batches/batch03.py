# Chronicles of Bharat — batch 3 (run 2026-12-06, started early because the queue ran low)
# Text syntax: {display|spoken} shows the left part in captions and speaks the right part.
# Sources (checked 2026-12-06):
#  b03_ashoka: Wikipedia "Kalinga War" (c. 261 BCE, Rock Edict XIII: 150,000 deported, 100,000 killed, remorse; Odisha);
#              World History Encyclopedia "Ashoka" (renounced war, Buddhism, dhamma, edicts engraved on rock and pillars).
#  b03_raman: NCSM (ncsm.gov.in) "28th February, National Science Day" (28 Feb 1928, IACS Kolkata, Nobel 1930, first Nobel
#             for India in science, first National Science Day 1987); Tribune India (1921 Mediterranean voyage, blue sea,
#             first Asian scientist to win the physics Nobel).
#  b03_milk: PIB 25 Nov 2024 (India 1st in milk, ~25% of world output; Kurien born 26 Nov 1921, NDDB first chairman, 1965);
#            PIB backgrounder 25 Nov 2025 (239.30 million tonnes in 2023-24); Wikipedia "White Revolution" (Operation Flood
#            launched 13 Jan 1970, world's largest dairy development programme, Anand/Amul).
#  b03_isro104: ISRO "PSLV-C37 Successfully Launches 104 Satellites in a Single Flight" (15 Feb 2017, Sriharikota, 714 kg
#               Cartosat-2 series, 101 foreign: USA 96, Netherlands, Switzerland, Israel, Kazakhstan, UAE; 16 min 48 s);
#               Fortune/Reuters 15 Feb 2017 (world record).
#  b03_saragarhi: Wikipedia "Battle of Saragarhi" (12 Sep 1897, Samana Range, today's Khyber Pakhtunkhwa, 36th Sikhs (now 4 Sikh),
#                 21 soldiers led by Havildar Ishar Singh, estimated 10,000+ Afridi and Orakzai tribesmen, heliograph to Fort
#                 Lockhart by Gurmukh Singh, all 21 Indian Order of Merit posthumously, Saragarhi Day 12 Sep).
#  b03_chess: Wikipedia "Chaturanga" (earliest clear reference Gupta-era north India, 6th c. CE; Harshacharita c. 625 has the
#             name; "four limbs": infantry, cavalry, elephants, chariots; 8x8 ashtapada; became chatrang/shatranj in Persia, then Europe).
#  b03_patel: Wikipedia "V. P. Menon", "Political integration of India", "Annexation of Hyderabad", "Vallabhbhai Patel"
#             (562 princely states; Patel Home Minister, Menon secretary States Ministry; Junagadh plebiscite Feb 1948; Kashmir
#             accession accepted 27 Oct 1947; Hyderabad Operation Polo Sept 1948; "Iron Man of India"; Statue of Unity ~182 m,
#             31 Oct 2018, world's tallest statue; National Unity Day 31 Oct).

INDIA = [67, 98, 6, 37]

REELS = [
{ "id": "b03_ashoka", "era": "akhand", "music": "flute.mp3", "moff": 5, "title": "The War That Changed Ashoka", "pillar": "Empires",
  "scenes": [
   ("One war changed an emperor so deeply that he gave up conquest forever.",
    {"t":"icon","icon":"sword","head":"Emperor Ashoka","sub":"Maurya Empire"}),
   ("Around {261 BCE|two sixty-one B C E}, Ashoka invaded Kalinga, on India's east coast, in today's Odisha.",
    {"t":"map","box":INDIA,"pins":[[85.0,20.3,"Kalinga · today's Odisha"],[85.14,25.6,"Pataliputra"]],"hl":["IND"]}),
   ("His own rock edict says a hundred thousand were killed, and a hundred and fifty thousand were carried away.",
    {"t":"bars","items":[["Killed",100000],["Deported",150000]],"head":"Kalinga war, by Ashoka's own edict","unit":"","source":"Ashoka's Rock Edict 13"}),
   ("Ashoka wrote that he felt deep remorse for this conquest.",
    {"t":"icon","icon":"scroll","head":"\"Deep remorse\"","sub":"Rock Edict 13","tr":"iris"}),
   ("He turned to Buddhism and to dhamma, a policy of non-violence and moral rule.",
    {"t":"icon","icon":"seal","head":"Dhamma","sub":"rule by morality, not the sword"}),
   ("He had his message carved on rocks and pillars throughout his empire.",
    {"t":"timeline","head":"Ashoka's turn","items":[["c. 261 BCE","Kalinga war"],["After","Remorse and dhamma"],["Edicts","On rocks and pillars"]],"hi":0}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b03_raman", "era": "british", "music": "sitar.mp3", "moff": 115, "title": "Why Is the Sea Blue?", "pillar": "Modern science", "theme": "cosmic",
  "scenes": [
   ("An Indian scientist asked why the sea is blue, and it led him to a Nobel Prize.",
    {"t":"icon","icon":"ship","head":"C. V. Raman","sub":"a question at sea"}),
   ("In {1921|nineteen twenty-one}, sailing across the Mediterranean, he doubted the old answer that the sea just reflects the sky.",
    {"t":"icon","icon":"ship","head":"1921 voyage","sub":"the Mediterranean's deep blue"}),
   ("Back in Calcutta, at the Indian Association for the Cultivation of Science, he studied how light scatters.",
    {"t":"map","box":INDIA,"pins":[[88.36,22.57,"Calcutta · IACS"]],"hl":["IND"]}),
   ("On the {28th|twenty-eighth} of February, {1928|nineteen twenty-eight}, he discovered what we now call the Raman effect.",
    {"t":"icon","icon":"atom","head":"The Raman effect","sub":"28 February 1928","tr":"zoom"}),
   ("In {1930|nineteen thirty}, he won the Nobel Prize in Physics, India's first Nobel in science.",
    {"t":"big","text":"1930","sub":"Nobel Prize in Physics"}),
   ("Since {1987|nineteen eighty-seven}, India celebrates National Science Day every {28th|twenty-eighth} of February.",
    {"t":"timeline","head":"Raman's light","items":[["1921","Question at sea"],["1928","Raman effect"],["1930","Nobel Prize"],["1987","National Science Day"]],"hi":1}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b03_milk", "music": "traditional.mp3", "moff": 220, "title": "World's Biggest Milk Producer", "pillar": "Economy",
  "scenes": [
   ("Almost a quarter of all the milk in the world comes from one country: India.",
    {"t":"big","text":"~25%","sub":"of the world's milk"}),
   ("It started in Anand, Gujarat, with farmers' cooperatives like Amul.",
    {"t":"map","box":INDIA,"pins":[[72.95,22.56,"Anand · Amul"]],"hl":["IND"]}),
   ("Verghese Kurien became the first chairman of the National Dairy Development Board.",
    {"t":"icon","icon":"growth","head":"Verghese Kurien","sub":"first chairman of NDDB"}),
   ("In {1970|nineteen seventy}, India launched Operation Flood, the world's largest dairy development programme.",
    {"t":"icon","icon":"growth","head":"Operation Flood","sub":"launched January 1970","tr":"wipe"}),
   ("Village cooperatives collected milk from small farmers and sold it in the cities.",
    {"t":"icon","icon":"city","head":"Village to city","sub":"cooperatives, not middlemen"}),
   ("By {2023-24|twenty twenty-three twenty-four}, India produced about two hundred and thirty-nine million tonnes of milk a year.",
    {"t":"big","text":"239 Mt","sub":"milk produced in 2023-24","small":True}),
   ("Every {26th|twenty-sixth} of November, Kurien's birthday, India marks National Milk Day.",
    {"t":"timeline","head":"The White Revolution","items":[["1965","NDDB created"],["1970","Operation Flood"],["Today","No. 1 in the world"]],"hi":1}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b03_isro104", "music": "sitarflute.mp3", "moff": 170, "title": "104 Satellites, One Rocket", "pillar": "Space",
  "scenes": [
   ("One Indian rocket carried one hundred and four satellites into space in a single launch.",
    {"t":"big","text":"104","sub":"satellites, one rocket","count":104}),
   ("It lifted off from Sriharikota on the {15th|fifteenth} of February, {2017|twenty seventeen}.",
    {"t":"map","box":INDIA,"pins":[[80.23,13.72,"Sriharikota · 15 Feb 2017"]],"hl":["IND"]}),
   ("The rocket was ISRO's {PSLV-C37|P S L V C thirty-seven}, and its main passenger was a Cartosat-2 series satellite.",
    {"t":"icon","icon":"satellite","head":"PSLV-C37","sub":"main payload: Cartosat-2 series"}),
   ("One hundred and one satellites belonged to foreign customers, ninety-six of them from the United States.",
    {"t":"bars","items":[["USA",96],["5 other nations",5],["India",3]],"head":"Who rode on PSLV-C37","unit":"","source":"ISRO"}),
   ("All of them reached orbit in under half an hour.",
    {"t":"icon","icon":"clock","head":"Under 30 minutes","sub":"launch to last satellite","tr":"iris"}),
   ("It was a world record for satellites launched on a single rocket at the time.",
    {"t":"timeline","head":"ISRO's record day","items":[["09:28","Lift-off"],["16 min","Orbit reached"],["~29 min","104th satellite out"]],"hi":2}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b03_saragarhi", "era": "british", "music": "sitar.mp3", "moff": 170, "title": "21 Against Thousands", "pillar": "History",
  "scenes": [
   ("Twenty-one soldiers faced an estimated ten thousand attackers, and not one of them surrendered.",
    {"t":"big","text":"21","sub":"soldiers held the post","count":21}),
   ("On the {12th|twelfth} of September, {1897|eighteen ninety-seven}, tribesmen attacked Saragarhi, a signal post on the Samana Range.",
    {"t":"map","box":[60,90,18,40],"pins":[[70.95,33.55,"Saragarhi · Samana Range"]],"hl":["IND"]}),
   ("The post was held by twenty-one Sikh soldiers of the {36th|thirty-sixth} Sikhs, led by Havildar Ishar Singh.",
    {"t":"icon","icon":"sword","head":"36th Sikhs","sub":"led by Havildar Ishar Singh"}),
   ("Against them came an estimated ten thousand or more Afridi and Orakzai tribesmen.",
    {"t":"big","text":"10,000+","sub":"attackers (estimated)","count":10000}),
   ("Signaller Gurmukh Singh flashed the news to Fort Lockhart by heliograph until the very end.",
    {"t":"icon","icon":"sun","head":"Heliograph","sub":"messages to Fort Lockhart","tr":"wipe"}),
   ("All twenty-one received the Indian Order of Merit, and the Sikh Regiment still marks Saragarhi Day every {12th|twelfth} of September.",
    {"t":"timeline","head":"Saragarhi","items":[["1897","The last stand"],["After","21 Orders of Merit"],["Today","Saragarhi Day, 12 Sept"]],"hi":0}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b03_chess", "era": "akhand", "music": "flute.mp3", "moff": 115, "title": "Chess Was Born in India", "pillar": "Culture",
  "scenes": [
   ("The game of chess began in India.",
    {"t":"icon","icon":"chess","head":"Chaturanga","sub":"the ancestor of chess"}),
   ("Its ancestor, chaturanga, is first clearly mentioned in north India in the Gupta era, around the sixth century.",
    {"t":"map","box":INDIA,"pins":[[80.0,26.0,"Gupta-era north India"]],"hl":["IND"]}),
   ("Chaturanga means four limbs: the four parts of an ancient Indian army.",
    {"t":"icon","icon":"sword","head":"\"Four limbs\"","sub":"of an ancient army"}),
   ("Infantry, cavalry, elephants and chariots became the pieces of the game.",
    {"t":"timeline","head":"Army to game","items":[["Infantry","Pawns"],["Cavalry","Knights"],["Elephants","Bishops"],["Chariots","Rooks"]],"hi":2,"tr":"slide"}),
   ("It was played on an eight by eight board called the ashtapada.",
    {"t":"big","text":"8 × 8","sub":"the ashtapada board","small":True}),
   ("From India it went to Persia as shatranj, and from there to the Arab world and Europe.",
    {"t":"map","box":[-12,100,5,58],"pins":[[80,25,"India",-1],[52.5,32.5,"Persia · shatranj",-1],[2.35,48.86,"Europe",1]],"hl":["IND"],"route":[[80,25],[52.5,32.5],[35,33],[2.35,48.86]]}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b03_patel", "music": "traditional.mp3", "moff": 60, "title": "562 Kingdoms, One India", "pillar": "Independence",
  "scenes": [
   ("In {1947|nineteen forty-seven}, India was not one piece. More than five hundred and sixty princely states had their own rulers.",
    {"t":"big","text":"562","sub":"princely states in 1947","count":562}),
   ("Home Minister Sardar Vallabhbhai Patel took on the job of uniting them.",
    {"t":"icon","icon":"seal","head":"Sardar Patel","sub":"Home Minister, States Ministry"}),
   ("With his secretary V. P. Menon, he persuaded rulers to sign the Instrument of Accession.",
    {"t":"icon","icon":"scroll","head":"Instrument of Accession","sub":"drafted by V. P. Menon"}),
   ("Almost all of them joined India, while Junagadh, Kashmir and Hyderabad took longer.",
    {"t":"map","box":INDIA,"pins":[[70.46,21.52,"Junagadh"],[74.8,34.08,"Kashmir"],[78.47,17.38,"Hyderabad"]],"hl":["IND"],"hl2":["PAK","BGD"]}),
   ("By September {1948|nineteen forty-eight}, Hyderabad too had joined India.",
    {"t":"timeline","head":"One India","items":[["Aug 1947","Most states join"],["Oct 1947","Kashmir accedes"],["Feb 1948","Junagadh votes"],["Sep 1948","Hyderabad joins"]],"hi":3}),
   ("He is remembered as the Iron Man of India, and his Statue of Unity, about one hundred and eighty-two metres tall, is the tallest in the world.",
    {"t":"big","text":"182 m","sub":"Statue of Unity, Gujarat","small":True}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
]

# ---- cover banner (first frame) and post texts ----
COVERS = {
 "b03_ashoka": ("ONE WAR CHANGED", "AN EMPEROR"),
 "b03_raman": ("WHY IS THE", "SEA BLUE?"),
 "b03_milk": ("1/4 OF THE", "WORLD'S MILK"),
 "b03_isro104": ("104 SATELLITES", "ONE ROCKET"),
 "b03_saragarhi": ("21 SOLDIERS", "VS THOUSANDS"),
 "b03_chess": ("CHESS WAS BORN", "IN INDIA"),
 "b03_patel": ("562 KINGDOMS", "ONE INDIA"),
}
for _r in REELS: _r["cover"] = COVERS[_r["id"]]

FOLLOW = "Follow Chronicles of Bharat for more stories from India's history."
POSTS = {
 "b03_ashoka": dict(
  yt_title="The War That Changed Emperor Ashoka ⚔️ #shorts #history #india",
  yt_desc="Around 261 BCE Ashoka conquered Kalinga, in today's Odisha. His own Rock Edict 13 records 100,000 killed and 150,000 deported, and his deep remorse; he turned to Buddhism and dhamma.\n\n"+FOLLOW+"\n\n#Ashoka #Kalinga #Maurya #India #Bharat #IndianHistory #Shorts",
  ig="One war changed an emperor forever. ⚔️\nAfter Kalinga, Ashoka wrote of his deep remorse and turned to dhamma.\nCould a leader do this today? 👇\n#ashoka #kalinga #india #bharat #indianhistory",
  tt_title="The war that made Emperor Ashoka give up conquest"),
 "b03_raman": dict(
  yt_title="Why Is the Sea Blue? The Question That Won a Nobel 🔬 #shorts #india",
  yt_desc="On a 1921 voyage C. V. Raman questioned why the sea is blue. On 28 February 1928 in Calcutta he discovered the Raman effect, and in 1930 won India's first Nobel Prize in science.\n\n"+FOLLOW+"\n\n#CVRaman #RamanEffect #NobelPrize #India #Bharat #Science #Shorts",
  ig="Why is the sea blue? One question led to a Nobel Prize. 🔬\nC. V. Raman discovered the Raman effect on 28 Feb 1928.\nDid you know National Science Day is for him? 👇\n#cvraman #science #nobelprize #india #bharat",
  tt_title="Why is the sea blue? The question that won C. V. Raman a Nobel"),
 "b03_milk": dict(
  yt_title="How India Became the World's Biggest Milk Producer 🥛 #shorts #india",
  yt_desc="Operation Flood, launched in 1970 under the NDDB led by Verghese Kurien, built on Amul's cooperatives in Anand, Gujarat. India now produces about a quarter of the world's milk: 239 million tonnes in 2023-24.\n\n"+FOLLOW+"\n\n#OperationFlood #Amul #VergheseKurien #India #Bharat #WhiteRevolution #Shorts",
  ig="About 1 in 4 glasses of milk in the world comes from India. 🥛\nOperation Flood (1970) and Amul's cooperatives made it happen.\nAmul or homemade? 👇\n#amul #operationflood #whiterevolution #india #bharat",
  tt_title="How India became the world's biggest milk producer"),
 "b03_isro104": dict(
  yt_title="104 Satellites on One Rocket: ISRO's Record 🚀 #shorts #isro #india",
  yt_desc="On 15 February 2017, ISRO's PSLV-C37 lifted off from Sriharikota with 104 satellites, 101 of them for foreign customers (96 from the USA), a world record at the time.\n\n"+FOLLOW+"\n\n#ISRO #PSLV #Satellites #India #Bharat #Space #Shorts",
  ig="104 satellites. One rocket. One launch. 🚀\nISRO's PSLV-C37 set a world record on 15 Feb 2017.\nWhat should ISRO launch next? 👇\n#isro #pslv #space #india #bharat",
  tt_title="104 satellites on one rocket: ISRO's world record launch"),
 "b03_saragarhi": dict(
  yt_title="21 Soldiers vs Thousands: The Battle of Saragarhi ⚔️ #shorts #india",
  yt_desc="On 12 September 1897, 21 soldiers of the 36th Sikhs led by Havildar Ishar Singh held the Saragarhi signal post against an estimated 10,000 or more tribesmen. All 21 received the Indian Order of Merit.\n\n"+FOLLOW+"\n\n#Saragarhi #SikhRegiment #IndianHistory #India #Bharat #Bravery #Shorts",
  ig="21 soldiers. Thousands of attackers. No surrender. ⚔️\nSaragarhi, 12 September 1897: the last stand of the 36th Sikhs.\nHad you heard this story? 👇\n#saragarhi #sikhregiment #indianhistory #india #bharat",
  tt_title="21 soldiers against thousands: the Battle of Saragarhi, 1897"),
 "b03_chess": dict(
  yt_title="Chess Was Born in India ♟️ #shorts #chess #india",
  yt_desc="Chess descends from chaturanga, first clearly recorded in Gupta-era north India around the 6th century. Its pieces came from the four parts of an army; it travelled to Persia as shatranj and on to Europe.\n\n"+FOLLOW+"\n\n#Chess #Chaturanga #India #Bharat #IndianHistory #Shorts",
  ig="Every chess game began in India. ♟️\nChaturanga's four 'limbs' were an army: infantry, cavalry, elephants, chariots.\nDo you play chess? 👇\n#chess #chaturanga #india #bharat #indianhistory",
  tt_title="Chess was born in India: the story of chaturanga"),
 "b03_patel": dict(
  yt_title="562 Kingdoms Became One India 🇮🇳 #shorts #sardarpatel #india",
  yt_desc="In 1947, 562 princely states had their own rulers. Sardar Patel and V. P. Menon brought them into India through the Instrument of Accession; Hyderabad joined in September 1948.\n\n"+FOLLOW+"\n\n#SardarPatel #IronManOfIndia #StatueOfUnity #India #Bharat #IndianHistory #Shorts",
  ig="562 kingdoms. One India. 🇮🇳\nSardar Patel united the princely states between 1947 and 1948.\nHave you seen the Statue of Unity? 👇\n#sardarpatel #statueofunity #india #bharat #indianhistory",
  tt_title="How Sardar Patel turned 562 kingdoms into one India"),
}
