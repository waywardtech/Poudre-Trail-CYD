#!/usr/bin/env python3
"""Part Two, "The Road" (April 1861 - November 1862), as data.

  python tools/chapters/road.py    -> data/ch3-road/

Story and sources: docs/v2-story-bible.md, section 4 (the Slades) and section 5,
Part Two. The same freighting household as Part One takes a contract to haul hay
and grain to the stage company's station at Julesburg in the last summer of the
Pony Express. There they meet the boy Will Cody, hear the talk about Jules Beni and
Jack Slade, meet the westbound coach that carries Samuel Clemens and his brother
Orion, and see the telegraph end the express. They come home to Laporte for the
county's first election (November 1861), winter there, and in 1862 watch the
Overland stage come south through Laporte, the soldiers arrive at Camp Collins, and
Slade build Virginia Dale station and lose it.

Part One ends in spring 1861 so that this chapter can run forward from April 1861.
The bible gives Cody and the Pony rider as 1860; they are moved to 1861, when the
express was still running and Cody (born February 1846) was fifteen.

Resource slots, renamed by chapter.txt:
  food = Food (lb)   ammunition = Ammo   medicine = Medicine   trade goods = Goods
  horses = Oxen      morale = Spirits    health = Health
  standings: rep A = Janis, rep B = Friday (his band), rep C = Company (the stage line)

Long stretches at home (home_days = 20 or more in one choice) move the calendar
without eating the wagon's food.

Licence (marked in the bible): the household and its contract, the meeting with the
Clemens brothers (what Twain says and sees follows Roughing It), the ride with Cody,
the Pony rider who asks for work, the road ranch, and every conversation with the
Slades. The legends about Slade (the ears as a watch fob, twenty-six men, the hidden
gold) are told as legends: the game marks what the record supports.
"""
from chapterlib import ch, write_chapter

IMG = {
    "julesburg": "v2:46-r-julesburg-pony|16-trail",
    "coach":     "v2:47-r-coach-twain|16-trail",
    "cody":      "v2:48-r-cody|16-trail",
    "wire":      "v2:49-r-telegraph|16-trail",
    "station":   "v2:50-r-laporte-station|02-laporte",
    "vdale":     "v2:51-r-virginia-dale-1862|08-virginia-dale",
    "slade":     "v2:52-r-slade|08-virginia-dale",
    "camp":      "v2:53-r-camp-collins-1862|02-laporte",
    "virginia":  "v2:09-virginia",
    "laporte":   "v2:02-laporte",
    "janis":     "v2:03-janis",
    "friday":    "v2:07-friday",
    "trail":     "v2:16-trail",
    "ford":      "v2:17-ford",
    "night":     "v2:19-night-camp",
}


def c(label, result, food=0, ammo=0, medicine=0, goods=0, oxen=0, spirits=0, health=0,
      janis=0, friday=0, company=0, flags="", days=0):
    return ch(label, result, food=food, ammo=ammo, med=medicine, plews=goods, horses=oxen,
              spirits=spirits, health=health, father=janis, arapaho=friday, ute=company, flags=flags, days=days)


CHAPTER = {
    "id": "road",
    "title": "The Road",
    "intro": "April, 1861. The stage company's station at Julesburg, on the South Platte, needs hay, grain and wood for a hundred head of stock, and pays in gold. Your household takes the contract and drives two wagons down the river from Laporte, to the busiest crossroads on the plains.",
    "start_year": 1861, "start_month": 4, "start_day": 28,
    "food": 220, "ammunition": 20, "medicine": 2, "trade_goods": 12, "horses": 100, "morale": 70, "health": 85,
    "name_food": "Food", "name_ammunition": "Ammo", "name_medicine": "Medicine", "name_trade_goods": "Goods",
    "name_horses": "Oxen", "name_morale": "Spirits", "name_health": "Health",
    "rep_a": "Janis", "rep_b": "Friday", "rep_c": "Company",
    "food_per_day": 4, "miles_per_day": 12, "horse_wear": 2, "trail_chance": 55, "hunger_health": 2,
    "home_days": 20,
    "hunt_ammo": 3, "hunt_success": 60, "hunt_food": 30, "contradiction": 0,
    "start_footer": "Julesburg, April 1861.",
    "lost_title": "Off the Road",
    "why_food": "The flour is gone, and the road ranches sell it at prices you cannot pay. Your household sells the wagons at Julesburg and rides a freight train east.",
    "why_health": "The road wears you down to nothing. Your household sells out and goes back to the States.",
    "why_horses": "The last of the oxen is down. Without a team, a freighter is a man with two wagons he cannot move.",
    "why_morale": "Nobody has the heart for another season on the road. You sell your contract to a man from Omaha and go home.",
    "camp_body": "A day in camp rests the oxen and mends the wagons, and costs a day's food. A day's hunting costs 3 rounds and may bring in meat.",
    "camp_rest": "A day in camp. You grease the axles and let the oxen graze.",
    "hunt_good": "Antelope, and a few prairie chickens. Meat for the household.",
    "hunt_bad": "Every animal within a day of the road has learned what a wagon means. You come back with nothing.",
    "trade_title": "The Station Store",
    "trade_body": "Flour, bacon, coffee, powder and lead, harness and axle grease. Prices on the Overland road go up with every mile from the Missouri.",
    "title_image": IMG["julesburg"], "camp_image": IMG["night"], "victory_image": IMG["vdale"], "lost_image": IMG["night"],
    "ending1": "spread_slade_legend | The Legend on the Road | You told the stories about Jack Slade at every station from Virginia Dale to Julesburg, a little better each time. By the time he leaves the road they are bigger than he is, and some of them are yours.",
    "ending2": "camp_place_kept | Room on the River | The stage road came through Laporte and the coaches run daily now. Friday's camp kept its place by the river, because people you know argued for it. It is a small thing, and on this road a small thing kept is worth a great deal.",
    "ending3": "army_contractor | The Army's Freighter | Hay, wood and grain for Camp Collins, paid in government vouchers. Your wagons are the army's now, more or less, and so is your season. It is good money. You try not to think about what the army is for.",
    "ending4": " | The Road | The Pony Express is gone, the wire hums along the Platte, and the Overland coaches come through Laporte every day. Your household has been part of it all: hay for the express, freight for the stations, a wagon on the road everyone travels now.",
    "coda1": "told_twain_legend | Ten years later a book called Roughing It comes up the road. In it a young man crosses the plains by stage and hears the drivers' stories of Slade. One of them sounds very like yours.",
    "coda2": "told_twain_true | Ten years later a book called Roughing It comes up the road. The young man with the questions wrote down the legend anyway. It made a better book.",
    "coda3": "believed_cody | Will Cody, the boy who said he rode for the Pony, will say it for the rest of his life, louder every year. You believed him first.",
    "coda4": "rode_with_cody | You rode a stretch of the Platte road beside a fifteen-year-old messenger boy. Whatever he did later, that day he rode well.",
    "coda5": "virginia_trust | Virginia Slade once told you which of the stories about her husband were true. You never repeat any of them.",
    "coda6": "hired_rider | The Pony rider you hired drives your second wagon now, and complains that oxen have only one speed.",
    "coda7": "knows_beni_record | You know what the hostler said about Jules Beni and the ears, and you know what the drivers say. You know which you believe.",
    "history": "History: The Pony Express ran from April 1860 to late October 1861; Julesburg was its only home station in Colorado. Samuel Clemens and his brother Orion crossed the plains by Overland stage in late July and August 1861, and Clemens met Jack Slade at Rocky Ridge station; he told the story in Roughing It (1872). Jules Beni, whom Slade had removed as Julesburg's stationkeeper, was killed by Slade's men in late August 1861. The transcontinental telegraph was completed on October 24, 1861, and the express ended days later. Larimer County was created in November 1861 with Laporte as its seat. In July 1862 Ben Holladay moved the Overland stage south through Latham, Laporte and Virginia Dale, which Slade founded and named for his wife; Camp Collins was established at Laporte that July. In November 1862, after a drunken spree at Fort Halleck, the company dismissed Slade.",
}

LOCATIONS = [
    # id, name, summary, miles, post, image, mapX, mapY
    ("julesburg", "Julesburg", "The stage company's station on the South Platte: a long sod-and-log station, corrals, a store, a blacksmith, and every road on the plains coming together at the ford.", 0, True, IMG["julesburg"], 99, 74),
    ("fremonts_orchard", "Fremont's Orchard", "A grove of cottonwoods on the South Platte that someone once thought looked like an orchard, a stage station, and a road ranch selling everything a traveller could want, and some things nobody should.", 105, False, IMG["trail"], 90, 70),
    ("laporte", "Laporte", "Home: Janis's store, the town company's lots, the Arapaho camp along the river, and your own cabin, where the wagons can rest a winter.", 175, True, IMG["laporte"], 32, 46),
    ("laporte_station", "The Stage Station", "Laporte in 1862: headquarters of the Overland's Mountain Division, with a station, a blacksmith, corrals and the coaches coming through every day.", 177, False, IMG["station"], 33, 47),
    ("virginia_dale", "Virginia Dale", "A green valley in the hills on the road north, where Jack Slade is building a station and has named it for his wife.", 205, True, IMG["vdale"], 52, 14),
]

EVENTS = [
    # ---- Julesburg, April - October 1861 -------------------------------------------------
    ("r_contract", "julesburg", "Hay for the Express", IMG["julesburg"], "story", "",
     "The station agent at Julesburg is a busy man with a pencil behind his ear. The company needs hay, grain and firewood for the coach horses and the Pony Express ponies, all summer, delivered to the corrals. He will pay in gold, on the first of the month, if the company has any gold on the first of the month.",
     [c("Sign for the whole summer", "Steady work and the company's name on your wagons. The agent shakes your hand and goes back to his pencil.", goods=3, company=3, flags="company_hay", days=1),
      c("Sign for a month and see how they pay", "The agent shrugs. Freighters come and go.", goods=1, company=1, days=1),
      c("Ask to be paid in goods, not company promises", "He gives you a funny look and agrees. Half the stations on the line are owed money.", goods=4, company=-1, days=1)]),
    ("r_pony", "julesburg", "A Rider Comes In", IMG["julesburg"], "story", "",
     "A shout from the lookout, a dot on the road from the east, and a dust plume behind it. The hostlers have a fresh pony saddled before the rider is close. He swings down, throws the mochila with its locked pockets of letters over the new saddle, takes a drink of water, and is gone west in under two minutes. The whole station watches him out of sight. You have been here a month and it has not stopped being a wonder.",
     [c("Sell the express grain at the company's price", "Oats for the ponies, at a price the company can afford. The riders' horses are the best-fed animals on the plains.", goods=4, company=2, days=42),
      c("Hire on as a hostler between loads", "You learn how a station runs: the horses, the harness, the times. The station keeper says you have good hands.", goods=2, company=4, health=-3, flags="learned_road", days=42),
      c("Sell to the emigrant trains instead, for more", "The emigrants pay well. The agent notices whose wagons are at the emigrant camp and not at his corrals.", goods=7, company=-3, days=42)]),
    ("r_cody", "julesburg", "A Boy Named Will Cody", IMG["cody"], "story", "",
     "A boy of fifteen, Will Cody, is carrying messages for Russell, Majors and Waddell, the firm that owns the express. He has a good horse, a bad hat, and a great deal to say. He rides for the Pony too, he says, out past the Red Buttes on the North Platte. The hostlers laugh at him. Then one of them says he heard something like it, and they stop laughing.",
     [c("Ride a stretch of the road beside him on his errand", "Thirty miles up the Platte road and back. He rides well and talks the whole way, and you cannot tell which parts are true.", oxen=-2, spirits=6, health=-2, flags="rode_with_cody,believed_cody", days=25),
      c("Believe him", "He looks pleased, and a little surprised. Most people don't.", spirits=3, flags="believed_cody", days=25),
      c("Doubt him, kindly", "'You'll see,' he says. He says it as if he means to make sure of it.", spirits=1, flags="doubted_cody", days=25)]),
    ("r_beni", "julesburg", "Jules Beni", IMG["julesburg"], "story", "",
     "Julesburg is named for Jules Beni, who kept this station until the company sent Jack Slade to clean up the division. Slade threw him out. In 1860 Beni caught Slade on the road with a shotgun and left him for dead; Slade lived, with buckshot still in him, and has sworn to kill Beni. Everyone at the station has an opinion, and nobody says it above a whisper.",
     [c("Stay out of it", "The wisest thing anyone at Julesburg can do, and you do it.", days=25),
      c("Ask the old hostler what really happened in 1860", "He tells it plainly: the stolen stock, the quarrel, the shotgun, the doctor who did not expect Slade to live. 'The rest,' he says, 'is drivers' talk.'", flags="knows_beni_story", days=25),
      c("Carry a warning to Beni's friends across the river", "They thank you without much warmth. Beni has been warned before. Somebody at the station saw you go.", company=-3, flags="warned_beni", days=25)]),
    ("r_twain", "julesburg", "The Westbound Coach", IMG["coach"], "story", "",
     "The end of July. The westbound Overland coach comes in loaded to the roof with mail sacks, and two passengers climb down stiff from six days on the road: a grave man in a black coat with a carpetbag of law books, Orion Clemens, the new Secretary of Nevada Territory, and his brother Sam, twenty-five, with a drawl and a great many questions. Sam wants to see a Pony rider, and he wants to hear about Slade. 'They have been telling us about him since yesterday,' he says.",
     [c("Tell him what you know, and only that", "He listens, nods, and you can see him thinking that the truth is not nearly as good. 'Is that all?' he says.", spirits=2, flags="told_twain_true", days=33),
      c("Tell him the drivers' stories", "His eyes light up. He takes out a notebook. By the time the coach leaves you have given him twenty-six dead men and a pair of ears.", spirits=4, flags="told_twain_legend", days=33),
      c("Say nothing, and help change the horses", "Ten minutes, fresh horses, and the coach is gone up the river with the questions still in it.", company=1, days=33)]),
    ("r_beni_dead", "julesburg", "News from Cold Springs", IMG["julesburg"], "story", "",
     "September. Word comes down the road: Slade's men caught Jules Beni and brought him to Slade, and Beni is dead. The drivers tell it one way: Slade tied him to a post and took his time, and cut off his ears, and wears one for a watch fob. A hostler who was there tells it another: Beni was dead when they brought him in, and Slade cut the ears to be sure of it. Both versions are in every station on the line by the end of the week.",
     [c("Believe the hostler", "It is the plainer story, and plain stories are usually nearer the truth. Nobody at the stove wants to hear it.", flags="knows_beni_record", days=53),
      c("Believe the drivers", "It is the story everybody tells, and it gets better every time.", spirits=-2, flags="believed_beni_legend", days=53),
      c("Keep out of it in front of the company men", "The company men are Slade's men. You load hay.", company=1, days=53)]),
    ("r_wire", "julesburg", "The Wire", IMG["wire"], "story", "",
     "All summer the telegraph crews have been setting poles up the Platte from Omaha and on west past Julesburg, and since the line reached the station its operator has been tapping messages east in minutes that the express takes days to carry. On the twenty-fourth of October the word comes down the wire: the line is joined at Salt Lake City, ocean to ocean. Two days later the Pony Express is finished. One of the riders, a quiet young man with nowhere to go, asks if you need a hand with your wagons.",
     [c("Hire him", "He has never driven oxen in his life and says so. He learns fast, and he can find water anywhere between here and the mountains.", food=-15, goods=-1, spirits=4, flags="hired_rider", days=3),
      c("Wish him luck", "He goes east on the next coach. Half the riders are going to the war.", days=3),
      c("Send a message home by the wire", "A dollar a word to Missouri. Your family will know you are alive by tomorrow. It feels like witchcraft.", goods=-2, spirits=6, days=3)]),

    # ---- Fremont's Orchard, November 1861 ----------------------------------------------------
    ("r_road_ranch", "fremonts_orchard", "The Road Ranch", IMG["trail"], "story", "",
     "The road ranch at Fremont's Orchard sells flour, bacon, whiskey and stolen horses, the drivers say, though not to drivers. A Cheyenne family is camped by the river with robes to trade. They are going north, away from the Fort Wise reservation, and they are hungry. The rancher is offering them whiskey for the robes.",
     [c("Trade with them yourself: flour for robes, at a fair rate", "The rancher swears at you. The family trades and goes north. The robes will sell well in Laporte.", food=-20, goods=2, friday=3),
      c("Buy the rancher's whiskey cheap, to sell in Laporte", "A barrel at half price. You do not watch who buys the rest of it.", goods=5, friday=-4, flags="hauled_whiskey"),
      c("Water the oxen and move on", "None of your business, you tell yourself, all the way up the river.", spirits=-2)]),
    ("r_rider", "fremonts_orchard", "The Rider's Road", IMG["trail"], "story", "hired_rider",
     "Your new hand, the Pony rider, rides ahead in the morning and comes back at noon. The Platte crossing above the ranch is quicksand this week, he says; the emigrants are losing wagons in it. He knows a better ford, eight miles on.",
     [c("Take his ford", "Eight miles out of your way and across without wetting the flour.", oxen=4, spirits=3, days=1),
      c("Take the usual crossing anyway", "He was right. It takes all afternoon and two yoke of oxen to drag the second wagon out.", oxen=-8, health=-4)]),

    # ---- Laporte, November 1861 - July 1862 ---------------------------------------------------
    ("r_county", "laporte", "Larimer County", IMG["laporte"], "story", "",
     "November 1861. The territorial legislature has made a new county, Larimer, and Laporte is its seat. There is a vote for county officers. The men vote. The women don't. Friday's people, whose country it is, are not asked. Neither are the Lakota and Arapaho wives of half the founders of the town.",
     [c("Vote, and say out loud who is missing", "Some men laugh. Janis doesn't. He says it is the first true thing he has heard all day.", janis=3, friday=2, flags="said_who_missing", days=1),
      c("Vote, and go home", "Your name is on the roll of the first election in Larimer County.", janis=1, days=1),
      c("Don't vote", "It changes nothing, and you know it, and you don't anyway.", spirits=-2, days=1)]),
    ("r_winter", "laporte", "Winter on the River", IMG["laporte"], "story", "",
     "The winter of 1861. The war in the States has taken the soldiers from the plains and the money from the territory. The company's gold is late. In Friday's camp along the river the hunting has been poor, and the treaty that was meant to feed them was signed by other men, for other people.",
     [c("Haul wood and flour for the town", "Cold, steady work, paid in town scrip that Janis will take at the store.", goods=5, health=-4, days=165),
      c("Share your flour with Friday's camp", "The wagons are light by spring. Friday's people remember who came, and so does Janis.", food=-40, friday=6, janis=3, spirits=3, flags="kept_faith_arapaho", days=165),
      c("Freight to Denver on the winter road", "Three trips through snow on the Cherokee Trail. You come back richer and thinner.", goods=9, health=-12, oxen=-6, days=165)]),
    ("r_road_moves", "laporte", "Surveyors", IMG["laporte"], "story", "",
     "Spring 1862. Raiders have been burning stations on the old road along the North Platte and the Sweetwater, and Ben Holladay, who owns the Overland stage now, is moving his line south, through Latham, Laporte and Virginia Dale. His surveyors come up the river with chains and stakes. The new road wants the ford, the bottom beside it, and the cottonwoods where Friday's camp has been every winter for years.",
     [c("Bargain with the company for the camp's place, with Friday and Janis", "Three days of talk. The road goes round the camp, by a quarter of a mile. The company's man says it cost him a week. Friday says it cost him less than it might have.", friday=5, janis=3, company=-3, flags="camp_place_kept", days=75),
      c("Sell the company your land by the ford", "Gold, for once, and on the first of the month. The camp's place becomes the company's corral.", goods=8, company=4, friday=-4, flags="sold_to_company", days=75),
      c("Take the contract to build the station's corrals", "Logs, posts and a lot of work. The station will stand where the company says.", goods=5, company=3, health=-4, flags="built_corrals", days=75)]),

    # ---- The Stage Station, July - August 1862 ----------------------------------------------
    ("r_first_coach", "laporte_station", "The Stage Comes to Laporte", IMG["station"], "story", "",
     "July 1862. The first Overland coach comes up from Latham behind six horses and stops at Laporte in a cloud of dust and mail sacks. Laporte is the Mountain Division's headquarters now. The division superintendent is Jack Slade, and his men are everywhere: hostlers, drivers, blacksmiths, and a few whose work nobody describes.",
     [c("Sell the station hay and grain", "The company pays this time. Slade's agent counts every bale twice.", goods=5, company=3, days=12),
      c("Hire out your wagons to haul for the division", "Coal oil, harness, and a great deal of whiskey for the stations up the line.", goods=7, company=4, friday=-1, days=12),
      c("Watch the town change, and keep your own business", "In a month Laporte has two more saloons, a blacksmith and a lot of strangers.", spirits=-1, days=12)]),
    ("r_camp_collins", "laporte_station", "Soldiers at Laporte", IMG["camp"], "story", "",
     "On July 22 a company of the 9th Kansas Cavalry rides in to guard the road and sets up tents by the river: Camp Collins. The captain needs hay, firewood and grain for a hundred horses, and someone who knows the fords. He will graze his horses wherever the grass is best, and the best grass is on the bottoms by Friday's camp.",
     [c("Contract for hay and wood", "Government vouchers, paid in Denver, eventually. Your wagons are the army's this summer.", goods=6, company=2, friday=-2, flags="army_contractor", days=20),
      c("Send him to Little Willow for a guide, and let her set the terms", "She names a price, and the condition that the cavalry's horses stay off her family's grass. The captain agrees to both, to his own surprise.", friday=4, flags="willow_guide", days=20),
      c("Tell the captain whose grass it is", "He listens politely and moves his herd a mile downriver. It is more than you expected.", friday=3, company=-1, days=20)]),

    # ---- Virginia Dale, August - November 1862 ----------------------------------------------
    ("r_virginia_dale", "virginia_dale", "Virginia Dale", IMG["virginia"], "story", "",
     "The new station at Virginia Dale is half built: a long log house with a porch, corrals, a barn. Jack Slade is out on the line. The station is run by his wife, Virginia, a straight-backed woman who handles the hostlers as well as she handles the horses. 'Better horses than men on this road,' she says, 'and I've met most of both.'",
     [c("Help with the horses", "She watches you for a while, then hands you a currycomb without a word. By dark you have earned supper.", spirits=3, company=1, flags="virginia_trust", days=30),
      c("Trade with the station", "Hay, flour and harness for the company's gold. She drives a harder bargain than her husband.", goods=5, company=2, days=30),
      c("Ask her about the stories they tell of her husband", "She looks at you a long moment. Then she tells you: the shooting of Ferrin was true, Beni was true, the twenty-six men are drivers' arithmetic. 'He keeps this road,' she says. 'That part is true too.'", flags="virginia_trust,knows_slade_record", days=30)]),
    ("r_slade", "virginia_dale", "Jack Slade", IMG["slade"], "story", "",
     "Autumn. Jack Slade is at the station: a mild, round-faced, courteous man at breakfast, who asks after your oxen and pours your coffee. After dark, with whiskey, he is someone else, and the room goes quiet when he stands up. Afterwards, round the stove, the drivers tell the stories: the ears, the twenty-six men, the gold from a robbed coach buried somewhere in these hills.",
     [c("Believe them", "It is easier to believe them than to sit in that room and not.", spirits=-2, flags="believed_slade_legend", days=60),
      c("Doubt them", "You have seen him pour coffee. You have also seen him after dark. You keep your doubts to yourself.", flags="doubted_slade_legend", days=60),
      c("Tell the stories yourself, up and down the road", "Every station from here to Julesburg gets a version, a little better each time.", spirits=3, company=-2, flags="spread_slade_legend", days=60)]),
    ("r_halleck", "virginia_dale", "Word from Fort Halleck", IMG["vdale"], "story", "",
     "November 1862. A driver brings the news up the road: Slade went to Fort Halleck, got drunk, and with his friends shot up the sutler's store, cans and all. The army complained, and Holladay's company has dismissed him. Robert Spotswood will keep Virginia Dale now. The Slades are packing.",
     [c("Offer Virginia a wagon and a team", "She thanks you, and says they are going north to the new gold camps, and have their own wagons. She remembers the offer.", oxen=-4, company=-1, spirits=4, days=5),
      c("Keep out of it", "Slade rides out with his wife and his friends. Nobody at the station says a word until they are gone.", days=5),
      c("Stay on and haul for the new agent", "Spotswood is a careful, sober man who pays on the first of the month. You could get used to it.", goods=4, company=4, days=5)]),

    # ---- Trail events -----------------------------------------------------------------------
    ("t_r_axle", "", "A Broken Axle", IMG["trail"], "trail", "",
     "A rear axle cracks in a rut with a sound like a rifle shot.",
     [c("Cut a new one from a cottonwood", "A day's hard work with an axe and a drawknife. It will get you to a blacksmith.", health=-2, days=1),
      c("Buy one from the next station", "The station keeper knows what you need and prices it accordingly.", goods=-2)]),
    ("t_r_coach", "", "The Mail Coach", IMG["trail"], "trail", "",
     "The Overland coach comes up behind you at a dead run and the driver wants the road, all of it, now.",
     [c("Pull off and let it by", "It goes by in a storm of dust and curses, and the passengers wave.", days=0),
      c("Hold your ground", "The driver goes round you through the sagebrush and tells everyone at the next station what he thinks of you.", company=-2, spirits=2)]),
    ("t_r_buffalo", "", "Buffalo on the Platte", IMG["trail"], "trail", "",
     "A small herd of buffalo crossing the river ahead, the last you see this year so close to the road.",
     [c("Shoot one for meat", "More meat than the household can eat, and the rest for the wolves.", food=40, ammo=-3),
      c("Wait for them to cross", "An hour, and the road is yours again.")]),
    ("t_r_storm", "", "Thunderstorm", IMG["trail"], "trail", "",
     "A black wall of cloud over the plains, lightning, and the oxen bawling.",
     [c("Chain the wagons and hold the teams", "Soaked to the skin, and the teams still yoked.", health=-5),
      c("Turn the oxen loose and round them up after", "Half a day chasing oxen across the prairie.", oxen=-6, days=1)]),
    ("t_r_fever", "", "Fever", IMG["night"], "trail", "",
     "Someone in your household wakes with a fever and a terrible headache. The road is full of sickness this year.",
     [c("Use the medicine and rest a day", "Quinine and a day in the wagon's shade. The fever breaks.", medicine=-1, health=-8, days=1),
      c("Keep moving", "A hard few days for everyone, and worst for the one who is sick.", health=-25)]),
    ("t_r_stray", "", "Strays", IMG["trail"], "trail", "",
     "In the morning a yoke of oxen is gone: strayed in the night, or helped by someone at the last road ranch.",
     [c("Track them down", "Half a day, and you find them grazing in a draw as if nothing happened.", days=1),
      c("Pay a rider to find them", "He brings them back by noon and asks for a bonus.", goods=-1)]),
]

TRADES = [
    # locationId, label, food, ammo, med, goods, oxen, spirits, health, rA, rB, rC, result
    ("julesburg", "Flour and bacon at station prices (+50 food, -4 goods)", 50, 0, 0, -4, 0, 0, 0, 0, 0, 0, "Freighted six hundred miles from the Missouri, and priced like it."),
    ("julesburg", "A yoke of oxen from an emigrant train (+20 oxen, -4 goods)", 0, 0, 0, -4, 20, 0, 0, 0, 0, 0, "The emigrants have mules now and want cash."),
    ("julesburg", "Powder and lead (+15 ammo, -2 goods)", 0, 15, 0, -2, 0, 0, 0, 0, 0, 0, "From the station store."),
    ("laporte", "Flour, bacon and coffee at Janis's (+50 food, -3 goods)", 50, 0, 0, -3, 0, 2, 0, 0, 0, 0, "Janis's prices, which are fair, mostly."),
    ("laporte", "Medicine from the shelf (+1 medicine, -2 goods)", 0, 0, 1, -2, 0, 0, 0, 0, 0, 0, "Quinine and a bottle of something brown."),
    ("laporte", "Cloth and kettles for the camp (+3 Friday, -3 goods)", 0, 0, 0, -3, 0, 0, 0, 0, 3, 0, "Gifts that will be remembered."),
    ("virginia_dale", "Hay and grain for the oxen (+15 oxen, -3 goods)", 0, 0, 0, -3, 15, 0, 0, 0, 0, 0, "Virginia's hay is the best on the road, and she knows it."),
    ("virginia_dale", "A hot meal and a night indoors (+10 health, +4 spirits, -2 goods)", 0, 0, 0, -2, 0, 4, 10, 0, 0, 0, "Beds, a stove, and somebody else's cooking."),
]

if __name__ == "__main__":
    write_chapter("ch3-road", "road.py", CHAPTER, LOCATIONS, EVENTS, TRADES)
