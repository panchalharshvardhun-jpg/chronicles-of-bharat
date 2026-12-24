# Chronicles of Bharat — batch 10 (2026-12-24, automatic run).
# Sources:
#  b10_cotton: Moulherat, Tengberg, Haquet, Mille, J. Archaeological Science 29 (2002) p.1399, via harappa.com (cotton fibres in a copper bead,
#   Neolithic burial at Mehrgarh, 6th millennium BC; cotton string at Shahi Tump; Mohenjo-daro cotton fabric preserved on a silver vessel,
#   Marshall 1931); Discover 2003 ("oldest known cotton fibers", 8,500-year-old skeleton); ThePrint 2023 ("earliest known example of cotton in
#   the Old World"). Calico: Etymonline (1530s, from Calicut, modern Kozhikode, where Europeans first obtained it); Merriam-Webster (from Calicut).
#   Avoided: exact year of the bead, Tel Tsaf 5200 BCE claim, Harappan cotton exports to Mesopotamia/Egypt (single source), "first to domesticate".
#  b10_chandragupta: EBSCO Research Starters (Chrissanthos 2024: defeated Dhanananda c. 321 BCE, capital Pataliputra (Patna); Arthashastra
#   "supposedly, at least in part" by Kautilya, much perhaps later; 305 treaty, Seleucus gave up Gedrosia and Arachosia, Chandragupta gave
#   500 war elephants; Megasthenes at Pataliputra c. 300; Jain tradition: abdicated, Jain monastery in Karnataka); historyofwar.org (Rickard 2010:
#   cession of Paropamisadae (Kabul), Aria, Arachosia (Kandahar), part of Gedrosia; empire up to the Hindu Kush; Jain tradition);
#   World History Encyclopedia (305 BCE treaty, 500 war elephants). Avoided: "first empire of India", army sizes, battle details, marriage alliance.
#  b10_lakshmibai: Wikipedia "Rani of Jhansi" (born Manikarnika in Varanasi; Gangadhar Rao died Nov 1853; Doctrine of Lapse, Dalhousie,
#   Jhansi lapsed May 1854; Hugh Rose besieged Jhansi from 22 March 1858, assault 3 April; escape with Damodar Rao tied to her; Kalpi; Gwalior
#   taken by the rebels after the Gwalior troops changed sides; died fighting 17/18 June 1858 near Gwalior; Rose: "best and bravest of the rebels");
#   HistoryNet (Toler 2006: adopted son lashed to her back, escaped the fort the night before the final assault; killed at Kotah-ki-Serai dressed
#   in male attire; Rose: "bravest and best military leader of the rebels"); National Geographic 2020. Avoided: birth year (1827 vs 1835),
#   exact death day (17 vs 18 June), "Main apni Jhansi nahi doongi" (traditional, possibly from a 1946 novel), her role in the June 1857 killings.
#  b10_population: UN DESA press release and Policy Brief 153 (24 April 2023): India expected to reach 1,425,775,850 by end of April 2023,
#   matching then surpassing mainland China; China peaked at 1.426 billion in 2022 and began to fall; India's peak around 2064; fertility 2022
#   China 1.2, India 2.0; India's adults 25-64 exceed under-25s by around 20%; UN News 24 April 2023.
REELS = [
{ "id": "b10_cotton", "era": "akhand", "music": "sitarflute.mp3", "moff": 5, "title": "India's Ancient Cotton", "pillar": "Ancient science", "theme": "saffron",
  "scenes": [
   ("The cotton in your T-shirt has a story that begins in ancient India.",
    {"t":"icon","icon":"loom","head":"Cotton","sub":"a gift of the subcontinent"}),
   ("At Mehrgarh, archaeologists found cotton threads preserved inside a copper bead from a grave.",
    {"t":"map","box":[62,98,4,37],"pins":[[67.6,29.4,"Mehrgarh"]],"hl":["IND"],"tr":"iris"}),
   ("They date to the sixth millennium {BCE|B C E}, the oldest known cotton in the Old World.",
    {"t":"big","text":"7,000+","sub":"years old: cotton fibres from Mehrgarh","count":7000,"tr":"zoom"}),
   ("Later, at Mohenjo-daro, scraps of cotton cloth survived, stuck to a silver vessel.",
    {"t":"icon","icon":"city","head":"Mohenjo-daro","sub":"cotton cloth on a silver vessel","tr":"wipe"}),
   ("From a single bead to a great city, cotton became part of Indian life.",
    {"t":"timeline","head":"Cotton's oldest traces","items":[["6th mill. BCE","Mehrgarh bead"],["4th mill. BCE","Shahi Tump"],["3rd mill. BCE","Mohenjo-daro"]],"hi":0,"tr":"slide"}),
   ("Thousands of years later, Europeans bought cotton cloth at Calicut, and named it calico.",
    {"t":"icon","icon":"ship","head":"Calico","sub":"named after Calicut, Kerala","tr":"fade"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
{ "id": "b10_chandragupta", "era": "akhand", "music": "traditional.mp3", "moff": 115, "title": "Chandragupta Maurya", "pillar": "Empires", "theme": "crimson",
  "scenes": [
   ("Around {321 BCE|three twenty-one B C E}, a young leader overthrew a mighty kingdom and founded one of India's greatest empires.",
    {"t":"icon","icon":"sword","head":"Chandragupta Maurya","sub":"founder of the Maurya Empire"}),
   ("Chandragupta defeated the Nanda king of Magadha and ruled from Pataliputra, today's Patna.",
    {"t":"map","box":[67,98,6,37],"pins":[[85.14,25.6,"Pataliputra"]],"hl":["IND"],"tr":"iris"}),
   ("Tradition credits his adviser Chanakya, or Kautilya, with the Arthashastra, a classic book on statecraft.",
    {"t":"icon","icon":"scroll","head":"Arthashastra","sub":"traditionally credited to Kautilya","tr":"wipe"}),
   ("Around {305 BCE|three oh five B C E}, he faced Seleucus, a general of Alexander, and won lands up to Kandahar.",
    {"t":"clip","clip":"maurya_map"}),
   ("In return, Chandragupta gave Seleucus five hundred war elephants.",
    {"t":"big","text":"500","sub":"war elephants for Seleucus","count":500,"tr":"zoom"}),
   ("Seleucus then sent an ambassador, Megasthenes, to live at Pataliputra.",
    {"t":"timeline","head":"Chandragupta's rise","items":[["c. 321 BCE","Nandas overthrown"],["c. 305 BCE","Treaty with Seleucus"],["c. 300 BCE","Megasthenes arrives"]],"hi":1,"tr":"slide"}),
   ("Jain tradition says he later gave up his throne and ended his days as a monk in Karnataka.",
    {"t":"icon","icon":"temple","head":"A king turned monk","sub":"according to Jain tradition","tr":"fade"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
{ "id": "b10_lakshmibai", "era": "undivided", "music": "sitar.mp3", "moff": 170, "title": "The Rani of Jhansi", "pillar": "Freedom struggle", "theme": "indigo",
  "scenes": [
   ("In {1858|eighteen fifty-eight}, a queen escaped a besieged fort at night, her young son tied to her.",
    {"t":"icon","icon":"fort","head":"Escape from Jhansi","sub":"April 1858"}),
   ("She was Lakshmibai, the Rani of Jhansi, born Manikarnika in Varanasi.",
    {"t":"map","box":[67,98,6,37],"pins":[[78.57,25.45,"Jhansi",-1],[82.97,25.32,"Varanasi",2]],"hl":["IND"],"tr":"iris"}),
   ("When her husband died in {1853|eighteen fifty-three}, the British used the Doctrine of Lapse to take Jhansi.",
    {"t":"icon","icon":"pen","head":"Doctrine of Lapse","sub":"Jhansi annexed in 1854","tr":"wipe"}),
   ("In {1858|eighteen fifty-eight}, General Hugh Rose besieged Jhansi. She broke out, rode to Kalpi, and joined the rebels at Gwalior.",
    {"t":"clip","clip":"jhansi_map"}),
   ("That June, she died fighting near Gwalior, dressed as a cavalry soldier.",
    {"t":"timeline","head":"The Rani's fight","items":[["1853","Husband dies"],["1854","Jhansi annexed"],["Apr 1858","Escape from Jhansi"],["Jun 1858","Falls at Gwalior"]],"hi":3,"tr":"slide"}),
   ("Even her enemy, Hugh Rose, called her the best and bravest of the rebels.",
    {"t":"icon","icon":"sword","head":"Best and bravest","sub":"so wrote her enemy, Hugh Rose","tr":"zoom"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
{ "id": "b10_population", "music": "flute.mp3", "moff": 115, "title": "World's Most Populous", "pillar": "Economy", "theme": "emerald",
  "scenes": [
   ("In April {2023|twenty twenty-three}, India became the most populous country on Earth.",
    {"t":"icon","icon":"globe","head":"Number one","sub":"most populous country, 2023"}),
   ("The UN estimated India would reach one billion, four hundred twenty-five million people that month.",
    {"t":"big","text":"1,425,775,850","sub":"Indians by end of April 2023 (UN estimate)","small":True,"tr":"zoom"}),
   ("That matched and then passed China, whose population peaked in {2022|twenty twenty-two} and began to fall.",
    {"t":"map","box":[66,126,4,50],"pins":[[77.2,28.6,"New Delhi"],[116.4,39.9,"Beijing",2]],"hl":["IND"],"tr":"iris"}),
   ("In {2022|twenty twenty-two}, women in China had about one point two children on average. In India, two.",
    {"t":"bars","items":[["China",1.2],["India",2.0]],"head":"Births per woman, 2022","unit":"","dec":1,"source":"UN DESA","tr":"wipe"}),
   ("The UN expects India's population to keep growing until around {2064|twenty sixty-four}.",
    {"t":"timeline","head":"A changing world","items":[["2022","China peaks"],["2023","India No. 1"],["c. 2064","India's peak"]],"hi":1,"tr":"slide"}),
   ("And Indian adults of working age outnumber the under twenty-fives by about a fifth: a huge chance for growth.",
    {"t":"icon","icon":"growth","head":"Working-age India","sub":"25-64s outnumber under-25s by ~20%","tr":"fade"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
]
COVERS = {
 "b10_cotton": ("7,000 YEARS", "OF INDIAN COTTON"),
 "b10_chandragupta": ("500 ELEPHANTS", "FOR A GREEK KING"),
 "b10_lakshmibai": ("THE QUEEN WHO", "NEVER SURRENDERED"),
 "b10_population": ("1.4 BILLION", "AND COUNTING"),
}
for _r in REELS: _r["cover"] = COVERS[_r["id"]]
FOLLOW = "Follow Chronicles of Bharat for more stories from India's history."
POSTS = {
 "b10_cotton": dict(
  yt_title="The World's Oldest Cotton Was Found Here 🧵 #shorts #history",
  yt_desc="Cotton threads found in a copper bead at Mehrgarh date to the sixth millennium BCE, the oldest known cotton in the Old World. Later, the word calico came from Calicut, where Europeans bought Indian cotton cloth.\n\n"+FOLLOW+"\n\n#Cotton #Mehrgarh #MohenjoDaro #IndusValley #India #Bharat #Shorts",
  ig="Your T-shirt's story starts in ancient India. 🧵\nCotton threads in a copper bead at Mehrgarh are over 7,000 years old.\nDid you know calico is named after Calicut? 👇\n#cotton #indusvalley #ancientindia #india #bharat"),
 "b10_chandragupta": dict(
  yt_title="Chandragupta Maurya and the 500 War Elephants 🐘 #shorts #history",
  yt_desc="Around 321 BCE Chandragupta Maurya overthrew the Nanda kings and ruled from Pataliputra. Around 305 BCE Seleucus gave up lands up to Kandahar, and received 500 war elephants in return.\n\n"+FOLLOW+"\n\n#Chandragupta #Maurya #Chanakya #Pataliputra #India #Bharat #Shorts",
  ig="A Greek king traded land for 500 Indian war elephants. 🐘\nChandragupta Maurya's empire reached Kandahar around 305 BCE.\nWhich Indian empire should we cover next? 👇\n#chandraguptamaurya #maurya #indianhistory #india #bharat"),
 "b10_lakshmibai": dict(
  yt_title="Rani Lakshmibai: The Queen Who Never Surrendered ⚔️ #shorts #history",
  yt_desc="When the British took Jhansi under the Doctrine of Lapse, Rani Lakshmibai fought back in 1857-58. She escaped the besieged fort, fought on at Kalpi and Gwalior, and died fighting in June 1858.\n\n"+FOLLOW+"\n\n#RaniLakshmibai #Jhansi #1857 #FreedomStruggle #India #Bharat #Shorts",
  ig="She escaped a besieged fort with her son tied to her. ⚔️\nRani Lakshmibai of Jhansi died fighting near Gwalior in June 1858.\nWho is your favourite freedom fighter? 👇\n#ranilakshmibai #jhansi #freedomfighter #india #bharat"),
 "b10_population": dict(
  yt_title="How India Became the World's Most Populous Country 🌏 #shorts #india",
  yt_desc="The UN estimated that India's population would reach 1,425,775,850 by the end of April 2023, matching and then passing China. India's population is expected to keep growing until around 2064.\n\n"+FOLLOW+"\n\n#India #Population #UN #Demographics #Economy #Bharat #Shorts",
  ig="Since April 2023, India has the most people on Earth. 🌏\nThe UN estimated 1,425,775,850 Indians by the end of that month.\nIs a young population India's biggest strength? 👇\n#population #india #demographics #economy #bharat"),
}
