# Chronicles of Bharat — batch 4 (run 2026-12-07)
# Text syntax: {display|spoken} shows the left part in captions and speaks the right part.
# Sources (checked 2026-12-07):
#  b04_jantar: Wikipedia "Jantar Mantar, Jaipur" (Sawai Jai Singh, founder of Jaipur; built 1728-1734, completed 1734; 19 instruments;
#              world's largest stone sundial; Samrat Yantra 27 m; "purported" accuracy ~2 s; five observatories; UNESCO 2010);
#              Sky at Night magazine (19 instruments, completed 1734, two-second accuracy, UNESCO 2010);
#              worldheritagesite.org #1338 (five observatories Delhi, Jaipur, Varanasi, Ujjain, Mathura; Samrat Yantra 27 m).
#  b04_hampi: Britannica "Vijayanagar" (founded 1336 by sons of Sangama, Harihara and Bukka first kings; greatest empire of
#             southern India; Krishna Deva Raya 1509-29; Talikota 1565, city destroyed; Hampi UNESCO 1986; empire to c. 1614).
#  b04_election: Wikipedia "1951-52 Indian general election" (25 Oct 1951 - 21 Feb 1952; 173,212,343 registered voters; 489 elected
#             seats; Sukumar Sen first CEC, March 1950; all citizens over 21; coloured ballot box per candidate with name and symbol;
#             first votes in Chini, Himachal Pradesh; largest election conducted at the time; Nehru first democratically elected PM).
#  b04_1991: Wikipedia "1991 Indian economic crisis" ($1.2 bn reserves Jan 1991, ~3 weeks of essential imports; ~47 t gold airlifted
#             to the Bank of England, May 1991; Rao PM in June, Manmohan Singh FM; budget 24 July 1991; industrial licensing largely
#             dismantled); Business Today 16 Aug 2026 (gold pledge; forex reserves about $707 bn as of 7 Aug 2026).
#  b04_aditya: ISRO "Aditya-L1" and "Halo-Orbit Insertion" pages (PSLV-C57, 2 Sep 2023, SDSC SHAR Sriharikota; HOI 6 Jan 2024;
#             ~1.5 million km from Earth; first space-based Indian mission to study the Sun; 7 payloads, 4 remote sensing + 3 in-situ;
#             continuous view of the Sun without occultation/eclipses; halo orbit period ~177.86 days).
#  b04_panchatantra: Britannica "Panchatantra" (frame story, Vishnusharman teaching a king's three dull-witted sons with animal
#             fables; five books; Pahlavi by royal physician Burzoe, 6th c.; Ibn al-Muqaffa' Arabic; via Syriac, Arabic, Greek,
#             Hebrew to Europe; "Fables of Bidpai"); IIS "Kalila wa Dimna" (Khusraw Anushirwan r. 531-579; Arabic 8th c.;
#             title from the names of two jackals); Wikipedia "Borzuya".
#  b04_ramanujan: MacTutor "Ramanujan" (born 22 Dec 1887 Erode; Kumbakonam; clerk Madras Port Trust from 1 Mar 1912; letter to Hardy
#             Jan 1913 with a long list of theorems; arrived April 1914; FRS confirmed 2 May 1918; died 26 Apr 1920 Kumbakonam);
#             Trinity College Cambridge (died aged 32; nearly 3900 results; 22 Dec declared National Mathematics Day in Dec 2011).

INDIA = [67, 98, 6, 37]
ROUTE_BOX = [-12, 100, 5, 58]

REELS = [
{ "id": "b04_jantar", "era": "akhand", "music": "sitarflute.mp3", "moff": 5, "title": "The Giant Stone Sundial", "pillar": "Ancient science",
  "scenes": [
   ("The world's largest stone sundial was built in India almost three hundred years ago.",
    {"t":"icon","icon":"sun","head":"Jantar Mantar","sub":"Jaipur, Rajasthan"}),
   ("It stands at Jantar Mantar in Jaipur, built by Sawai Jai Singh the Second, the founder of the city.",
    {"t":"map","box":INDIA,"pins":[[75.82,26.92,"Jaipur · Jantar Mantar"]],"hl":["IND"]}),
   ("Completed in {1734|seventeen thirty-four}, the observatory has nineteen astronomical instruments.",
    {"t":"big","text":"19","sub":"astronomical instruments","count":19}),
   ("Its giant sundial, the Samrat Yantra, rises about twenty-seven metres high.",
    {"t":"big","text":"27 m","sub":"the Samrat Yantra sundial","small":True,"tr":"zoom"}),
   ("It is said to tell local time to within about two seconds.",
    {"t":"icon","icon":"clock","head":"About 2 seconds","sub":"the sundial's famed precision"}),
   ("Jai Singh built five such observatories, in Delhi, Jaipur, Ujjain, Mathura and Varanasi.",
    {"t":"map","box":[70,88,20,32],"pins":[[77.21,28.63,"Delhi",-1],[75.82,26.92,"Jaipur",-1],[77.67,27.49,"Mathura",1],[75.78,23.18,"Ujjain",1],[82.97,25.32,"Varanasi",1]],"hl":["IND"]}),
   ("In {2010|twenty ten}, UNESCO made Jantar Mantar in Jaipur a World Heritage Site.",
    {"t":"timeline","head":"Jantar Mantar, Jaipur","items":[["1728","First instruments"],["1734","Completed"],["2010","UNESCO site"]],"hi":2}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b04_hampi", "era": "akhand", "music": "traditional.mp3", "moff": 115, "title": "The Lost Capital of Hampi", "pillar": "Empires",
  "scenes": [
   ("These ruins were once the capital of the greatest empire of southern India.",
    {"t":"icon","icon":"temple","head":"Vijayanagara","sub":"the City of Victory"}),
   ("The Vijayanagara empire was founded in {1336|thirteen thirty-six}, and its first kings were the brothers Harihara and Bukka.",
    {"t":"big","text":"1336","sub":"Vijayanagara is founded"}),
   ("Its capital stood at Hampi, on the Tungabhadra river, in today's Karnataka.",
    {"t":"map","box":INDIA,"pins":[[76.46,15.33,"Hampi · Vijayanagara"]],"hl":["IND"]}),
   ("Its most celebrated king, Krishnadeva Raya, ruled from {1509|fifteen oh nine} to {1529|fifteen twenty-nine}.",
    {"t":"icon","icon":"seal","head":"Krishnadeva Raya","sub":"ruled 1509 – 1529"}),
   ("In {1565|fifteen sixty-five}, after the Battle of Talikota, the great city was destroyed.",
    {"t":"icon","icon":"sword","head":"Talikota, 1565","sub":"the city falls","tr":"iris"}),
   ("Since {1986|nineteen eighty-six}, the ruins at Hampi have been a UNESCO World Heritage Site.",
    {"t":"timeline","head":"Vijayanagara","items":[["1336","Founded"],["1509","Krishnadeva Raya"],["1565","Talikota"],["1986","UNESCO site"]],"hi":3}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b04_election", "music": "flute.mp3", "moff": 60, "title": "173 Million Voters", "pillar": "Politics",
  "scenes": [
   ("Just four years after independence, India held the largest election the world had ever seen.",
    {"t":"big","text":"173M","sub":"registered voters, 1951–52"}),
   ("India's first general election ran from October {1951|nineteen fifty-one} to February {1952|nineteen fifty-two}.",
    {"t":"icon","icon":"ballot","head":"First general election","sub":"Oct 1951 – Feb 1952"}),
   ("Every citizen over twenty-one got the vote: full universal adult franchise.",
    {"t":"icon","icon":"seal","head":"Universal franchise","sub":"every citizen over 21"}),
   ("The very first votes were cast in Chini, high in the mountains of Himachal Pradesh.",
    {"t":"map","box":INDIA,"pins":[[78.25,31.54,"Chini · Himachal Pradesh"]],"hl":["IND"],"hl2":["PAK","BGD"]}),
   ("Each candidate had a separate coloured ballot box, marked with a name and a symbol.",
    {"t":"icon","icon":"ballot","head":"One box per candidate","sub":"marked with name and symbol","tr":"wipe"}),
   ("It was organised by Sukumar Sen, India's first Chief Election Commissioner.",
    {"t":"icon","icon":"scroll","head":"Sukumar Sen","sub":"first Chief Election Commissioner"}),
   ("Voters filled four hundred and eighty-nine seats, and Jawaharlal Nehru became India's first elected Prime Minister.",
    {"t":"timeline","head":"Democracy begins","items":[["1950","Sukumar Sen appointed"],["Oct 1951","First votes"],["Feb 1952","Polling ends"],["1952","489 MPs elected"]],"hi":1}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b04_1991", "music": "sitar.mp3", "moff": 5, "title": "1991: India Opens Up", "pillar": "Economy",
  "scenes": [
   ("In {1991|nineteen ninety-one}, India had money left for only about three weeks of essential imports.",
    {"t":"big","text":"3 weeks","sub":"of essential imports left","small":True}),
   ("To raise cash, the government flew about forty-seven tonnes of gold to the Bank of England in London.",
    {"t":"map","box":ROUTE_BOX,"pins":[[78,22,"India",-1],[-0.13,51.5,"London · Bank of England",1]],"hl":["IND"],"route":[[78,22],[52,32],[25,42],[-0.13,51.5]]}),
   ("In June, P. V. Narasimha Rao became Prime Minister and chose Manmohan Singh as Finance Minister.",
    {"t":"icon","icon":"seal","head":"Rao and Singh","sub":"Prime Minister and Finance Minister"}),
   ("On the {24th|twenty-fourth} of July, {1991|nineteen ninety-one}, Singh's budget began opening up the economy.",
    {"t":"icon","icon":"growth","head":"24 July 1991","sub":"the reform budget","tr":"zoom"}),
   ("Industrial licensing, the hated licence raj, was largely dismantled.",
    {"t":"icon","icon":"scroll","head":"Licence raj","sub":"largely dismantled"}),
   ("From {$1.2 billion|one point two billion dollars} in January {1991|nineteen ninety-one}, India's reserves grew to {over $700 billion|over seven hundred billion dollars} by {2026|twenty twenty-six}.",
    {"t":"bars","items":[["Jan 1991",1.2],["Aug 2026",707]],"head":"Forex reserves ($ billion)","unit":"","dec":1,"source":"Wikipedia, Business Today (RBI data)"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b04_aditya", "music": "sitarflute.mp3", "moff": 115, "title": "India's Eye on the Sun", "pillar": "Space",
  "scenes": [
   ("{1.5 million|One and a half million} kilometres from Earth, an Indian spacecraft watches the Sun.",
    {"t":"big","text":"1.5 million km","sub":"from Earth","small":True}),
   ("Aditya-L1 lifted off from Sriharikota on the {2nd|second} of September, {2023|twenty twenty-three}.",
    {"t":"map","box":INDIA,"pins":[[80.23,13.72,"Sriharikota · 2 Sep 2023"]],"hl":["IND"]}),
   ("It is India's first space-based mission to study the Sun.",
    {"t":"icon","icon":"sun","head":"Aditya-L1","sub":"India's first mission to the Sun"}),
   ("On the {6th|sixth} of January, {2024|twenty twenty-four}, it entered a halo orbit around the point {L1|L one}.",
    {"t":"icon","icon":"satellite","head":"Halo orbit at L1","sub":"6 January 2024","tr":"iris"}),
   ("From there, its view of the Sun is never blocked by eclipses.",
    {"t":"icon","icon":"eclipse","head":"No eclipses","sub":"a continuous view of the Sun"}),
   ("It carries seven instruments: four look at the Sun, and three sample the space around the spacecraft.",
    {"t":"big","text":"7","sub":"science payloads on board","count":7}),
   ("Each loop of its halo orbit takes about {178|one hundred and seventy-eight} days.",
    {"t":"timeline","head":"Aditya-L1","items":[["2 Sep 2023","Launch"],["6 Jan 2024","Halo orbit"],["~178 days","One loop"]],"hi":1}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b04_panchatantra", "era": "akhand", "music": "traditional.mp3", "moff": 170, "title": "Fables That Crossed the World", "pillar": "Culture", "theme": "lotus",
  "scenes": [
   ("Two talking jackals from an Indian book travelled all the way to Europe.",
    {"t":"icon","icon":"book","head":"Panchatantra","sub":"ancient Indian fables"}),
   ("In the Panchatantra, a wise Brahmin named Vishnusharman uses animal fables to teach a king's three slow-witted sons.",
    {"t":"icon","icon":"scroll","head":"Vishnusharman","sub":"teaching three princes"}),
   ("Pancha means five, and the work is divided into five books.",
    {"t":"big","text":"5","sub":"books of fables","count":5}),
   ("In the sixth century, the Persian royal physician Burzoe translated it into Pahlavi for King Khosrow.",
    {"t":"icon","icon":"book","head":"6th century","sub":"Burzoe's Pahlavi translation","tr":"wipe"}),
   ("In the eighth century, Ibn al-Muqaffa turned it into Arabic as Kalila wa Dimna, named after the two jackals.",
    {"t":"timeline","head":"A book on the move","items":[["India","Panchatantra"],["6th c.","Pahlavi"],["8th c.","Arabic"],["11th–12th c.","Greek, Hebrew"]],"hi":2}),
   ("Through Greek, Hebrew and Latin it reached Europe, where it became known as the Fables of Bidpai.",
    {"t":"map","box":ROUTE_BOX,"pins":[[80,25,"India",-1],[52.5,32.5,"Persia · Pahlavi",-1],[2.35,48.86,"Europe · Fables of Bidpai",1]],"hl":["IND"],"route":[[80,25],[52.5,32.5],[35,33],[2.35,48.86]]}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},

{ "id": "b04_ramanujan", "era": "british", "music": "flute.mp3", "moff": 170, "title": "The Man Who Knew Infinity", "pillar": "Modern science",
  "scenes": [
   ("A clerk from Madras with no university degree became one of history's great mathematicians.",
    {"t":"icon","icon":"book","head":"Srinivasa Ramanujan","sub":"1887 – 1920"}),
   ("He was born on the {22nd|twenty-second} of December, {1887|eighteen eighty-seven}, in Erode, and grew up in Kumbakonam.",
    {"t":"map","box":[73,85,7,17],"pins":[[77.72,11.34,"Erode",-1],[79.38,10.96,"Kumbakonam",1],[80.27,13.08,"Madras",1]],"hl":["IND"]}),
   ("In {1912|nineteen twelve}, he worked as a clerk at the Madras Port Trust.",
    {"t":"icon","icon":"ship","head":"Madras Port Trust","sub":"a clerk, 1912"}),
   ("In January {1913|nineteen thirteen}, he wrote to G. H. Hardy in Cambridge, with a long list of theorems.",
    {"t":"icon","icon":"scroll","head":"Letter to Hardy","sub":"January 1913","tr":"wipe"}),
   ("He reached Cambridge in {1914|nineteen fourteen}, and in {1918|nineteen eighteen} he was elected a Fellow of the Royal Society.",
    {"t":"icon","icon":"university","head":"Cambridge","sub":"Fellow of the Royal Society, 1918"}),
   ("He compiled nearly three thousand nine hundred results, and died in {1920|nineteen twenty}, aged only thirty-two.",
    {"t":"big","text":"3,900","sub":"results, in a life of 32 years","count":3900}),
   ("India now celebrates his birthday, the {22nd|twenty-second} of December, as National Mathematics Day.",
    {"t":"timeline","head":"Ramanujan","items":[["1887","Born in Erode"],["1913","Letter to Hardy"],["1918","FRS"],["22 Dec","Mathematics Day"]],"hi":3}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
]

# ---- cover banner (first frame) and post texts ----
COVERS = {
 "b04_jantar": ("THE GIANT", "STONE SUNDIAL"),
 "b04_hampi": ("THE LOST CITY", "OF HAMPI"),
 "b04_election": ("173 MILLION", "VOTERS"),
 "b04_1991": ("3 WEEKS OF", "IMPORTS LEFT"),
 "b04_aditya": ("INDIA'S EYE", "ON THE SUN"),
 "b04_panchatantra": ("INDIAN FABLES", "WENT GLOBAL"),
 "b04_ramanujan": ("THE CLERK WHO", "KNEW INFINITY"),
}
for _r in REELS: _r["cover"] = COVERS[_r["id"]]

FOLLOW = "Follow Chronicles of Bharat for more stories from India's history."
POSTS = {
 "b04_jantar": dict(
  yt_title="The World's Largest Stone Sundial Is in India ☀️ #shorts #india",
  yt_desc="Jantar Mantar in Jaipur, completed in 1734 by Sawai Jai Singh II, has 19 astronomical instruments, including the 27 m Samrat Yantra, the world's largest stone sundial. It is a UNESCO World Heritage Site since 2010.\n\n"+FOLLOW+"\n\n#JantarMantar #Jaipur #Astronomy #India #Bharat #IndianHistory #Shorts",
  ig="The world's largest stone sundial is in Jaipur. ☀️\nThe Samrat Yantra at Jantar Mantar rises about 27 m and was completed in 1734.\nHave you visited it? 👇\n#jantarmantar #jaipur #astronomy #india #bharat",
  tt_title="The world's largest stone sundial: Jantar Mantar, Jaipur"),
 "b04_hampi": dict(
  yt_title="Hampi: The Lost Capital of Vijayanagara 🏛️ #shorts #history #india",
  yt_desc="Founded in 1336, the Vijayanagara empire became the greatest empire of southern India, with its capital at Hampi. After the Battle of Talikota in 1565 the city was destroyed; its ruins are a UNESCO World Heritage Site since 1986.\n\n"+FOLLOW+"\n\n#Hampi #Vijayanagara #Karnataka #India #Bharat #IndianHistory #Shorts",
  ig="These ruins were once the capital of South India's greatest empire. 🏛️\nVijayanagara ruled from Hampi, founded in 1336.\nHave you been to Hampi? 👇\n#hampi #vijayanagara #karnataka #india #indianhistory",
  tt_title="Hampi: the lost capital of the Vijayanagara empire"),
 "b04_election": dict(
  yt_title="173 Million Voters: India's First Election 🗳️ #shorts #india",
  yt_desc="India's first general election ran from October 1951 to February 1952, with 173 million registered voters, the largest election held until then. Every citizen over 21 could vote, and each candidate had a separate ballot box with a symbol.\n\n"+FOLLOW+"\n\n#IndianElection #Democracy #SukumarSen #India #Bharat #IndianHistory #Shorts",
  ig="173 million voters, four years after independence. 🗳️\nIndia's first general election (1951-52) was the largest the world had seen.\nWhen did you first vote? 👇\n#democracy #election #india #bharat #indianhistory",
  tt_title="173 million voters: how India held its first election in 1951-52"),
 "b04_1991": dict(
  yt_title="1991: When India Had 3 Weeks of Money Left 💰 #shorts #economy #india",
  yt_desc="In 1991 India's reserves covered only about three weeks of essential imports, and gold was flown to the Bank of England. On 24 July 1991 Manmohan Singh's budget, under PM Narasimha Rao, began opening up the economy.\n\n"+FOLLOW+"\n\n#1991Reforms #ManmohanSingh #Economy #India #Bharat #Liberalisation #Shorts",
  ig="In 1991 India had only about 3 weeks of import money left. 💰\nThen the 24 July 1991 budget began opening up the economy.\nWhat changed most since then? 👇\n#economy #1991reforms #manmohansingh #india #bharat",
  tt_title="1991: the crisis that opened up India's economy"),
 "b04_aditya": dict(
  yt_title="India's Spacecraft Watching the Sun: Aditya-L1 ☀️ #shorts #isro",
  yt_desc="Aditya-L1, launched on 2 September 2023, is India's first space-based mission to study the Sun. Since 6 January 2024 it orbits the L1 point, about 1.5 million km from Earth, with an unbroken view of the Sun.\n\n"+FOLLOW+"\n\n#AdityaL1 #ISRO #Sun #Space #India #Bharat #Shorts",
  ig="1.5 million km away, India is watching the Sun. ☀️\nAditya-L1 has orbited the L1 point since 6 January 2024.\nWhat should ISRO explore next? 👇\n#adityal1 #isro #space #india #bharat",
  tt_title="Aditya-L1: India's spacecraft that watches the Sun"),
 "b04_panchatantra": dict(
  yt_title="The Indian Fables That Travelled the World 📜 #shorts #india",
  yt_desc="The Panchatantra's animal fables were translated into Pahlavi in the 6th century and into Arabic as Kalila wa Dimna in the 8th, then reached Europe through Greek, Hebrew and Latin as the Fables of Bidpai.\n\n"+FOLLOW+"\n\n#Panchatantra #Fables #Stories #India #Bharat #IndianCulture #Shorts",
  ig="Two jackals from an Indian book travelled all the way to Europe. 📜\nThe Panchatantra became Kalila wa Dimna, then the Fables of Bidpai.\nWhich fable did you grow up with? 👇\n#panchatantra #fables #india #bharat #indianculture",
  tt_title="The Panchatantra: Indian fables that travelled the world"),
 "b04_ramanujan": dict(
  yt_title="Ramanujan: The Clerk Who Knew Infinity ♾️ #shorts #maths #india",
  yt_desc="Born in Erode on 22 December 1887, Srinivasa Ramanujan wrote to G. H. Hardy in 1913, was elected a Fellow of the Royal Society in 1918 and compiled nearly 3,900 results before dying at 32. His birthday is National Mathematics Day.\n\n"+FOLLOW+"\n\n#Ramanujan #Mathematics #NationalMathematicsDay #India #Bharat #Science #Shorts",
  ig="A clerk from Madras became one of history's great mathematicians. ♾️\nRamanujan compiled nearly 3,900 results in just 32 years.\nWere you good at maths? 👇\n#ramanujan #mathematics #maths #india #bharat",
  tt_title="Ramanujan: the clerk from Madras who knew infinity"),
}
