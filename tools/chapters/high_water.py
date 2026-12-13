#!/usr/bin/env python3
"""Part Three, "High Water" (October 1863 - October 1864), as data.

  python tools/chapters/high_water.py    -> data/ch4-high-water/

Story and sources: docs/v2-story-bible.md, section 5, Part Three, and section 9
(corrections to the 1864 game). This is the year the original game plays, now the
climax of the main body. The same freighting household winters at Laporte, hears
of Slade's hanging, meets Little Willow, Friday and the new cavalry company, lives
through the flood of June 9, 1864, the Hungate panic, the closing of the road in
August, and the army's move downstream to Joseph Mason's site, where Peter Ames
finishes the map.

The 1864 game's events are kept and corrected (bible, section 9):
  - Virginia Slade left with Jack in late 1862: Virginia Dale is Spotswood's
    station now, and Slade's death is news on a coach (h_slade_news).
  - Joseph Mason is a French-Canadian stockman (the post's sutler from 1865),
    shrewd and not a villain. The collector who wants the stone point is a Denver man.
  - Peter Ames (a composite) rides with Lt. Joseph Hannah's search for higher ground.
  - The flood is the night of June 9, 1864, not "May".
  - Friday has his history and his politics: the reservation his band is asking
    for, and the rations.
  - There is no Fort Collins until Special Order No. 1 (August 20, 1864); the stop
    before it is Mason's place.
New, from the bible: h_slade_news, h_hungate, h_friday_rations (personal if the
household owes the camp or promised Friday), h_road_closed, h_auntie_stone.

The Hungate killings are told as news and as fear, never shown, and the game does
not say who did it (bible, section 6).

Resource slots, renamed by chapter.txt:
  food = Food (lb)   ammunition = Ammo   medicine = Medicine   trade goods = Goods
  horses = Oxen      morale = Spirits    health = Health
  standings: rep A = Janis, rep B = Friday (his band), rep C = Mason
"""
from chapterlib import ch, write_chapter

IMG = {
    "laporte":  "v2:02-laporte",
    "janis":    "v2:03-janis",
    "canyon":   "v2:04-canyon",
    "willow":   "v2:05-willow",
    "council":  "v2:06-council-tree",
    "friday":   "v2:07-friday",
    "vdale":    "v2:08-virginia-dale",
    "mason_claim": "v2:10-mason-claim",
    "mason":    "v2:11-mason",
    "fort":     "v2:12-fort-collins",
    "ames":     "v2:13-ames",
    "map":      "v2:14-map",
    "point":    "v2:15-stone-point",
    "trail":    "v2:16-trail",
    "ford":     "v2:17-ford",
    "flood":    "v2:18-high-water",
    "night":    "v2:19-night-camp",
    "slade":    "v2:50-r-laporte-station|02-laporte",
    "camp":     "v2:53-r-camp-collins-1862|02-laporte",
    "hungate":  "v2:54-h-hungate-news|02-laporte",
    "rations":  "v2:55-h-rations|07-friday",
    "burned":   "v2:56-h-burned-station|16-trail",
    "stone":    "v2:57-h-auntie-stone|12-fort-collins",
}


def c(label, result, food=0, ammo=0, medicine=0, goods=0, oxen=0, spirits=0, health=0,
      janis=0, friday=0, mason=0, flags="", days=0):
    return ch(label, result, food=food, ammo=ammo, med=medicine, plews=goods, horses=oxen,
              spirits=spirits, health=health, father=janis, arapaho=friday, ute=mason, flags=flags, days=days)


CHAPTER = {
    "id": "high-water",
    "title": "High Water",
    "intro": "October, 1863. The telegraph has reached Denver, the war in the States goes on, and Laporte is a stage town with soldiers camped on the river bottom. Your household is home for the winter. Next year the river will rise.",
    "start_year": 1863, "start_month": 10, "start_day": 12,
    "food": 270, "ammunition": 20, "medicine": 2, "trade_goods": 12, "horses": 100, "morale": 70, "health": 85,
    "name_food": "Food", "name_ammunition": "Ammo", "name_medicine": "Medicine", "name_trade_goods": "Goods",
    "name_horses": "Oxen", "name_morale": "Spirits", "name_health": "Health",
    "rep_a": "Janis", "rep_b": "Friday", "rep_c": "Mason",
    "food_per_day": 3, "miles_per_day": 12, "horse_wear": 2, "trail_chance": 50, "hunger_health": 2,
    "home_days": 20, "contradiction": 1,
    "hunt_ammo": 3, "hunt_success": 60, "hunt_food": 30,
    "start_footer": "Laporte, October 1863.",
    "lost_title": "The River Keeps It",
    "why_food": "The road is closed and the flour is gone. Your household sells the wagons to the army for food and goes east with the next escorted train.",
    "why_health": "Fever, the flood and the work after it wear your household down to nothing. You sell out and go home.",
    "why_horses": "The last of the oxen is gone. A freighter without a team is a family with nowhere to go.",
    "why_morale": "After the flood, and the fear, nobody has the heart to stay. You go east with the next train.",
    "camp_body": "A day in camp rests the oxen and mends the wagons, and costs a day's food. A day's hunting costs 3 rounds and may bring in meat.",
    "camp_rest": "A day in camp. You grease the axles and let the oxen graze.",
    "hunt_good": "A deer in the cottonwoods. Meat for the household.",
    "hunt_bad": "The soldiers have hunted the bottoms bare. You come back with nothing.",
    "trade_title": "Trading Post",
    "trade_body": "Flour, bacon, coffee, powder and lead. Prices go up every week the road is closed.",
    "title_image": IMG["laporte"], "camp_image": IMG["night"], "victory_image": IMG["fort"], "lost_image": IMG["night"],
    "ending1": "map_true | A Map With Names | Ames wrote the river's names into the margin and credited the people who gave them. It is a smaller victory than it sounds, and a real one.",
    "ending2": "map_mason | Mason's Line | Mason's site became the fort, and the claim beside it will become a town. The map says so, tidy and confident. What it leaves out will take a hundred years to put back.",
    "ending3": "map_partial | A Partial Map | Some names fit on the paper and most stayed with the people who knew them. Maps are always incomplete; this one knows it.",
    "ending4": "map_blank | The Blank Places | You left the blanks blank. Whether that protected the names or erased them, no one will know for years.",
    "ending5": " | Fort Collins | You reached the new post with your household and your own opinion of the road.",
    "coda1": "moral_contradiction | You carried both ledgers: Mason's papers and Friday's trust. Survival did not keep your hands entirely clean.",
    "coda2": "stood_with_friday_1864 | When the fear came after Box Elder Creek, you stood at the camp gate with Friday's people. Some of your neighbours have not forgiven you. Friday's people have not forgotten.",
    "coda3": "joined_the_panic | When the fear came after Box Elder Creek, you were part of it. You think about that more than you say.",
    "coda4": "helped_flood | The people you pulled from the bank at the flood have not forgotten it.",
    "coda5": "sold_point | The stone point went to a collector in Denver. You think of it more than you expected.",
    "coda6": "left_point | The stone point still lies in its gravel, edge up, waiting for rain.",
    "coda7": "willow_family | Little Willow's family still asks after yours, and laughs at your Arapaho.",
    "history": "History: Company F of the 11th Ohio Cavalry came to Camp Collins at Laporte in May 1864. On the night of June 9 the Cache la Poudre flooded and nearly destroyed the camp. On June 11 the Hungate family was killed on Box Elder Creek southeast of Denver; who did it is still debated, and the fear that followed spread across the territory. In August, stations along the South Platte road were burned and the stage stopped. On August 20, Lt. Col. William O. Collins signed Special Order No. 1, moving the camp downstream to the site Joseph Mason proposed: Fort Collins. Elizabeth Stone came that year to run the officers' mess. On November 29, at Sand Creek, Colorado volunteers killed more than a hundred and fifty Cheyenne and Arapaho, most of them women, children and old people.",
}

LOCATIONS = [
    # id, name, summary, miles, post, image, mapX, mapY
    ("laporte", "Laporte", "Antoine Janis's store at the Cache la Poudre ford, where the Overland stage and the army's Camp Collins both stop. Everyone here is passing through someone else's country.", 0, True, IMG["laporte"], 32, 46),
    ("canyon_mouth", "Canyon Mouth", "Where the river leaves the mountains. Ute and Arapaho families have used these crossings for longer than any ledger has existed.", 5, True, IMG["canyon"], 14, 36),
    ("council_tree", "Council Tree", "An old cottonwood on a bend of the river. People have met beneath it for as long as the river has bent here.", 15, False, IMG["council"], 40, 64),
    ("camp_collins", "Camp Collins", "The cavalry's tents and log buildings on the river bottom below Laporte, the stage road beside them, and Friday's band camped within sight.", 25, False, IMG["camp"], 33, 48),
    ("virginia_dale", "Virginia Dale", "The Overland home station in the hills, Robert Spotswood's now. Mail and rumour change hands here faster than water.", 52, True, IMG["vdale"], 52, 14),
    ("mason_claim", "Mason's Place", "Joseph Mason's claim on the river below Laporte: cattle, a cabin, and a view of the high ground the army is looking for.", 80, True, IMG["mason_claim"], 66, 50),
    ("fort_collins", "Fort Collins", "Higher ground above the flood line, by Special Order No. 1. The army is building here what the river took at Laporte. A map is about to become a fact.", 82, False, IMG["fort"], 86, 62),
]

EVENTS = [
    # ---- Laporte, October 1863 - May 1864 ------------------------------------------------
    ("janis_store", "laporte", "Janis at the Store", IMG["janis"], "story", "",
     "The store smells of harness leather, coffee, wet wool and river mud. Antoine Janis first saw this valley as a boy of twelve in 1836, staked his claim here in 1844, and has traded at this counter since 1859. He speaks plainly, like a man who knows the valley had owners, obligations and names before anyone's map.",
     [c("Buy flour and hear the safer road", "Janis chalks a line on the counter. 'The road holds above this mark. Below it, nothing holds.'", food=20, goods=-2, janis=4, flags="met_janis", days=1),
      c("Ask what the valley asks of travellers", "He thinks before answering. 'Ask before you take. Pay what a thing is worth, not what it costs you.'", spirits=3, janis=2, friday=1, flags="met_janis,asked_janis", days=1),
      c("Pay coin and move on", "Janis counts it twice and doesn't look up. A fair sale, nothing more.", food=12, goods=-1, flags="met_janis", days=1)]),
    ("h_wire_denver", "laporte", "The Wire Reaches Denver", IMG["laporte"], "story", "",
     "News on the coach: on the tenth of October the telegraph reached Denver, a branch up the South Platte from Julesburg. The war news is a day old now instead of a week. On the river bottom the soldiers of the 1st Colorado have built log quarters for the winter, and the 13th Kansas rides escort for the coaches to Virginia Dale.",
     [c("Sell the camp hay and wood for the winter", "Government vouchers, paid in Denver, eventually.", goods=4, mason=1, days=2),
      c("Send a message home by the new wire", "A dollar a word to Missouri, from Denver. Your family will know you are alive by the end of the week.", goods=-2, spirits=5, days=2),
      c("Keep to your own business", "The soldiers will need hay whether you sell it or not.", days=2)]),
    ("h_winter", "laporte", "The Winter of 1863", IMG["laporte"], "story", "",
     "A long winter. The soldiers drink, the stage runs when the snow lets it, and Friday's band camps on the river within sight of the post, hunting what they can and drawing what rations the army gives. Friday has asked the government for a reservation for his people here, on the Cache la Poudre. The government has not answered.",
     [c("Haul wood and freight for the town", "Cold, steady work, paid in scrip that Janis will take at the store.", goods=5, health=-4, days=180),
      c("Share flour with Friday's camp", "The wagons are light by spring. Friday's people remember who came.", food=-40, friday=6, janis=2, spirits=3, flags="kept_faith_arapaho", days=180),
      c("Freight to Denver on the winter road", "Three trips through snow. You come back richer and thinner.", goods=9, health=-12, oxen=-6, days=180)]),
    ("h_slade_news", "laporte", "A Paper from Montana", IMG["slade"], "story", "!virginia_trust",
     "April 1864. A passenger on the coach has a Montana paper. Jack Slade is dead: hanged by the vigilantes at Virginia City on the tenth of March, for disturbing the peace. His wife, the story goes, rode twelve miles at a gallop to save him and came too late, and now keeps him in a coffin full of whiskey. By the time the coach leaves, everyone at the station has a version.",
     [c("Repeat it as you heard it", "It goes up the road with the coach and comes back bigger.", spirits=1, days=30),
      c("Say that the ride may be true and the whiskey is a story", "The passenger shrugs. 'It's what they're saying in Virginia City.'", days=30),
      c("Say nothing", "The station keeper says Slade kept the road and lost himself. Nobody argues.", days=30)]),
    ("h_slade_news_known", "laporte", "A Paper from Montana", IMG["slade"], "story", "virginia_trust",
     "April 1864. A passenger on the coach has a Montana paper. Jack Slade is dead: hanged by the vigilantes at Virginia City on the tenth of March, for disturbing the peace. His wife, the story goes, rode twelve miles at a gallop to save him and came too late, and keeps him in a coffin full of whiskey. You remember Virginia at the station, handing you a currycomb without a word.",
     [c("Tell them what Virginia was like", "They want the legend, not the woman. You tell them about the woman anyway.", spirits=-1, days=30),
      c("Say the ride sounds like her, and leave the rest", "That much, at least, you can believe.", days=30),
      c("Say nothing", "You go outside and look north for a while.", spirits=-2, days=30)]),
    ("h_ohio", "laporte", "The Ohio Company", IMG["camp"], "story", "",
     "In April the Colorado company marched out. In the middle of May a company of the 11th Ohio Cavalry rides in under Captain William Evans, a long way from Ohio, to guard the road. They know nothing about the river, the bands or the country, and they are the law on the road now.",
     [c("Tell the captain about the river and its people", "Evans listens more than you expected. He asks who the Arapaho are camped below the post, and you tell him.", friday=2, mason=1, flags="told_evans", days=14),
      c("Sell the company hay", "Sold by the ton, counted twice.", goods=4, days=14),
      c("Leave the soldiers to it", "They will learn the country the way everybody does.", days=14)]),

    # ---- Canyon Mouth, late May 1864 ---------------------------------------------------------
    ("canyon_willow", "canyon_mouth", "Little Willow at the Ford", IMG["willow"], "story", "",
     "Little Willow stands knee-deep at the canyon mouth, reading the current like a page. She guides families across for trade goods now, with her husband's horses and her daughter riding behind her, and she has no patience for people who guess. 'The river is higher than it looks,' she says. 'It always is, this month.'",
     [c("Hire her to guide the ford", "She walks you across by a line you would never have chosen. The wagon barely wets its axle.", goods=-2, oxen=6, spirits=2, friday=3, flags="willow_guide", days=3),
      c("Share your food and ask about the old trails", "She tells you the high route the Ute families use in summer, and the crossing the Arapaho prefer in spring. Her daughter corrects her twice.", food=-10, spirits=3, friday=2, flags="heard_trails,willow_family", days=3),
      c("Cross on your own", "You find the ford the hard way. The oxen remember it better than you do.", oxen=-8, spirits=-1, health=-3, days=3)]),

    # ---- Council Tree, early June 1864 ---------------------------------------------------------
    ("friday_counsel", "council_tree", "Chief Friday's Counsel", IMG["friday"], "story", "",
     "Friday meets you beneath the cottonwood. He is past forty now, and tired. He has asked Washington for a reservation for his band here, on the river where they have always wintered; the answer is that they should go south, to the Arkansas, under a treaty they did not sign. Meanwhile his people draw rations at the soldiers' gate. He speaks of all of it calmly, which is worse.",
     [c("Listen, and ask what he needs", "He tells you: the reservation, the rations, and people in the town who will say out loud that his band has always been peaceful. You leave with sharper eyes.", spirits=4, friday=5, flags="heard_friday", days=7),
      c("Offer tobacco and exchange news", "Respect offered carefully and received in kind. He asks after Janis, and you answer more honestly than you meant to.", goods=-1, spirits=2, janis=2, friday=3, flags="heard_friday", days=7),
      c("Press on with your own business", "You keep the company clock. It is not the only clock in this country.", spirits=-2, friday=-3, mason=1, days=7)]),
    ("friday_river", "council_tree", "What the River Remembers", IMG["friday"], "story", "heard_friday&willow_guide|heard_trails|told_evans",
     "Friday walks the bend with you and names it: where the channel ran before the last flood, where families camp in spring, where the cottonwoods drown first. 'The river moves,' he says. 'The soldiers' map says it does not. One of those will be wrong.'",
     [c("Ask for the names, and promise to carry them accurately", "He gives them slowly and corrects you without unkindness. You write nothing down. You will have to remember.", spirits=3, friday=3, flags="friday_names"),
      c("Ask where the high water will come", "He points at the bend, then at the sky, then at the soldiers' camp. 'Not tonight. Soon.'", spirits=2, friday=2, flags="flood_warned"),
      c("Thank him and go", "He nods. The leaving is respected, and remembered.", friday=1)]),

    # ---- Camp Collins, June - July 1864 ----------------------------------------------------------
    ("h_rain", "camp_collins", "Rain on the Range", IMG["camp"], "story", "",
     "June. Snow lies deep on the range and it has rained for two days. The river at the camp is high and brown and loud. The soldiers have their tents and stables on the bottom by the water, where the grass is best.",
     [c("Move your wagons to the bench above the camp", "The soldiers laugh at you for hauling uphill in the rain.", health=-2, flags="wagons_high", days=1),
      c("Tell the captain the river is rising", "Evans thanks you and looks at the river a long time. The tents stay where they are.", mason=1, days=1),
      c("Stay on the bottom with everyone else", "Everyone else can't be wrong.", days=1)]),
    ("high_water", "camp_collins", "High Water", IMG["flood"], "story", "",
     "The night of June 9. The river comes out of the canyon in the dark. Cottonwoods go by, then a stable roof, then something that was a wagon. The camp on the bottom is under water and men are shouting names. By morning the bridge is gone and Camp Collins is a ruin of mud.",
     [c("Save your wagon and flour", "You lose a day's gear and a sack of flour to the current but keep the wagon. Others watch you do it.", food=-15, goods=-2, oxen=-10, spirits=-4, health=-3, flags="saved_goods", days=4),
      c("Help pull people from the bank", "Your hands are raw by morning and your own flour is somewhere downriver. A soldier whose name you never learn presses a cup of coffee into them, and an Arapaho woman a pouch of dried meat.", food=-35, spirits=3, health=-6, janis=2, friday=2, flags="helped_flood", days=4),
      c("Climb for high ground and wait it out", "You are dry and ashamed in about equal measure. The river takes the wagon's flour and two oxen anyway.", food=-45, oxen=-15, spirits=-3, mason=1, flags="fled_flood", days=4)]),
    ("h_hungate", "camp_collins", "News from Box Elder Creek", IMG["hungate"], "story", "",
     "June 13. The coach brings it: on the eleventh, on Box Elder Creek southeast of Denver, the Hungate family, Nathan and Ellen and their two little girls, were killed on their ranch. In Denver their bodies were put on show, and the town is in a panic. The papers say Indians did it, and that every Indian is to blame. Nobody knows who did it.",
     [c("Grieve for them, and say that nobody knows who did it", "A soldier says that is the kind of talk that gets people killed. You are not sure which people he means.", spirits=-3, friday=2, mason=-1, flags="said_nobody_knows", days=1),
      c("Repeat what the papers say", "By evening half the camp is saying it, and the other half is afraid to say anything else.", spirits=-2, friday=-3, mason=2, days=1),
      c("Go to Friday's camp and tell them what is being said", "Friday listens and says nothing for a long time. 'They will come to the gate,' he says. 'Not to talk.'", friday=4, mason=-2, flags="warned_friday", days=1)]),
    ("h_friday_rations", "camp_collins", "At the Camp Gate", IMG["rations"], "story", "!owed_the_camp&!promised_friday",
     "A week after the news, Friday's band comes to the camp gate for rations as they have all spring. This time a crowd of soldiers and settlers is waiting: they want the band sent away, or worse. Friday stands at the front with his hands empty and open. Captain Evans has not yet come out.",
     [c("Stand at the gate with the band", "Your neighbours look at you as if you had changed sides. When Evans comes out, he sees who is standing where, and the rations are given out.", spirits=-2, friday=6, mason=-3, flags="stood_with_friday_1864", days=10),
      c("Keep quiet and stay back", "Evans comes out at last and the crowd breaks up. Nobody asks what you thought.", spirits=-3, days=10),
      c("Stand with the crowd", "It feels safer in the crowd. It is not the same thing as being right.", spirits=-4, friday=-6, mason=3, flags="joined_the_panic", days=10)]),
    ("h_friday_rations_kin", "camp_collins", "At the Camp Gate", IMG["rations"], "story", "owed_the_camp|promised_friday",
     "A week after the news, Friday's band comes to the camp gate for rations as they have all spring. A crowd of soldiers and settlers is waiting: they want the band sent away, or worse. Friday stands at the front with his hands empty and open. Behind him are faces you know: Little Willow's uncle, whose lodge you lay in with fever, and his family. They have seen you.",
     [c("Walk across and stand with them", "Your neighbours look at you as if you had changed sides. Little Willow's uncle says nothing; he moves over to make room. When Evans comes out, the rations are given out.", spirits=2, friday=8, mason=-4, flags="stood_with_friday_1864", days=10),
      c("Keep quiet and stay back", "Evans comes out at last and the crowd breaks up. Little Willow's uncle does not look at you again that day.", spirits=-6, friday=-2, days=10),
      c("Stand with the crowd", "You cannot meet their eyes. They do not try to meet yours.", spirits=-8, friday=-8, mason=3, flags="joined_the_panic", days=10)]),
    ("ames_survey", "camp_collins", "A Map With Blanks", IMG["ames"], "story", "met_janis",
     "Captain Evans has sent Lieutenant Joseph Hannah to find the camp higher ground, and with him rides Peter Ames, a young civilian surveyor with a map of the valley pinned to a barrel. The river is drawn; the rest is white. 'The army needs a name for every ford and bend,' he says. 'I'll write down whatever people tell me.'",
     [c("Give him the names Janis taught you", "Ames writes quickly and thanks you twice. Whatever you said is now what the map says.", goods=1, spirits=1, janis=1, mason=1, flags="map_helped_ames", days=20),
      c("Ask whose names he means to write", "Ames pauses. 'The army's, I suppose.' Then, quietly: 'Is that wrong?'", spirits=2, friday=1, flags="map_questioned", days=20),
      c("Decline and step around him", "The white on his map stays white. For now.", days=20)]),

    # ---- Virginia Dale, July - August 1864 ------------------------------------------------------
    ("virginia_dale_station", "virginia_dale", "Spotswood's Station", IMG["vdale"], "story", "",
     "Virginia Dale is Robert Spotswood's station now: a careful, sober man who pays on the first of the month and keeps the best horses on the road. The Slades are two years gone. On the wall is a nail where Jack hung his coat; nobody has hung anything on it since.",
     [c("Help with the horses", "Spotswood watches you work and nods. By dusk the station remembers useful hands.", oxen=4, spirits=2, janis=1, flags="helped_station", days=22),
      c("Ask him about the Slades", "'He kept this road,' Spotswood says. 'Then he couldn't keep himself.' That is all he will say.", days=22),
      c("Trade for hay and grain", "Fair prices, and he writes them down.", oxen=8, goods=-2, days=22)]),
    ("old_point", "virginia_dale", "Older Than the River's Name", IMG["point"], "story", "",
     "In a washout behind the station, rain has uncovered a leaf-shaped stone point as long as your finger, a channel flaked down each face. Whoever made it hunted here long before the stage road, the army, or any name for this river.",
     [c("Keep it", "It is warm from the sun and heavier than it looks. You wrap it in a rag and tell yourself it is only a curiosity.", spirits=1, flags="took_point"),
      c("Leave it where it lies", "You set it back in the gravel, edge up, where the next rain will find it. Something in your chest unclenches.", spirits=3, friday=1, flags="left_point"),
      c("Show Spotswood", "He turns it in the light. 'The drivers sell these in Denver,' he says, and hands it back with both hands.", spirits=2, flags="took_point")]),
    ("h_road_closed", "virginia_dale", "The Road Is Closed", IMG["burned"], "story", "",
     "August. Word comes up from the Platte: raiders have burned the stations along a hundred and twenty miles of the South Platte road, run off the stock and killed people at the ranches. The coaches have stopped. No freight is coming from the Missouri, and flour in Denver costs more every day.",
     [c("Ration the household and wait it out", "Short commons for everyone. The children notice first.", food=-30, spirits=-4, health=-4, days=3),
      c("Buy what flour the station will sell", "Spotswood sells you what he can spare, at a price he apologises for.", food=30, goods=-6, days=3),
      c("Hunt the hills above the station", "Two days, a deer and some grouse.", food=25, ammo=-4, health=-2, days=3)]),

    # ---- Mason's Place, August 1864 ---------------------------------------------------------------
    ("mason_reveal", "mason_claim", "Joseph Mason", IMG["mason"], "story", "",
     "Joseph Mason is a French-Canadian stockman with cattle on the river and an eye on the sutler's store the new post will need. He receives you on the porch of his cabin, looking at the high ground across the bottom. He knows exactly what the flood has done to Camp Collins, and exactly where the army will want to go next. He has already shown Lieutenant Hannah the place.",
     [c("Trade with him", "His prices are fair and his memory is long. The new order pays promptly.", food=16, goods=-2, friday=-1, mason=5, flags="traded_with_mason", days=4),
      c("Keep your distance", "You leave poorer in goods and clearer in mind.", food=-4, spirits=1, friday=1, mason=-3, days=4),
      c("Ask what the high ground is for", "'A fort,' he says, 'and then a town. Somebody will put it there. Why not next to a man who knows the country?' He believes every word.", spirits=1, mason=2, flags="asked_claim", days=4)]),
    ("mason_point", "mason_claim", "A Collector's Offer", IMG["point"], "story", "took_point",
     "A Denver man boarding at Mason's notices the lump in your coat. 'Is that a point?' He turns it over with real tenderness and a price already forming. 'There are men in the East who pay for these. Eight dollars in goods, today.'",
     [c("Sell it to him", "The goods are real, and so is a weight you did not expect. A made thing has left the river for good.", goods=6, spirits=-3, friday=-2, flags="sold_point"),
      c("Refuse to sell", "'Sentiment,' he says, and shrugs. You keep it. Whether that is better is a harder question.", spirits=2, friday=1, flags="kept_point")]),
    ("mason_witness", "mason_claim", "A Paper to Witness", IMG["map"], "story", "asked_claim|traded_with_mason|map_helped_ames",
     "Mason produces a claim paper with your name already on the witness line and one plain sentence above it: the land described is vacant and unoccupied. It is the bottom where Friday's band has wintered for years. He has a pen, and the courtesy not to rush you.",
     [c("Sign as witness", "The ink is dry before you finish being sorry. The word 'vacant' will outlast the argument.", goods=3, friday=-4, mason=4, flags="signed_claim", days=1),
      c("Read it aloud, then refuse", "Mason listens to every word. 'Then it is a fact you chose not to attest to,' he says. 'I will remember.'", spirits=2, friday=2, mason=-3, flags="refused_claim", days=1),
      c("Ask who lives on the land it describes", "He does not answer. The silence is the answer, and the paper stays unsigned.", spirits=1, janis=1, friday=1, mason=-1, flags="read_claim", days=1)]),
    ("h_special_order", "mason_claim", "Special Order No. 1", IMG["mason_claim"], "story", "",
     "August 20. Lieutenant Colonel Collins, at Fort Laramie, signs Special Order No. 1: the camp at Laporte is to move downstream to the site Lieutenant Hannah found and Mason proposed, on the high ground between Mason's claim and the Sherwood brothers'. It will be called Fort Collins. By autumn the soldiers are cutting logs.",
     [c("Haul the logs for the new post", "Two months of the hardest, best-paid work you have had. The fort goes up on your wagons.", goods=8, health=-8, mason=2, days=55),
      c("Help Janis move what can be moved from Laporte", "Laporte will be a stage stop now, not an army town. Janis says he has seen towns come and go.", goods=2, janis=4, days=55),
      c("Stay at Laporte for the fall", "The camp moves without you. You go down to see it when it is done.", spirits=1, days=55)]),

    # ---- Fort Collins, October 1864 -----------------------------------------------------------------
    ("h_auntie_stone", "fort_collins", "Auntie Stone's Mess", IMG["stone"], "story", "",
     "October. In a new log building at the post, Elizabeth Stone and her husband Lewis have opened the officers' mess. She is sixty-three, and she runs the mess like a town that has not been built yet. Everyone calls her Auntie. She feeds you, uninvited, because you look as if you need it.",
     [c("Eat, and listen to her plans", "She means to build a house here, then an inn. 'A fort is a camp,' she says. 'A town is people who stay.'", food=10, spirits=6, health=4, flags="met_auntie_stone", days=7),
      c("Offer your wagons for her building", "She shakes your hand on it, firmly, and writes your name in a ledger.", goods=3, spirits=4, mason=1, flags="met_auntie_stone", days=7),
      c("Thank her and go about your work", "She sends a pie after you anyway.", food=6, spirits=3, days=7)]),
    ("finale_names", "fort_collins", "Names on the Map", IMG["map"], "story", "!finale_done&friday_names|heard_trails|heard_friday",
     "Ames lifts his pencil over the finished map of the new post and the valley. You carry names now: the ones Friday gave, the ones Willow taught, the ones Janis kept. 'They won't all fit,' he says. 'Some won't mean anything to the men who read this.' The paper is waiting.",
     [c("Give every name, and say where you learned it", "He writes, then underlines. 'I'll credit them,' he says, 'as far as the margin allows.'", spirits=4, friday=4, flags="map_true,finale_done"),
      c("Give only a few, to be safe", "Some names fit on the paper. Most are still only in you.", spirits=1, friday=1, mason=1, flags="map_partial,finale_done"),
      c("Say nothing. They are not yours to give", "The blank stays blank. Whether that protects the names or erases them, you will not know for years.", spirits=2, flags="map_blank,finale_done")]),
    ("finale_mason", "fort_collins", "Mason's Line", IMG["map"], "story", "!finale_done&signed_claim|traded_with_mason",
     "Mason's line is already on Ames's map: the new post beside his own claim, the river ruled straight, the bottoms marked vacant where Friday's people winter. 'It's good ground,' Ames says. 'He's right about that. He's right about most things.'",
     [c("Let it stand", "It is clear. It is also wrong in ways the map has no way to say.", goods=3, friday=-3, mason=4, flags="map_mason,finale_done"),
      c("Ask Ames to draw the river as it really runs, and mark the camp", "Ames redraws the bend by hand and writes 'Arapaho winter camp' in small letters. It is a small correction, and it is the one that will matter.", spirits=3, friday=2, mason=-2, flags="map_partial,finale_done"),
      c("Say nothing", "The line stays. So does your silence.", spirits=-1, flags="map_blank,finale_done")]),
    ("finale_plain", "fort_collins", "The Survey", IMG["map"], "story", "!finale_done",
     "Ames is staking the new lines of the post. He asks, a little shyly, what you saw on the road this year: any marks, any crossings, any names. You saw a good deal. You have not decided what it is for.",
     [c("Tell him what you saw, plainly", "He writes it down, correct and incomplete. Most maps are.", spirits=2, janis=1, flags="map_partial,finale_done"),
      c("Tell him nothing", "He nods and looks back at the paper. The blanks are still blanks.", spirits=1, flags="map_blank,finale_done")]),

    # ---- Trail events ---------------------------------------------------------------------------------
    ("trail_storm", "", "Hail on the Prairie", IMG["trail"], "trail", "",
     "A line of black cloud walks down off the range. Hail the size of walnuts starts before you can finish unhitching.",
     [c("Shelter under the wagon and wait", "You wait it out with the team trembling. Nothing breaks but your schedule.", food=-3, oxen=-2, spirits=-2, days=1),
      c("Drive hard for the trees", "You make the trees. The oxen very nearly don't.", oxen=-10, health=-4)]),
    ("trail_ford", "", "A Rising Ford", IMG["ford"], "trail", "",
     "The ford ahead is wider than it was yesterday. A freight wagon sits on the far bank, its driver shouting something the water swallows.",
     [c("Wait a day for it to drop", "By morning the water has dropped a hand's breadth. Patience, as usual, is cheaper than a wagon.", days=1),
      c("Chance the crossing", "You cross, but the dry-goods barrel doesn't. It could have been worse.", goods=-2, oxen=-8, health=-3),
      c("Pay the freighter to pull you through", "He charges for the rope and the lecture.", goods=-2, oxen=-2, mason=1)]),
    ("trail_stage", "", "The Stage Goes By", IMG["trail"], "trail", "",
     "The Overland stage thunders past in a banner of dust, six horses at a dead run. The driver flings a folded newspaper at your feet.",
     [c("Read the paper", "Column after column about the war and the price of flour, and a call for volunteers to fight the Indians. Nothing about this valley's people, which says something.", spirits=-2, mason=1),
      c("Use it for kindling", "It burns badly and smells of ink.", spirits=1)]),
    ("trail_fever", "", "Fever in the Wagon", IMG["night"], "trail", "",
     "A child in the household burns with fever, and nothing in the wagon seems to help except time and the little brown bottle.",
     [c("Use a dose of medicine", "By morning the fever breaks. You count the bottle again.", medicine=-1, spirits=2, health=6),
      c("Sit it out and trust rest", "The fever breaks late and takes a day from everyone.", spirits=-2, health=-8, days=1)]),
    ("trail_traders", "", "Arapaho Family on the Road", IMG["trail"], "trail", "",
     "An Arapaho family bound for the summer hunting grounds draws alongside, children walking, horses loaded high. They trade as they travel, courteous and appraising.",
     [c("Trade for dried meat", "A fair trade, fairly made. They do not ask where you are going.", food=14, goods=-1, friday=2),
      c("Exchange news only", "They tell you the river is rising upstream. They do not say it as advice.", spirits=2, friday=1, flags="flood_warned")]),
    ("trail_patrol", "", "A Patrol Wants Names", IMG["trail"], "trail", "",
     "Four mounted soldiers stop you. The sergeant, polite and tired, wants to know which camps you have passed, who was in them, and what they said.",
     [c("Answer everything", "He writes it all down. A mile on you realize you have just drawn a map for someone.", spirits=-1, friday=-2, mason=1, flags="gave_names"),
      c("Tell him what you saw, not who", "He sighs and lets you pass.", spirits=1, friday=1),
      c("Say you have seen nothing", "He knows you are lying. You know he knows. Neither of you says so.", spirits=1, janis=-1, friday=1)]),
]

TRADES = [
    # locationId, label, food, ammo, med, goods, oxen, spirits, health, rA, rB, rC, result
    ("laporte", "Flour and bacon at Janis's (+40 food, -3 goods)", 40, 0, 0, -3, 0, 0, 0, 1, 0, 0, "Janis weighs it fair."),
    ("laporte", "Medicine (+1 medicine, -2 goods)", 0, 0, 1, -2, 0, 0, 0, 1, 0, 0, "A practical purchase for a worsening road."),
    ("laporte", "Cartridges (+10 ammo, -2 goods)", 0, 10, 0, -2, 0, 0, 0, 0, 0, 0, "Janis counts them out twice."),
    ("canyon_mouth", "Dried meat from Willow's family (+24 food, -2 goods)", 24, 0, 0, -2, 0, 0, 0, 0, 1, 0, "A fair exchange, fairly made."),
    ("canyon_mouth", "Willow-bark tea (+8 health, -1 goods)", 0, 0, 0, -1, 0, 0, 8, 0, 1, 0, "Bitter, and it works."),
    ("canyon_mouth", "Hobbles and rawhide rope (+8 oxen, -1 goods)", 0, 0, 0, -1, 8, 0, 0, 0, 1, 0, "Good rope. Better advice came with it."),
    ("virginia_dale", "Coffee and jerky (+20 food, +1 spirits, -2 goods)", 20, 0, 0, -2, 0, 1, 0, 0, 0, 0, "The station smells like a good decision."),
    ("virginia_dale", "Cartridges (+10 ammo, -2 goods)", 0, 10, 0, -2, 0, 0, 0, 0, 0, 0, "Stage traffic turns risk into a price."),
    ("mason_claim", "Feed for the oxen (+12 oxen, -2 goods)", 0, 0, 0, -2, 12, 0, 0, 0, 0, 2, "Mason's men remember the bargain."),
    ("mason_claim", "Flour from Mason's own stores (+30 food, -3 goods)", 30, 0, 0, -3, 0, 0, 0, 0, 0, 2, "His mark is stamped on the sack."),
]

if __name__ == "__main__":
    write_chapter("ch4-high-water", "high_water.py", CHAPTER, LOCATIONS, EVENTS, TRADES)
