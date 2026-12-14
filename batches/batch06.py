# Chronicles of Bharat — batch 6 (run 2026-12-14)
# Text syntax: {display|spoken} shows the left part in captions and speaks the right part.
# Sources (checked 2026-12-14):
#  b06_bhagat: Encyclopedia of India via encyclopedia.com "Singh, Bhagat" (born Banga, Lyallpur district, now Pakistan, 1907; two bombs and
#              hundreds of leaflets into the Central Legislative Assembly 8 Apr 1929; hanged in Lahore Jail 23 Mar 1931 with Sukh Dev and
#              Rajguru; "Only twenty-three years old"); Encyclopaedia of Sikhism (learnpunjabi.org) (lathi blows to Lajpat Rai Oct 1928,
#              died a fortnight later; leaflets to "make the deaf hear"; no one seriously injured; promptly taken into custody);
#              LiveLaw 18 Mar 2026 (bombs "intentionally non-lethal"; Saunders shot 17 Dec 1928; executed 23 Mar 1931);
#              AIR newsonair 28 Sep 2026 (born 1907 in Banga, Lyallpur, "Shaheed-e-Azam"). Birth day (27 vs 28 Sep) differs -> year only.
#  b06_sindhudurg: Wikipedia "Sindhudurg Fort" (Shivaji, 1664-1667, foundation stone 25 Nov 1664, Kurte/Khurte island off Malvan, 48 acres,
#              ~3 km rampart, 30 ft high 12 ft thick, against European traders and the Siddis of Janjira, ASI protected, part of UNESCO
#              "Maratha Military Landscapes of India" 2025); Maharashtra Tourism (Shivaji, 1664, about three years, 48 acres, 30 x 12 ft walls).
#  b06_slv3: ISRO "SLV" page (all solid four-stage, 17 t, 22 m; first flight Aug 1979 only partially successful; 18 Jul 1980 from SHAR, RS-1
#              in orbit); ISRO RS-1 page (35 kg, 18 Jul 1980); Wikipedia "Satellite Launch Vehicle" (Kalam project director; E1 10 Aug 1979
#              failed to reach orbit; D2 17 Apr 1983 success). "Sixth nation" (ISRO) vs "7th" (Wikipedia) conflict -> no ordinal used.
#  b06_diamonds: Wikipedia "Diamond mining in India" (India the only place diamonds were mined until Brazil 1726; Krishna river belt from
#              Kollur to Paritala source of Koh-i-Noor, Hope, Regent ...; Tavernier 1665 estimated ~60,000 miners); Wikipedia "Golconda
#              diamonds" (Golconda, west Hyderabad, trading centre; Brazil post-1730); GIA reading list (known in India for more than 3000
#              years; India main supplier until Brazil in the early 1700s; Tavernier six visits 1630-1668). Brazil year differs -> "early 1700s".
#  b06_dabbawala: Wikipedia "Dabbawala" (1890, Mahadeo Havaji Bachche, about a hundred men; 4,500-5,000 dabbawalas; 175,000-200,000 boxes a
#              day; colour coding; bicycles and trains; Forbes 1998; six-sigma / error-rate claims contested -> not used);
#              Atlas Obscura 2018 (close to 5,000 dabbawalas, 200,000 lunches a day, started 1890).
#  b06_kumbh: UNESCO ICH "Kumbh Mela" (inscribed 2017, "largest peaceful congregation of pilgrims on earth", Allahabad, Haridwar, Ujjain,
#              Nasik); PIB Maha Kumbh 2025 report (13 Jan - 26 Feb 2025; expected 45 crore, "66 crores+" by the concluding day; rivers
#              Ganges, Shipra, Godavari, confluence of Ganges, Yamuna and mythical Sarasvati at Prayagraj).
#  b06_candy: Oxford Companion to Sugar and Sweets "Indian beginnings" (ckbk) ("The history of candy begins in India, where sugar was first
#              refined from cane sap"; by 100 CE sarkara = hard sugar crystals; khanda = broken piece); Wikipedia "Candy" (khanda; Persians
#              then Greeks, 6th-4th c. BCE, "reeds that produce honey without bees") and "Rock candy" (late 13th c., Old French çucre candi
#              <- Arabic qandi <- Persian qand <- "probably" Sanskrit khanda); Saturday Evening Post 2025 and Slurrp (sugar <- sharkara via
#              Persian shakar, Arabic sukkar). Candy link worded "most likely".

INDIA = [67, 98, 6, 37]
SOUTH_ASIA = [62, 98, 4, 37]

REELS = [
{ "id": "b06_bhagat", "era": "british", "music": "flute.mp3", "moff": 60, "title": "Make the Deaf Hear", "pillar": "Freedom struggle",
  "scenes": [
   ("He gave his life for India at just twenty-three, and India still calls him Shaheed-e-Azam.",
    {"t":"icon","icon":"walk","head":"Bhagat Singh","sub":"1907 – 1931"}),
   ("Bhagat Singh was born in {1907|nineteen-oh-seven}, in the village of Banga, in Lyallpur district, now in Pakistan.",
    {"t":"map","box":[66,90,20,36],"pins":[[73.40,31.37,"Banga · Lyallpur",1],[77.21,28.61,"Delhi",2]],"hl":["IND"]}),
   ("In {1928|nineteen twenty-eight}, Lala Lajpat Rai died weeks after a police lathi charge, and the young revolutionaries vowed revenge.",
    {"t":"icon","icon":"seal","head":"Lala Lajpat Rai","sub":"died November 1928"}),
   ("On the {8th|eighth} of April, {1929|nineteen twenty-nine}, he and Batukeshwar Dutt threw two bombs into the Central Legislative Assembly in Delhi.",
    {"t":"icon","icon":"scroll","head":"8 April 1929","sub":"Central Legislative Assembly","tr":"wipe"}),
   ("The bombs were meant to make the deaf hear, not to kill, and no one was seriously hurt.",
    {"t":"icon","icon":"mic","head":"Make the deaf hear","sub":"leaflets, not killings"}),
   ("They did not run. Both were taken into custody right there.",
    {"t":"big","text":"2","sub":"young men who chose arrest","count":2}),
   ("On the {23rd|twenty-third} of March, {1931|nineteen thirty-one}, he was hanged in Lahore Jail, with Rajguru and Sukhdev.",
    {"t":"timeline","head":"Bhagat Singh","items":[["1907","Born"],["1928","Lajpat Rai dies"],["1929","Assembly bombs"],["1931","Martyred"]],"hi":3}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b06_sindhudurg", "era": "akhand", "music": "traditional.mp3", "moff": 115, "title": "Shivaji's Fort in the Sea", "pillar": "Empires",
  "scenes": [
   ("Chhatrapati Shivaji Maharaj built a fortress right in the sea, to guard the Konkan coast.",
    {"t":"icon","icon":"fort","head":"Sindhudurg","sub":"the sea fort"}),
   ("Sindhudurg stands on Kurte island, just off Malvan, in today's Maharashtra.",
    {"t":"map","box":INDIA,"pins":[[73.46,16.04,"Sindhudurg · Malvan"]],"hl":["IND"]}),
   ("Its foundation stone was laid on the {25th|twenty-fifth} of November, {1664|sixteen sixty-four}.",
    {"t":"icon","icon":"seal","head":"25 November 1664","sub":"the foundation stone"}),
   ("It took about three years to build, and covers some forty-eight acres.",
    {"t":"big","text":"48","sub":"acres on an island","count":48,"tr":"zoom"}),
   ("Its ramparts run about three kilometres, nine metres high and almost four metres thick.",
    {"t":"big","text":"3 km","sub":"of sea walls, 9 m high","small":True}),
   ("It was built to counter European traders and the Siddis of Janjira at sea.",
    {"t":"icon","icon":"ship","head":"Guarding the coast","sub":"against Europeans and the Siddis"}),
   ("In {2025|twenty twenty-five}, it became part of a UNESCO World Heritage Site: the Maratha Military Landscapes of India.",
    {"t":"timeline","head":"Sindhudurg","items":[["1664","Foundation"],["1667","Completed"],["2025","UNESCO site"]],"hi":2}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b06_slv3", "music": "sitarflute.mp3", "moff": 5, "title": "Kalam's First Rocket", "pillar": "Space",
  "scenes": [
   ("In {1980|nineteen eighty}, India put a satellite into orbit with a rocket it built itself.",
    {"t":"icon","icon":"rocket","head":"SLV-3","sub":"India's first satellite launcher"}),
   ("The project director of that rocket, SLV-3, was a young engineer named A. P. J. Abdul Kalam.",
    {"t":"icon","icon":"atom","head":"A. P. J. Abdul Kalam","sub":"project director, SLV-3"}),
   ("Its first flight, in August {1979|nineteen seventy-nine}, failed to reach orbit.",
    {"t":"icon","icon":"clock","head":"August 1979","sub":"the first attempt fails","tr":"wipe"}),
   ("On the {18th|eighteenth} of July, {1980|nineteen eighty}, it lifted off again from Sriharikota.",
    {"t":"map","box":INDIA,"pins":[[80.23,13.72,"Sriharikota"]],"hl":["IND"]}),
   ("SLV-3 was twenty-two metres tall, weighed seventeen tonnes, and had four solid-fuel stages.",
    {"t":"big","text":"22 m","sub":"17 tonnes · 4 solid stages","small":True}),
   ("It placed the thirty-five kilogram Rohini satellite into orbit.",
    {"t":"icon","icon":"satellite","head":"Rohini RS-1","sub":"35 kg, 18 July 1980","tr":"iris"}),
   ("With it, India joined the small club of nations that can launch their own satellites.",
    {"t":"timeline","head":"SLV-3","items":[["1979","First try"],["1980","Rohini in orbit"],["1983","Second success"]],"hi":1}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b06_diamonds", "era": "akhand", "music": "sitar.mp3", "moff": 170, "title": "Where Diamonds Came From", "pillar": "Economy",
  "scenes": [
   ("For centuries, almost every diamond in the world came from India.",
    {"t":"icon","icon":"diamond","head":"India's diamonds","sub":"the world's first source"}),
   ("Diamonds have been known and prized in India for more than three thousand years.",
    {"t":"big","text":"3,000+","sub":"years of Indian diamonds","small":True}),
   ("The richest mines lay along the Krishna river, like Kollur, and the gems were traded at Golconda, near Hyderabad.",
    {"t":"map","box":[72,88,12,24],"pins":[[80.03,16.70,"Kollur mine",2],[78.40,17.38,"Golconda",1]],"hl":["IND"]}),
   ("Legendary stones like the Koh-i-Noor, the Hope and the Regent are linked to these mines.",
    {"t":"icon","icon":"diamond","head":"Koh-i-Noor · Hope · Regent","sub":"from the Krishna river mines","tr":"iris"}),
   ("In {1665|sixteen sixty-five}, the French traveller Tavernier estimated sixty thousand people were digging there.",
    {"t":"big","text":"60,000","sub":"miners, Tavernier's estimate (1665)","small":True}),
   ("India stayed the world's main source until diamonds were found in Brazil, in the early {1700s|seventeen hundreds}.",
    {"t":"timeline","head":"Diamonds","items":[["3,000+ yrs","Known in India"],["1665","Tavernier's visit"],["early 1700s","Found in Brazil"]],"hi":0}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b06_dabbawala", "music": "traditional.mp3", "moff": 5, "title": "Mumbai's Lunch Network", "pillar": "Economy",
  "scenes": [
   ("Every working day, around two lakh home-cooked lunches criss-cross Mumbai, carried by hand.",
    {"t":"icon","icon":"tiffin","head":"Dabbawalas","sub":"Mumbai's lunch carriers"}),
   ("It began in {1890|eighteen ninety}, when Mahadeo Havaji Bachche started a lunch service in Bombay with about a hundred men.",
    {"t":"icon","icon":"seal","head":"1890","sub":"Mahadeo Havaji Bachche"}),
   ("Today, close to five thousand dabbawalas do the job.",
    {"t":"bars","items":[["1890",100],["Today",5000]],"head":"Dabbawalas","unit":"","dec":0,"source":"Wikipedia / Atlas Obscura"}),
   ("The tiffins move across the city by bicycle and on Mumbai's local trains.",
    {"t":"map","box":INDIA,"pins":[[72.88,19.08,"Mumbai"]],"hl":["IND"]}),
   ("Each box is marked with colours and numbers that code where it starts and where it must go.",
    {"t":"icon","icon":"tiffin","head":"Colour codes","sub":"start station · destination","tr":"wipe"}),
   ("A {1998|nineteen ninety-eight} article in Forbes magazine made their system famous around the world.",
    {"t":"icon","icon":"globe","head":"Forbes, 1998","sub":"famous worldwide"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b06_kumbh", "music": "sitar.mp3", "moff": 5, "title": "The Largest Gathering", "pillar": "Culture",
  "scenes": [
   ("UNESCO calls it the largest peaceful gathering of pilgrims on Earth.",
    {"t":"icon","icon":"temple","head":"Kumbh Mela","sub":"pilgrims by the millions"}),
   ("The Kumbh Mela rotates between four holy cities: Prayagraj, Haridwar, Ujjain and Nashik.",
    {"t":"map","box":INDIA,"pins":[[81.85,25.44,"Prayagraj",2],[78.16,29.95,"Haridwar",2],[75.78,23.18,"Ujjain",1],[73.79,20.00,"Nashik",1]],"hl":["IND"]}),
   ("Pilgrims bathe in sacred rivers, from the Ganga to the Shipra and the Godavari.",
    {"t":"icon","icon":"sunrise","head":"The holy dip","sub":"Ganga · Shipra · Godavari"}),
   ("At Prayagraj, they bathe where the Ganga meets the Yamuna, and by tradition the hidden Saraswati.",
    {"t":"icon","icon":"earth","head":"Triveni Sangam","sub":"Ganga · Yamuna · Saraswati","tr":"iris"}),
   ("In {2017|twenty seventeen}, UNESCO added it to the Intangible Cultural Heritage of Humanity.",
    {"t":"icon","icon":"seal","head":"UNESCO 2017","sub":"Intangible Cultural Heritage"}),
   ("At the {2025|twenty twenty-five} Maha Kumbh, officials expected forty-five crore pilgrims in forty-five days. Over sixty-six crore came.",
    {"t":"bars","items":[["Expected",45],["Actual",66]],"head":"Maha Kumbh 2025 (crore)","unit":"","dec":0,"source":"PIB, Govt. of India"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b06_candy", "era": "akhand", "music": "flute.mp3", "moff": 170, "title": "Candy Came From India", "pillar": "Ancient science",
  "scenes": [
   ("The words sugar and candy both began in India.",
    {"t":"icon","icon":"cane","head":"Sugar & candy","sub":"words born in India"}),
   ("Historians say sugar was first refined from sugarcane in India.",
    {"t":"map","box":INDIA,"pins":[],"hl":["IND"]}),
   ("Persians, and then Greeks, wrote of Indian reeds that make honey without bees.",
    {"t":"icon","icon":"cane","head":"Honey without bees","sub":"6th – 4th century BCE","tr":"wipe"}),
   ("By {100|one hundred} {CE|C E}, Sanskrit called hard sugar crystals sharkara, the word that became sugar.",
    {"t":"icon","icon":"scroll","head":"sharkara → sugar","sub":"via shakar, sukkar, sucre"}),
   ("Rougher broken pieces were called khanda, most likely the root of the word candy.",
    {"t":"icon","icon":"crucible","head":"khanda → candy","sub":"a broken piece of sugar"}),
   ("Khanda became Persian qand, Arabic qandi, French sucre candi, and finally candy.",
    {"t":"timeline","head":"The word's journey","items":[["Sanskrit","khanda"],["Persian","qand"],["Arabic","qandi"],["French","sucre candi"],["English","candy"]],"hi":0}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
]

# ---- cover banner (first frame) and post texts ----
COVERS = {
 "b06_bhagat": ("MAKE THE", "DEAF HEAR"),
 "b06_sindhudurg": ("A FORT BUILT", "IN THE SEA"),
 "b06_slv3": ("KALAM'S FIRST", "ROCKET"),
 "b06_diamonds": ("EVERY DIAMOND", "WAS INDIAN"),
 "b06_dabbawala": ("2 LAKH LUNCHES", "EVERY DAY"),
 "b06_kumbh": ("66 CRORE", "PILGRIMS"),
 "b06_candy": ("CANDY CAME", "FROM INDIA"),
}
for _r in REELS: _r["cover"] = COVERS[_r["id"]]

FOLLOW = "Follow Chronicles of Bharat for more stories from India's history."
POSTS = {
 "b06_bhagat": dict(
  yt_title="Bhagat Singh: Bombs Meant to Make the Deaf Hear ✊ #shorts #india",
  yt_desc="On 8 April 1929 Bhagat Singh and Batukeshwar Dutt threw two non-lethal bombs and leaflets into the Central Legislative Assembly in Delhi and courted arrest. He was hanged in Lahore Jail on 23 March 1931 with Rajguru and Sukhdev, aged just 23.\n\n"+FOLLOW+"\n\n#BhagatSingh #FreedomStruggle #ShaheedDiwas #India #Bharat #IndianHistory #Shorts",
  ig="He was only 23. ✊\nBhagat Singh's 1929 Assembly bombs were meant to make the deaf hear, not to kill.\nWhat does his story mean to you? 👇\n#bhagatsingh #freedomstruggle #india #bharat #indianhistory",
  tt_title="Bhagat Singh threw bombs that were meant to make the deaf hear, not to kill"),
 "b06_sindhudurg": dict(
  yt_title="Shivaji Maharaj Built a Fort in the Sea 🌊 #shorts #shivaji",
  yt_desc="Sindhudurg, on Kurte island off Malvan, was begun by Chhatrapati Shivaji Maharaj on 25 November 1664 to guard the Konkan coast. Its 3 km ramparts enclose about 48 acres, and since 2025 it is part of the UNESCO Maratha Military Landscapes of India.\n\n"+FOLLOW+"\n\n#Sindhudurg #Shivaji #Maratha #Maharashtra #India #Bharat #Shorts",
  ig="A fortress built right in the sea. 🌊\nShivaji Maharaj laid Sindhudurg's foundation stone in 1664.\nWhich Maratha fort have you visited? 👇\n#sindhudurg #shivaji #maratha #maharashtra #india",
  tt_title="Shivaji Maharaj built Sindhudurg, a fortress right in the sea"),
 "b06_slv3": dict(
  yt_title="Kalam's First Rocket: SLV-3 and Rohini, 1980 🚀 #shorts #isro",
  yt_desc="On 18 July 1980 India's SLV-3, led by project director A. P. J. Abdul Kalam, placed the 35 kg Rohini satellite into orbit from Sriharikota. The first attempt in August 1979 had failed.\n\n"+FOLLOW+"\n\n#APJAbdulKalam #ISRO #SLV3 #Space #India #Bharat #Shorts",
  ig="The first time India launched its own satellite. 🚀\nSLV-3, led by A. P. J. Abdul Kalam, put Rohini in orbit on 18 July 1980.\nWhat's your favourite Kalam quote? 👇\n#kalam #isro #space #india #bharat",
  tt_title="Kalam's SLV-3: the first time India launched its own satellite"),
 "b06_diamonds": dict(
  yt_title="For Centuries, Almost Every Diamond Came From India 💎 #shorts",
  yt_desc="Diamonds have been known in India for more than 3,000 years, and the Krishna river mines like Kollur, traded through Golconda, are linked to the Koh-i-Noor, Hope and Regent. India stayed the world's main source until Brazil's finds in the early 1700s.\n\n"+FOLLOW+"\n\n#Golconda #KohINoor #Diamonds #India #Bharat #IndianHistory #Shorts",
  ig="Almost every diamond in the world once came from India. 💎\nThe Koh-i-Noor and the Hope are linked to the Krishna river mines.\nDid you know this? 👇\n#golconda #kohinoor #diamonds #india #bharat",
  tt_title="For centuries almost every diamond in the world came from India"),
 "b06_dabbawala": dict(
  yt_title="Mumbai's Dabbawalas: 2 Lakh Lunches a Day 🍱 #shorts #mumbai",
  yt_desc="Since 1890, Mumbai's dabbawalas have carried home-cooked lunches across the city by bicycle and local train. Close to 5,000 of them move around two lakh tiffins every working day using a colour-and-number code.\n\n"+FOLLOW+"\n\n#Dabbawala #Mumbai #Logistics #India #Bharat #Shorts",
  ig="Two lakh lunches, every day, carried by hand. 🍱\nMumbai's dabbawalas have run since 1890.\nHave you seen them at work? 👇\n#dabbawala #mumbai #mumbailocal #india #bharat",
  tt_title="Mumbai's dabbawalas carry around two lakh lunches every day, since 1890"),
 "b06_kumbh": dict(
  yt_title="Kumbh Mela: The Largest Gathering on Earth 🙏 #shorts #kumbh",
  yt_desc="UNESCO calls the Kumbh Mela the largest peaceful congregation of pilgrims on Earth and listed it as Intangible Cultural Heritage in 2017. At the 2025 Maha Kumbh in Prayagraj, government figures put the holy dips at over 66 crore in 45 days.\n\n"+FOLLOW+"\n\n#KumbhMela #MahaKumbh #Prayagraj #India #Bharat #Culture #Shorts",
  ig="The largest peaceful gathering of pilgrims on Earth. 🙏\nOver 66 crore took a holy dip at the 2025 Maha Kumbh, per government figures.\nHave you been to a Kumbh? 👇\n#kumbhmela #mahakumbh #prayagraj #india #bharat",
  tt_title="Kumbh Mela: UNESCO calls it the largest peaceful gathering of pilgrims on Earth"),
 "b06_candy": dict(
  yt_title="The Words Sugar and Candy Came From India 🍬 #shorts #india",
  yt_desc="Sugar was first refined from cane in India: Sanskrit sharkara became sugar, and khanda, a piece of sugar, most likely became candy, via Persian qand, Arabic qandi and French sucre candi.\n\n"+FOLLOW+"\n\n#Sugar #Candy #Sanskrit #Etymology #India #Bharat #Shorts",
  ig="Every time you say candy, you're speaking a bit of Sanskrit. 🍬\nKhanda → qand → qandi → sucre candi → candy.\nWhich word origin surprised you most? 👇\n#sanskrit #etymology #sugar #india #bharat",
  tt_title="The words sugar and candy both began in India"),
}
