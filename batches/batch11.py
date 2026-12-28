# Chronicles of Bharat — batch 11 (2026-12-28, automatic run).
# Sources:
#  b11_bose: Indian Navy, Cdr Y. V. Athawale (indiannavy.nic.in Article_4.pdf: left Berlin for Kiel 8 Feb 1943 with Abid Hasan, U-180;
#   exchange to I-29 off Madagascar, late April 1943; I-29 docked at Sabang 6 May 1943; flew to Tokyo, met Tojo; took the salute in Singapore
#   as Supreme Commander of the INA, 5 July 1943; Azad Hind provisional government proclaimed 21 Oct 1943); Wikipedia/Wikiwand "German
#   submarine U-180" (sailed from Kiel 8 Feb 1943; rendezvous with I-29 east of Madagascar 27 April; "the only known record of a civilian
#   transfer between two submarines of two different navies in World War II"); US Navy NHHC H-Gram 033 ("believed to be the only transfer
#   of civilians between submarines of two different navies during the war"; dropped at Sabang, Sumatra); UK National Archives "Subhas Chandra
#   Bose and India at War" (travelled by German and Japanese submarine in 1943; INA parade before Bose and Tojo in July 1943); India.com 2022
#   (Chalo Dilli call raised at the Padang, Singapore, July 1943). Avoided: exact transfer day (26/27/28 April), exact location (Mozambique
#   Channel vs east of Madagascar: said "off Madagascar"), voyage length in days, "Give me blood" quote.
#  b11_wwi: UK National Archives "India" WWI page (1,440,437 recruited; 11 Indian nationals + 7 Indian Army officers won the VC; Khudadad Khan
#   31 Oct 1914, award 7 Dec 1914); NZHistory "British India" facts (total mobilised 1,440,437 Indians; Indian Corps sent to France early
#   October 1914; Gallipoli April 1915; Mesopotamia from Nov 1914, Basra 22 Nov 1914; Egypt and Palestine, Gaza 1917; 17,500 in East Africa;
#   Khudadad Khan first Indian Army soldier to win the VC in WWI); gov.uk case study (Hollebeke, Belgium, 31 Oct 1914, 129th Baluchis, "first
#   soldier of Indian origin to be awarded the Victoria Cross"); Wikipedia "Khudadad Khan" (London Gazette citation: "though himself wounded,
#   remained working his gun until all the other five men of the gun detachment had been killed"). India Gate = All India War Memorial for the
#   Indian Army dead of WWI. Avoided: death toll (53,486 NZHistory vs higher CWGC counts), number of names on India Gate, overseas total
#   (1,096,013 vs 1,381,050).
#  b11_calico: Wikipedia "Calico Acts" (1700 Act: printed, painted, dyed or stained calicoes locked up and re-exported, not to be worn or used
#   in England; 1721 Act prohibiting the use and wear of printed, painted, stained or dyed calicoes, from Dec 1722; repealed 1774; India,
#   particularly Bengal, dominated world cotton textile markets; mobs assaulted people wearing the cloth); Cambridge University Press blog 2013
#   (France banned cottons first, 1686; weavers in London tore calico gowns off women after the 1721 ban); Royal Ontario Museum "The Global Craze
#   for Cotton and Colour" (EIC importing about one million pieces of Indian cottons a year at the trade's peak in the 1680s; bans 1686-1774);
#   Wikipedia "Chintz" (more than a million pieces of chintz a year into England by 1680; chintz from Hindi chint "spotted"; origin Golconda);
#   Etymonline/Merriam-Webster: calico from Calicut. Avoided: 15 million yards/year (single source), Sanskrit chitra etymology (disputed),
#   Spitalfields riot dates, fines of the 1721 Act, Defoe.
REELS = [
{ "id": "b11_bose", "era": "undivided", "music": "flute.mp3", "moff": 60, "title": "Netaji's Secret Voyage", "pillar": "Freedom struggle", "theme": "indigo",
  "scenes": [
   ("In {1943|nineteen forty-three}, an Indian leader slipped out of Europe inside a submarine, on a secret voyage to Asia.",
    {"t":"icon","icon":"sub","head":"A secret voyage","sub":"February 1943"}),
   ("He was Subhas Chandra Bose, Netaji, born in Cuttack, who believed India must fight for its freedom.",
    {"t":"map","box":[67,98,6,37],"pins":[[85.88,20.46,"Cuttack"]],"hl":["IND"],"tr":"iris"}),
   ("With his aide Abid Hasan, he left Kiel on a German U-boat and sailed all the way around Africa.",
    {"t":"clip","clip":"bose_sea1"}),
   ("Off Madagascar, the two men were hauled across rough seas to a Japanese submarine, which took them to Sumatra.",
    {"t":"clip","clip":"bose_sea2"}),
   ("It is believed to be the only transfer of civilians between submarines of two navies in the whole war.",
    {"t":"big","text":"ONE OF A KIND","sub":"civilian sub-to-sub transfer, WWII","small":True,"tr":"zoom"}),
   ("By July, he led the Indian National Army in Singapore, and in October he proclaimed the Azad Hind government.",
    {"t":"timeline","head":"Netaji's 1943","items":[["Feb","Leaves Kiel"],["Apr","Sub transfer"],["May","Reaches Sabang"],["Jul","Leads the INA"],["Oct","Azad Hind"]],"hi":1,"tr":"slide"}),
   ("His battle cry, Chalo Dilli, still echoes today.",
    {"t":"icon","icon":"mic","head":"Chalo Dilli!","sub":"On to Delhi","tr":"fade"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
{ "id": "b11_wwi", "era": "british", "music": "sitar.mp3", "moff": 5, "title": "India in World War One", "pillar": "History", "theme": "crimson",
  "scenes": [
   ("A century ago, Indian soldiers fought on three continents, thousands of miles from home.",
    {"t":"icon","icon":"sword","head":"India in WWI","sub":"1914-1918"}),
   ("During the First World War, one million, four hundred and forty thousand Indians were recruited.",
    {"t":"big","text":"1,440,437","sub":"Indians recruited, 1914-1918","small":True,"tr":"zoom"}),
   ("Troopships carried them from India to France and Belgium, Gallipoli, Egypt, Mesopotamia and East Africa.",
    {"t":"clip","clip":"wwi_map"}),
   ("On {31|thirty-one} October {1914|nineteen fourteen}, Sepoy Khudadad Khan was manning a machine gun at Hollebeke in Belgium.",
    {"t":"clip","clip":"wwi_flanders"}),
   ("Though wounded, he kept his gun firing until the other five men of his crew had been killed.",
    {"t":"icon","icon":"sword","head":"Khudadad Khan","sub":"129th Baluchis, Indian Army","tr":"wipe"}),
   ("He became the first soldier of the Indian Army to win the Victoria Cross.",
    {"t":"timeline","head":"India's war","items":[["Oct 1914","Western Front"],["Nov 1914","Basra"],["Apr 1915","Gallipoli"],["1917","Gaza"]],"hi":0,"tr":"slide"}),
   ("Today, India Gate in New Delhi honours the Indian soldiers who died in that war.",
    {"t":"icon","icon":"gate","head":"India Gate","sub":"All India War Memorial, New Delhi","tr":"fade"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
{ "id": "b11_calico", "era": "akhand", "music": "traditional.mp3", "moff": 220, "title": "The Cloth Britain Banned", "pillar": "Economy", "theme": "emerald",
  "scenes": [
   ("Three hundred years ago, Indian cotton was so popular in Britain that Parliament banned it.",
    {"t":"icon","icon":"loom","head":"Banned in Britain","sub":"Indian printed cotton"}),
   ("India's weavers, from Bengal to Golconda, made the finest painted and printed cottons in the world.",
    {"t":"clip","clip":"calico_india"}),
   ("By the {1680s|sixteen eighties}, East India Company ships brought about a million pieces of Indian cotton a year.",
    {"t":"clip","clip":"calico_map"}),
   ("English even borrowed the words: calico from Calicut, and chintz from the Hindi chhint.",
    {"t":"icon","icon":"book","head":"Calico & chintz","sub":"words from India","tr":"wipe"}),
   ("Wool and silk makers protested. In {1700|seventeen hundred}, printed Indian calicoes were banned, and in {1721|seventeen twenty-one}, wearing them.",
    {"t":"timeline","head":"The calico bans","items":[["1686","France bans"],["1700","First Calico Act"],["1721","Wearing banned"],["1774","Repealed"]],"hi":2,"tr":"slide"}),
   ("Angry weavers even tore calico gowns off women in the streets of London.",
    {"t":"icon","icon":"city","head":"Calico fury","sub":"London, 1720s","tr":"zoom"}),
   ("The ban lasted until {1774|seventeen seventy-four}: a law made because Indian weavers were simply too good.",
    {"t":"icon","icon":"pen","head":"Repealed in 1774","sub":"after more than 70 years","tr":"fade"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
]
COVERS = {
 "b11_bose": ("NETAJI'S SECRET", "SUBMARINE ESCAPE"),
 "b11_wwi": ("1.4 MILLION", "INDIAN SOLDIERS"),
 "b11_calico": ("THE CLOTH", "BRITAIN BANNED"),
}
for _r in REELS: _r["cover"] = COVERS[_r["id"]]
FOLLOW = "Follow Chronicles of Bharat for more stories from India's history."
POSTS = {
 "b11_bose": dict(
  yt_title="Netaji's Secret Submarine Voyage Around Africa 🌊 #shorts #history",
  yt_desc="In 1943 Subhas Chandra Bose left Kiel on a German U-boat, sailed around Africa and switched to a Japanese submarine off Madagascar, reaching Sumatra in May. By October he had proclaimed the Azad Hind government.\n\n"+FOLLOW+"\n\n#Netaji #SubhasChandraBose #INA #AzadHind #FreedomStruggle #India #Shorts",
  ig="Netaji crossed half the world under the sea. 🌊\nIn 1943 Subhas Chandra Bose switched from a German to a Japanese submarine off Madagascar.\nWhat do you know about the INA? 👇\n#netaji #subhaschandrabose #freedomfighter #india #bharat"),
 "b11_wwi": dict(
  yt_title="1.4 Million Indians in World War One 🎖️ #shorts #history",
  yt_desc="1,440,437 Indians were recruited in the First World War and fought in France, Belgium, Gallipoli, Egypt, Mesopotamia and East Africa. Sepoy Khudadad Khan became the first Indian Army soldier to win the Victoria Cross.\n\n"+FOLLOW+"\n\n#WW1 #IndianArmy #KhudadadKhan #IndiaGate #History #India #Shorts",
  ig="Indian soldiers fought on three continents in WWI. 🎖️\nOver 1.4 million Indians were recruited between 1914 and 1918.\nDid your family have a soldier in the Great War? 👇\n#ww1 #indianarmy #indiagate #india #bharat"),
 "b11_calico": dict(
  yt_title="The Indian Cloth Britain Banned for 70 Years 🧵 #shorts #history",
  yt_desc="Indian printed cottons were so popular in Britain that Parliament banned them in 1700 and banned wearing them in 1721. The ban on printed cottons lasted until 1774.\n\n"+FOLLOW+"\n\n#Calico #Chintz #IndianTextiles #EastIndiaCompany #History #India #Shorts",
  ig="Indian cotton was too good, so Britain banned it. 🧵\nThe Calico Acts of 1700 and 1721 lasted until 1774.\nDid you know calico is named after Calicut? 👇\n#calico #indiantextiles #indianhistory #india #bharat"),
}
