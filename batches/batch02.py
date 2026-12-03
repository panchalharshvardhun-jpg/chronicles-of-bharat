# Chronicles of Bharat — batch 2 (run 2026-12-03)
# Text syntax: {display|spoken} shows the left part in captions and speaks the right part.
# Sources (checked 2026-12-03):
#  b02_mangalyaan: Fortune/TIME 24 Sep 2014; Business Insider India 2014; The National / Deccan Herald / ThePrint Oct 2022 (mission end).
#  b02_iron_pillar: Britannica "Iron Pillar of Delhi" (c. 400 CE, 7.2 m, six-ton, forge welding, 0.25% P, protective phosphate film,
#                   Balasubramaniam IIT Kanpur, "Chandra", maybe Chandragupta II, identity uncertain).
#  b02_kailasa: Wikipedia "Kailasa Temple, Ellora"; indianculture.gov.in; Guinness "Largest monolithic building" (150,000-200,000 t,
#               ~50 m long, 30 m high); UNESCO Ellora Caves (1983).

INDIA = [67, 98, 6, 37]

REELS = [
{ "id": "b02_mangalyaan", "music": "sitarflute.mp3", "moff": 60, "title": "India Reached Mars First Try", "pillar": "Space",
  "scenes": [
   ("India reached Mars on its very first try.",
    {"t":"icon","icon":"satellite","head":"Mangalyaan","sub":"India's Mars Orbiter Mission"}),
   ("The Mars Orbiter Mission, nicknamed Mangalyaan, lifted off from Sriharikota on the {5th|fifth} of November, {2013|twenty thirteen}.",
    {"t":"map","box":INDIA,"pins":[[80.23,13.72,"Sriharikota · 5 Nov 2013"]],"hl":["IND"]}),
   ("On the {24th|twenty-fourth} of September, {2014|twenty fourteen}, it slipped into orbit around Mars.",
    {"t":"icon","icon":"satellite","head":"24 September 2014","sub":"in orbit around Mars","tr":"iris"}),
   ("India became the first Asian nation to reach Mars orbit, and the first country to succeed on its maiden attempt.",
    {"t":"big","text":"1st","sub":"to reach Mars on the first attempt"}),
   ("The mission cost about four hundred and fifty crore rupees, famously less than the Hollywood film Gravity.",
    {"t":"big","text":"450 crore","sub":"rupees · less than the film 'Gravity'","small":True}),
   ("It was planned to work for six months, but it kept going for nearly eight years.",
    {"t":"timeline","head":"Mangalyaan's journey","items":[["2013","Launch"],["2014","Mars orbit"],["2022","Mission ends after ~8 years"]],"hi":1}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b02_iron_pillar", "music": "traditional.mp3", "moff": 115, "title": "The Pillar That Barely Rusts", "pillar": "Ancient science",
  "scenes": [
   ("In Delhi stands an iron pillar that has faced the weather for more than sixteen hundred years, and it has barely rusted.",
    {"t":"big","text":"1,600+","sub":"years in the open air","count":1600}),
   ("It stands in the Qutb Minar complex in Mehrauli, Delhi.",
    {"t":"map","era":"undivided","box":INDIA,"pins":[[77.185,28.524,"Mehrauli, Delhi"]],"hl":["IND"]}),
   ("It was made around {400 CE|four hundred C E}, in the age of the Gupta kings, and its inscription honours a king called Chandra.",
    {"t":"icon","icon":"scroll","head":"King 'Chandra'","sub":"possibly Chandragupta II"}),
   ("It is over seven metres tall and weighs about six tonnes.",
    {"t":"big","text":"7.2 m","sub":"tall, about six tonnes of iron","small":True}),
   ("Smiths built it by forge-welding lumps of hot iron together, piece by piece.",
    {"t":"icon","icon":"crucible","head":"Forge welding","sub":"lump after lump of iron"}),
   ("Its iron is rich in phosphorus, which helps a thin protective film form on its surface.",
    {"t":"icon","icon":"atom","head":"The secret: phosphorus","sub":"a thin protective film"}),
   ("Metallurgist R. Balasubramaniam of IIT Kanpur studied the pillar for years to explain this chemistry.",
    {"t":"timeline","head":"The rustless pillar","items":[["c. 400","Forged in the Gupta age"],["2000s","IIT Kanpur explains it"],["Today","Still standing"]],"hi":0}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b02_kailasa", "music": "sitar.mp3", "moff": 60, "title": "A Temple Carved From One Rock", "pillar": "Culture", "theme": "lotus",
  "scenes": [
   ("This temple in India was not built. It was carved out of a single rock.",
    {"t":"icon","icon":"temple","head":"Kailasa temple","sub":"carved, not built"}),
   ("It is the Kailasa temple, Cave sixteen at Ellora, in Maharashtra.",
    {"t":"map","era":"undivided","box":INDIA,"pins":[[75.18,20.03,"Ellora · Cave 16"]],"hl":["IND"]}),
   ("It is generally credited to the Rashtrakuta king Krishna the First, in the eighth century.",
    {"t":"icon","icon":"scroll","head":"8th century CE","sub":"Rashtrakuta king Krishna I"}),
   ("The carvers began at the top of the cliff and cut their way downward.",
    {"t":"icon","icon":"temple","head":"Top to bottom","sub":"carved down into the cliff","tr":"wipe"}),
   ("They removed an estimated one hundred and fifty to two hundred thousand tonnes of rock.",
    {"t":"big","text":"200,000","sub":"tonnes of rock removed (est. 150,000 to 200,000)","count":200000}),
   ("The temple, dedicated to Shiva, is about fifty metres long and thirty metres high.",
    {"t":"big","text":"50 m × 30 m","sub":"long × high, from one rock","small":True}),
   ("Today Ellora, with its Buddhist, Hindu and Jain caves, is a UNESCO World Heritage Site.",
    {"t":"timeline","head":"Kailasa, Ellora","items":[["8th c.","Carved under the Rashtrakutas"],["1983","Ellora a UNESCO site"],["Today","Largest monolithic building"]],"hi":0}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
]

# ---- cover banner (first frame) and post texts ----
COVERS = {
 "b02_mangalyaan": ("INDIA REACHED MARS", "ON THE FIRST TRY"),
 "b02_iron_pillar": ("1,600 YEARS,", "BARELY ANY RUST"),
 "b02_kailasa": ("CARVED FROM", "ONE ROCK"),
}
for _r in REELS: _r["cover"] = COVERS[_r["id"]]

FOLLOW = "Follow Chronicles of Bharat for more stories from India's history."
POSTS = {
 "b02_mangalyaan": dict(
  yt_title="India Reached Mars on the First Try 🚀 #shorts #isro #india",
  yt_desc="Mangalyaan, ISRO's Mars Orbiter Mission, launched on 5 November 2013 and entered Mars orbit on 24 September 2014, making India the first Asian nation to reach Mars orbit and the first to succeed on its maiden attempt. Planned for six months, it worked for nearly eight years.\n\n"+FOLLOW+"\n\n#Mangalyaan #ISRO #Mars #India #Bharat #Space #Shorts",
  ig="India reached Mars on its very first try. 🚀\nMangalyaan cost about ₹450 crore and was planned for 6 months. It lasted nearly 8 years.\nWhat should ISRO explore next? 👇\n#mangalyaan #isro #mars #india #bharat",
  tt_title="India reached Mars on its very first try: Mangalyaan, 2014"),
 "b02_iron_pillar": dict(
  yt_title="1,600 Years, Barely Any Rust: Delhi's Iron Pillar 🏛️ #shorts #india",
  yt_desc="Made around 400 CE in the Gupta age, the Iron Pillar of Delhi has stood in the open for over 1,600 years with very little rust. Its phosphorus-rich iron helps form a thin protective film, studied by R. Balasubramaniam of IIT Kanpur.\n\n"+FOLLOW+"\n\n#IronPillar #Delhi #India #Bharat #AncientScience #Shorts",
  ig="1,600 years in the open air, and it has barely rusted. 🏛️\nThe Iron Pillar of Delhi, forged in the Gupta age around 400 CE.\nHave you seen it in person? 👇\n#ironpillar #delhi #india #bharat #ancientscience",
  tt_title="1,600 years and barely any rust: the Iron Pillar of Delhi"),
 "b02_kailasa": dict(
  yt_title="This Temple Was Carved From One Rock 🛕 #shorts #ellora #india",
  yt_desc="The Kailasa temple, Cave 16 at Ellora, was carved top-down from a single rock in the 8th century under the Rashtrakutas. An estimated 150,000 to 200,000 tonnes of rock were removed.\n\n"+FOLLOW+"\n\n#Kailasa #Ellora #India #Bharat #IndianHistory #Shorts",
  ig="This temple wasn't built. It was carved out of one rock. 🛕\nKailasa, Ellora: cut from the top down in the 8th century.\nWould you visit? 👇\n#kailasa #ellora #india #bharat #indianhistory",
  tt_title="This temple at Ellora was carved out of a single rock"),
}
