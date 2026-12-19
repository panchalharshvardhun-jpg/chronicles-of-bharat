# Chronicles of Bharat — batch 8 (2026-12-19): first reels with 3D clips ("clip" scenes: living map + cinematic 3D).
# Sources: Strabo Geography 2.5.12 ("as many as one hundred and twenty vessels" from Myos Hormos to India); Cobb 2018 (black pepper in the Roman
#  Empire); Berenike dolium with ~7.5 kg Indian peppercorns (excavated 1999, Sidebotham); Muziris papyrus, Vienna G 40822, mid 2nd c. CE,
#  6,911,852 sesterces after tax (Galli 2017, J. Eurasian Studies; Rathbone); ransom of 408 CE with 3,000 lb pepper (Zosimus via Gibbon).
REELS = [
{ "id": "b08_pepper", "era": "akhand", "music": "flute.mp3", "moff": 115, "title": "Rome's Black Gold", "pillar": "Economy", "theme": "emerald",
  "scenes": [
   ("Two thousand years ago, Roman ships crossed an ocean to reach India. One big reason was pepper.",
    {"t":"clip","clip":"pepper_fleet"}),
   ("They rode the monsoon winds to Muziris, a famous port in today's Kerala.",
    {"t":"clip","clip":"pepper_coast","tr":"fade"}),
   ("The geographer Strabo wrote that up to {120|one hundred and twenty} ships a year left a single Egyptian port for India.",
    {"t":"big","text":"120","sub":"ships a year, according to Strabo","count":120,"tr":"iris"}),
   ("At Berenike in Egypt, archaeologists found a large jar. It still held over seven kilos of Indian pepper.",
    {"t":"clip","clip":"pepper_jar","tr":"fade"}),
   ("One surviving papyrus values a single ship's cargo at almost seven million sesterces.",
    {"t":"icon","icon":"scroll","head":"The Muziris Papyrus","sub":"2nd century CE, now in Vienna","tr":"wipe"}),
   ("And when the Goths besieged Rome in {408|four-oh-eight}, the ransom included three thousand pounds of pepper.",
    {"t":"big","text":"3,000","sub":"pounds of pepper to save Rome","count":3000,"tr":"zoom"}),
   ("Follow Chronicles of Bharat for more.", {"t":"end"}),
  ]},
]
COVERS = {"b08_pepper": ("ROME NEEDED", "INDIA'S PEPPER")}
for _r in REELS: _r["cover"] = COVERS[_r["id"]]
FOLLOW = "Follow Chronicles of Bharat for more stories from India's history."
POSTS = {
 "b08_pepper": dict(
  yt_title="Why Rome Sent Ships to India for Pepper 🌶️ #shorts #india",
  yt_desc="Strabo wrote that up to 120 ships a year sailed from one Egyptian port to India. They came back with Indian pepper, and in 408 CE pepper was even part of the ransom paid to save Rome.\n\n"+FOLLOW+"\n\n#Muziris #Kerala #SpiceTrade #AncientRome #India #Bharat #Shorts",
  ig="Rome crossed an ocean for Indian pepper. 🌶️⛵\nOne jar found in Egypt still held over 7 kilos of it.\nWould you sail for months for a spice? 👇\n#muziris #kerala #spicetrade #india #bharat",
  tt_title="Why ancient Rome sent ships across the ocean for Indian pepper"),
}
