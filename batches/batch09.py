# Chronicles of Bharat — batch 9 (2026-12-21, automatic run).
# Sources:
#  b09_taj: UNESCO WHC 252 (construction 1632-1648, outer courtyard 1653, Yamuna, inscribed 1983); History.com (Mumtaz died 1631 after 14th child;
#   jade, crystal, lapis lazuli, amethyst, turquoise in white marble; >20,000 workers); National Geographic (Tavernier: >20,000 workers; Makrana marble;
#   complex completed 1653). Avoided: 1,000 elephants, dome height (58 m vs 73 m), "black Taj", workers' hands legend.
#  b09_ww2: CWGC Foundation (2.5 million men, "largest volunteer army in history"; 87,026 Indian Army WWII dead; Kohima and Imphal crushing defeats
#   for Japan); IWM (2.5 million; 28 South Asians awarded the VC; East Africa, El Alamein 1942, Monte Cassino 1944, Imphal/Kohima 1944).
#   Avoided: 31 VCs (History Hit, inconsistent), History Hit 30-40k deaths.
#  b09_greenrev: Review of Agrarian Studies, "An Eminent Scientist and a Great Humanist" (wheat 11.39 Mt 1966-67 -> 26.41 Mt 1971-72, "more than
#   doubled in five years"; 18,000 tonnes of wheat seed; PL-480 "ship-to-mouth"; Swaminathan took Borlaug to wheat regions March 1963; India
#   self-sufficient and net exporter today); U-Michigan STPP case (1966: 18,000 tons of dwarf wheat seed from Mexico; Borlaug Nobel 1970).
#  b09_bhaskara: MacTutor (Bhaskara II 1114-1185, head of Ujjain observatory, Lilavati topics, Pell px^2+1=y^2 for p=61, Faizi Persian translation
#   1587); Pingree DSB (Siddhantashiromani 1150; Faydi for Akbar 1587; dozens of commentaries into the 1800s); Wikipedia (Fermat posed 61 in 1657;
#   Lilavati 277 verses). Answer checked: 1766319049^2 - 61*226153980^2 = 1. Avoided: daughter legend, "calculus" claims.
REELS = [
{ "id": "b09_taj", "era": "akhand", "music": "sitar.mp3", "moff": 60, "title": "Building the Taj Mahal", "pillar": "Culture", "theme": "lotus",
  "scenes": [
   ("In {1631|sixteen thirty-one}, Empress Mumtaz Mahal died, and Shah Jahan began a tomb like no other.",
    {"t":"clip","clip":"taj_fly"}),
   ("It rose on the banks of the Yamuna river, in Agra.",
    {"t":"map","box":[67,98,6,37],"pins":[[78.04,27.17,"Agra"]],"hl":["IND"],"tr":"iris"}),
   ("A French traveller wrote that over twenty thousand workers built it.",
    {"t":"big","text":"20,000+","sub":"workers, wrote Jean-Baptiste Tavernier","count":20000,"tr":"zoom"}),
   ("Its white marble came from Makrana, inlaid with stones like jade and lapis lazuli.",
    {"t":"icon","icon":"diamond","head":"Marble and gems","sub":"Makrana marble, inlaid stones","tr":"wipe"}),
   ("The tomb was finished in {1648|sixteen forty-eight}, and the whole complex by {1653|sixteen fifty-three}.",
    {"t":"timeline","head":"Building the Taj","items":[["1631","Mumtaz dies"],["1632","Work begins"],["1648","Tomb done"],["1653","Complex done"]],"hi":2,"tr":"slide"}),
   ("In {1983|nineteen eighty-three}, UNESCO named it a World Heritage Site, a jewel of India.",
    {"t":"clip","clip":"taj_rise","tr":"fade"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
{ "id": "b09_ww2", "era": "undivided", "music": "traditional.mp3", "moff": 220, "title": "India's Army in WW2", "pillar": "History", "theme": "crimson",
  "scenes": [
   ("In World War Two, India raised the largest volunteer army in history.",
    {"t":"clip","clip":"ww2_map"}),
   ("By {1945|nineteen forty-five}, the Indian Army had two and a half million men.",
    {"t":"big","text":"2.5 million","sub":"men in the Indian Army","tr":"iris"}),
   ("They fought in East Africa, at El Alamein in Egypt, and at Monte Cassino in Italy.",
    {"t":"timeline","head":"Indian troops in WW2","items":[["1941","East Africa"],["1942","El Alamein"],["1944","Monte Cassino"],["1944","Kohima, Imphal"]],"hi":2,"tr":"wipe"}),
   ("In {1944|nineteen forty-four}, at Kohima and Imphal, they helped hand Japan a crushing defeat.",
    {"t":"map","box":[86,100,18,30],"pins":[[94.11,25.67,"Kohima"],[93.94,24.82,"Imphal",1]],"hl":["IND"],"hl2":["MMR"],"tr":"slide"}),
   ("At least {28|twenty-eight} South Asians won the Victoria Cross, Britain's highest award for bravery.",
    {"t":"big","text":"28","sub":"Victoria Crosses for South Asians","count":28,"tr":"zoom"}),
   ("More than {87,000|eighty-seven thousand} Indian soldiers gave their lives. We remember them.",
    {"t":"icon","icon":"sunrise","head":"Lest we forget","sub":"87,000+ Indian Army dead in WW2","tr":"fade"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
{ "id": "b09_greenrev", "music": "sitarflute.mp3", "moff": 170, "title": "The Green Revolution", "pillar": "Economy", "theme": "emerald",
  "scenes": [
   ("In the {1960s|nineteen sixties}, India lived ship to mouth, waiting for American wheat to arrive.",
    {"t":"icon","icon":"ship","head":"Ship to mouth","sub":"wheat imports under PL-480"}),
   ("Scientist M.S. Swaminathan took the wheat expert Norman Borlaug across India's fields in {1963|nineteen sixty-three}.",
    {"t":"icon","icon":"plant","head":"M. S. Swaminathan","sub":"with Norman Borlaug, 1963","tr":"wipe"}),
   ("Then India brought in eighteen thousand tonnes of high-yield dwarf wheat seed from Mexico.",
    {"t":"big","text":"18,000","sub":"tonnes of dwarf wheat seed","count":18000,"tr":"iris"}),
   ("Farmers in Punjab and across the north planted it, and harvests took off.",
    {"t":"map","box":[67,98,6,37],"pins":[[75.5,30.9,"Punjab"]],"hl":["IND"],"hl2":["PAK","BGD"],"tr":"slide"}),
   ("Wheat output more than doubled in five years, from about eleven to over twenty-six million tonnes.",
    {"t":"bars","items":[["1966-67",11.4],["1968-69",18.7],["1971-72",26.4]],"head":"Wheat (million tonnes)","unit":"","dec":1,"source":"Review of Agrarian Studies","tr":"zoom"}),
   ("Today India grows enough grain to feed itself, and even exports it.",
    {"t":"icon","icon":"growth","head":"Self-sufficient","sub":"and a grain exporter today","tr":"fade"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
{ "id": "b09_bhaskara", "era": "akhand", "music": "flute.mp3", "moff": 5, "title": "Bhaskara's Puzzle", "pillar": "Ancient science", "theme": "saffron",
  "scenes": [
   ("Nearly nine hundred years ago, an Indian mathematician solved a puzzle that Europe would pose as a challenge five centuries later.",
    {"t":"icon","icon":"book","head":"Bhaskara II","sub":"12th-century mathematician"}),
   ("Bhaskara the Second headed the astronomy observatory at Ujjain.",
    {"t":"map","box":[67,98,6,37],"pins":[[75.78,23.18,"Ujjain"]],"hl":["IND"],"tr":"iris"}),
   ("His books, finished around {1150|eleven fifty}, taught maths in verse, through clever puzzles.",
    {"t":"icon","icon":"scroll","head":"Lilavati","sub":"maths in 277 verses","tr":"wipe"}),
   ("One puzzle: find whole numbers where sixty-one x squared, plus one, is a perfect square.",
    {"t":"big","text":"61x² + 1 = y²","sub":"find whole numbers x and y","small":True,"tr":"zoom"}),
   ("Bhaskara found the smallest answer. Y is over one point seven billion.",
    {"t":"big","text":"1,766,319,049","sub":"the smallest y, found by Bhaskara","small":True,"tr":"fade"}),
   ("In {1657|sixteen fifty-seven}, Pierre de Fermat set the very same puzzle as a challenge in Europe.",
    {"t":"timeline","head":"One puzzle, two worlds","items":[["1150","Bhaskara"],["1587","Persian translation"],["1657","Fermat's challenge"]],"hi":2,"tr":"slide"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
]
COVERS = {
 "b09_taj": ("A TOMB BUILT", "FOR AN EMPRESS"),
 "b09_ww2": ("2.5 MILLION", "INDIAN SOLDIERS"),
 "b09_greenrev": ("HOW INDIA BEAT", "THE HUNGER YEARS"),
 "b09_bhaskara": ("FERMAT'S PUZZLE", "SOLVED IN INDIA"),
}
for _r in REELS: _r["cover"] = COVERS[_r["id"]]
FOLLOW = "Follow Chronicles of Bharat for more stories from India's history."
POSTS = {
 "b09_taj": dict(
  yt_title="How the Taj Mahal Was Built 🤍 #shorts #tajmahal",
  yt_desc="After Mumtaz Mahal died in 1631, Shah Jahan began her tomb in Agra. The mausoleum was finished in 1648, the whole complex by 1653, and UNESCO listed it in 1983.\n\n"+FOLLOW+"\n\n#TajMahal #Agra #MughalArchitecture #UNESCO #India #Bharat #Shorts",
  ig="A tomb built for an empress. 🤍\nOver 20,000 workers, white Makrana marble and inlaid gems, finished in 1648.\nHave you seen the Taj in person? 👇\n#tajmahal #agra #architecture #india #bharat"),
 "b09_ww2": dict(
  yt_title="2.5 Million Indian Soldiers in World War 2 🎖️ #shorts #history",
  yt_desc="With 2.5 million men, the Indian Army of World War Two was the largest volunteer army in history. Indian troops fought from El Alamein and Monte Cassino to Kohima and Imphal.\n\n"+FOLLOW+"\n\n#WW2 #IndianArmy #Kohima #Imphal #India #Bharat #Shorts",
  ig="2.5 million Indian soldiers fought in World War Two. 🎖️\nAt least 28 South Asians won the Victoria Cross.\nDid your family have someone who served? 👇\n#ww2 #indianarmy #history #india #bharat"),
 "b09_greenrev": dict(
  yt_title="How India Beat Hunger: The Green Revolution 🌾 #shorts #india",
  yt_desc="In the 1960s India depended on wheat imports. With new dwarf wheat and scientists like M. S. Swaminathan, wheat output more than doubled between 1966-67 and 1971-72.\n\n"+FOLLOW+"\n\n#GreenRevolution #MSSwaminathan #Punjab #Agriculture #India #Bharat #Shorts",
  ig="From ship to mouth to feeding itself. 🌾\nIndia's wheat harvest more than doubled in just five years.\nWho in your family farms? 👇\n#greenrevolution #agriculture #punjab #india #bharat"),
 "b09_bhaskara": dict(
  yt_title="The Puzzle India Solved 500 Years Before Fermat 🧮 #shorts #maths",
  yt_desc="Bhaskara II, head of the Ujjain observatory, found whole-number answers to 61x² + 1 = y² in the 12th century. Pierre de Fermat set the same puzzle as a challenge in Europe in 1657.\n\n"+FOLLOW+"\n\n#Bhaskara #Mathematics #Lilavati #Ujjain #India #Bharat #Shorts",
  ig="India solved this puzzle 500 years before Europe. 🧮\nBhaskara II found the smallest answer to 61x² + 1 = y²: y = 1,766,319,049.\nCould you have solved it? 👇\n#mathematics #bhaskara #ancientindia #india #bharat"),
}
