# Chronicles of Bharat — batch 12 (2026-12-31, automatic run).
# Sources:
#  b12_vasco: World History Encyclopedia "Vasco da Gama" (M. Cartwright 2021: left the Tagus near Lisbon 8 July 1497; four ships, "no more than
#   170 men"; at Malindi "was given a pilot and a chart"; arrived near Calicut 18 May 1498; ruler "whom they called the zamorin"; gifts of clothing
#   and foodstuffs "nowhere near as sumptuous as was the custom"; took on pepper, ginger, cloves and cinnamon; "only around 55 made it back home");
#   OUP blog 2012 (began 8 July 1497; four ships and 170 men; reached Calicut 20 May 1498; gifts "of poor value"; route "bypassed the Muslim nations
#   that controlled the overland spice trade"; about two-thirds died); History.com This Day 20 May (rounded the Cape of Good Hope, anchored at Malindi,
#   linked Portugal directly with the Indian spice market); PeepulTree/Live History India "Zamorins of Calicut" (arrived near Calicut May 1498; Arab
#   merchants came to Calicut for pepper and ginger). Avoided: arrival day (18 vs 20 May -> "May 1498"), pilot's identity (Gujarati Malemo Cana vs Ibn
#   Majid, disputed), cargo profit multiples (no source).
#  b12_xuanzang: Internet Encyclopedia of Philosophy "Xuanzang" (629, "defying imperial proscription", set out from Chang'an; Silabhadra's disciple 636;
#   18-day assembly at Harsha's capital Kanauj, first week of 643; returned to Chang'an 645; 657 texts per Watters; dictated the Da Tang Xiyu ji in 646);
#   Wikipedia "Xuanzang" (defied the ban on travel abroad; route Turfan/Agni, Samarkand, Bamiyan, Gandhara, Kashmir; studied with Silabhadra at Nalanda;
#   "at least 657 Indian texts"); Smithsonian Sogdians sidebar (629, Turfan, Samarkand; Nalanda; back in Chang'an 645); Google Arts & Culture / Nava
#   Nalanda Mahavihara (Turfan, Balkh, Bamiyan, Gandhara, Nalanda, Kanyakubja assembly). Avoided: journey length (16 vs 17 years), total distance,
#   years at Nalanda, "defeated 500 Brahmins" story, Big Wild Goose Pagoda details.
#  b12_kargil: PIB Backgrounder "Kargil Vijay Diwas 2026" (3 May 1999 locals reported suspicious movement; many positions above 5,000 m; IAF Operation
#   Safed Sagar from 26 May 1999; Tololing fully recaptured 13 June; Tiger Hill recaptured 4 July 1999; on 26 July the Tricolour flew again; 4 Param Vir
#   Chakras); PIB "Kargil Vijay Diwas 2025" PDF (four PVC names incl. Capt Vikram Batra, posthumous; Batra radioed "Yeh Dil Maange More" after Point 5140;
#   Kargil War Memorial at Dras). Avoided: death toll (527 widely quoted vs PIB 2025's 545), altitudes in feet, exact terrain positions (3D shot is a
#   stylised relief with approximate label positions).
REELS = [
{ "id": "b12_vasco", "era": "akhand", "music": "sitarflute.mp3", "moff": 115, "title": "Sailing for India's Spices", "pillar": "Economy", "theme": "emerald",
  "scenes": [
   ("In {1497|fourteen ninety-seven}, a Portuguese captain set out to sail around Africa, just to reach India.",
    {"t":"icon","icon":"ship","head":"The race to India","sub":"Lisbon, July 1497"}),
   ("Spices from India's Malabar coast were worth a fortune in Europe, but passed through many middlemen.",
    {"t":"map","box":[67,98,6,37],"pins":[[75.78,11.25,"Calicut"]],"hl":["IND"],"tr":"iris"}),
   ("Vasco da Gama left Lisbon with four ships and about {170|one hundred and seventy} men, and sailed around Africa.",
    {"t":"clip","clip":"vasco_sea"}),
   ("At Malindi in East Africa, he was given a pilot, who guided him across the Indian Ocean to Calicut.",
    {"t":"clip","clip":"vasco_calicut"}),
   ("In May {1498|fourteen ninety-eight}, he reached Calicut, ruled by the Zamorin, where Arab merchants already traded pepper.",
    {"t":"timeline","head":"Da Gama's voyage","items":[["Jul 1497","Leaves Lisbon"],["Apr 1498","Malindi"],["May 1498","Calicut"],["1499","Back home"]],"hi":2,"tr":"slide"}),
   ("His gifts of cloth and food were far too humble for the Zamorin's court.",
    {"t":"icon","icon":"city","head":"The Zamorin's court","sub":"Calicut, 1498","tr":"wipe"}),
   ("Only around {55|fifty-five} of his men made it home, but Europe had found the sea road to India.",
    {"t":"big","text":"55","sub":"of about 170 men made it home","tr":"zoom"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
{ "id": "b12_xuanzang", "era": "akhand", "music": "flute.mp3", "moff": 170, "title": "The Monk Who Walked to India", "pillar": "Culture", "theme": "peacock",
  "scenes": [
   ("In {629|six twenty-nine}, the Chinese monk Xuanzang defied his emperor's travel ban and slipped away towards India.",
    {"t":"icon","icon":"walk","head":"A forbidden journey","sub":"China, 629 CE"}),
   ("He crossed deserts and mountains, through Turfan, Samarkand and Bamiyan, into Gandhara and Kashmir.",
    {"t":"clip","clip":"xz_route"}),
   ("Then he travelled down the Ganga plain to Nalanda, the great monastery university of Bihar.",
    {"t":"clip","clip":"xz_india"}),
   ("At Nalanda he became a disciple of the great teacher Shilabhadra.",
    {"t":"icon","icon":"university","head":"Nalanda","sub":"disciple of Shilabhadra","tr":"wipe"}),
   ("King Harsha later honoured him at a great assembly in Kanauj, in {643|six forty-three}.",
    {"t":"timeline","head":"Xuanzang in India","items":[["629","Leaves China"],["636","Shilabhadra"],["643","Harsha's assembly"],["645","Home again"]],"hi":2,"tr":"slide"}),
   ("In {645|six forty-five} he returned home, carrying {657|six hundred and fifty-seven} Indian texts.",
    {"t":"big","text":"657","sub":"Indian texts carried to China","tr":"zoom"}),
   ("His travel book is still a treasured record of India in the seventh century.",
    {"t":"icon","icon":"book","head":"Great Tang Records","sub":"on the Western Regions, 646 CE","tr":"fade"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
{ "id": "b12_kargil", "music": "sitar.mp3", "moff": 60, "title": "Kargil: War in the Clouds", "pillar": "History", "theme": "crimson",
  "scenes": [
   ("In May {1999|nineteen ninety-nine}, people in Kargil reported armed intruders on the icy peaks of Ladakh.",
    {"t":"icon","icon":"peak","head":"Kargil, 1999","sub":"Ladakh"}),
   ("Many of their posts stood more than five thousand metres high, above the road to Leh.",
    {"t":"clip","clip":"kargil_map"}),
   ("India's Army launched Operation Vijay, and the Air Force joined with Operation Safed Sagar.",
    {"t":"icon","icon":"sword","head":"Operation Vijay","sub":"Air Force: Operation Safed Sagar","tr":"wipe"}),
   ("Climbing sheer rock under fire, soldiers retook Tololing on {13|thirteen} June and Tiger Hill on {4|four} July.",
    {"t":"clip","clip":"kargil_tiger"}),
   ("Captain Vikram Batra radioed his victory with three famous words: yeh dil maange more.",
    {"t":"icon","icon":"mic","head":"Yeh Dil Maange More","sub":"Capt. Vikram Batra, Param Vir Chakra","tr":"fade"}),
   ("Four soldiers won the Param Vir Chakra, India's highest award for gallantry.",
    {"t":"big","text":"4","sub":"Param Vir Chakras","tr":"zoom"}),
   ("By {26|twenty-six} July, the Tricolour flew again over the peaks. India remembers it as Kargil Vijay Diwas.",
    {"t":"timeline","head":"Operation Vijay","items":[["3 May","Intruders seen"],["26 May","Safed Sagar"],["13 Jun","Tololing"],["4 Jul","Tiger Hill"],["26 Jul","Vijay Diwas"]],"hi":4,"tr":"slide"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
]
COVERS = {
 "b12_vasco": ("SAILING AROUND", "AFRICA FOR INDIA"),
 "b12_xuanzang": ("THE MONK WHO", "WALKED TO INDIA"),
 "b12_kargil": ("KARGIL 1999", "WAR IN THE CLOUDS"),
}
for _r in REELS: _r["cover"] = COVERS[_r["id"]]
FOLLOW = "Follow Chronicles of Bharat for more stories from India's history."
POSTS = {
 "b12_vasco": dict(
  yt_title="Why Vasco da Gama Sailed Around Africa for India 🌶️ #shorts #history",
  yt_desc="In 1497 Vasco da Gama left Lisbon with four ships and about 170 men to find a sea route to India's spices. He reached Calicut, ruled by the Zamorin, in May 1498, and only around 55 of his men made it home.\n\n"+FOLLOW+"\n\n#VascoDaGama #Calicut #SpiceTrade #Kerala #History #India #Shorts",
  ig="Europe sailed around a whole continent to reach India. 🌶️\nVasco da Gama reached Calicut in May 1498, chasing Malabar pepper.\nHave you visited Kozhikode? 👇\n#vascodagama #calicut #spicetrade #india #bharat"),
 "b12_xuanzang": dict(
  yt_title="The Chinese Monk Who Defied a Ban to Reach Nalanda 📜 #shorts #history",
  yt_desc="In 629 the monk Xuanzang defied a travel ban and crossed Central Asia to study at Nalanda under Shilabhadra. He returned to China in 645 with 657 Indian texts.\n\n"+FOLLOW+"\n\n#Xuanzang #Nalanda #KingHarsha #Buddhism #History #India #Shorts",
  ig="A monk crossed deserts and mountains just to study in India. 📜\nXuanzang carried 657 Indian texts home to China in 645.\nWhich ancient university would you study at? 👇\n#xuanzang #nalanda #indianhistory #india #bharat"),
 "b12_kargil": dict(
  yt_title="Kargil 1999: The War Fought Above 5,000 Metres 🇮🇳 #shorts #KargilVijayDiwas",
  yt_desc="In 1999 India's Army retook the heights of Kargil in Operation Vijay, recapturing Tololing on 13 June and Tiger Hill on 4 July. Four soldiers, including Captain Vikram Batra, won the Param Vir Chakra.\n\n"+FOLLOW+"\n\n#Kargil #KargilVijayDiwas #VikramBatra #IndianArmy #OperationVijay #India #Shorts",
  ig="A war fought more than 5,000 metres up. 🇮🇳\nIn 1999 Indian soldiers retook Tololing and Tiger Hill in Operation Vijay.\nSalute the heroes of Kargil in the comments 👇\n#kargil #kargilvijaydiwas #indianarmy #india #bharat"),
}
