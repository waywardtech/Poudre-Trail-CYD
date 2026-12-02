#!/usr/bin/env python3
"""Part One, "Colona" (autumn 1858 - November 1861), as data.

  python tools/chapters/colona.py    -> data/ch2-colona/

Story and sources: docs/v2-story-bible.md, section 5, Part One and its side quest.
The player is a freighting household from Missouri (fictional) with two wagons of
flour and tools for the gold camps. They meet Antoine Janis's party on the South
Platte, help found Colona on the Cache la Poudre, haul to Denver City in the rush,
work Janis's store, and, if the Arapaho trust them, are guests at the summer
gathering at the Council Tree. The chapter ends with Larimer County in November 1861.

The side quest is optional: it opens only if the household earned `willow_trust` or
`kept_faith_arapaho` before reaching the Council Tree. Arapaho stories and medicine
are placeholders until Arapaho advisers have reviewed them (bible, section 8): the
game says so where a story would be told, and does not describe a treatment for the
snakebite. The Offerings Lodge is seen only from a distance.

Resource slots, renamed by chapter.txt:
  food = Food (lb)   ammunition = Ammo   medicine = Medicine   trade goods = Goods
  horses = Oxen      morale = Spirits    health = Health
  standings: rep A = Janis, rep B = Friday (his band), rep C = Town (the newcomers)

Long stretches at home (home_days = 20 or more in one choice) move the calendar
without eating the wagon's food.

Licence (marked in the bible): the household, Little Willow (a composite), the
store's customers and prices, the exact months of the household's journeys, the
council's speakers other than Friday, and every scene in the side quest.
"""
from chapterlib import ch, write_chapter

IMG = {
    "platte":  "v2:37-c-freight|16-trail",
    "colona":  "v2:33-c-colona|02-laporte",
    "ferry":   "v2:34-c-ferry|17-ford",
    "store":   "v2:35-c-store|03-janis",
    "council": "v2:36-c-council|06-council-tree",
    "freight": "v2:37-c-freight|16-trail",
    "denver":  "v2:38-c-gold-camp|12-fort-collins",
    "circle":  "v2:39-g-camp-circle|06-council-tree",
    "lodge":   "v2:40-g-lodge|19-night-camp",
    "gather":  "v2:41-g-gathering|05-willow",
    "night":   "v2:42-g-lodge-night|19-night-camp",
    "hunt":    "v2:43-g-hunt|16-trail",
    "races":   "v2:44-g-races|06-council-tree",
    "farewell": "v2:45-g-farewell|06-council-tree",
    "friday":  "v2:36-c-council|07-friday",
    "willow":  "v2:41-g-gathering|05-willow",
    "camp":    "v2:19-night-camp",
}


def c(label, result, food=0, ammo=0, medicine=0, goods=0, oxen=0, spirits=0, health=0,
      janis=0, friday=0, town=0, flags="", days=0):
    return ch(label, result, food=food, ammo=ammo, med=medicine, plews=goods, horses=oxen,
              spirits=spirits, health=health, father=janis, arapaho=friday, ute=town, flags=flags, days=days)


GUEST = "gathering_guest"

CHAPTER = {
    "id": "colona",
    "title": "Colona",
    "intro": "October, 1858. Your household has two wagons of flour and tools, six yoke of oxen, and a promise of gold at Cherry Creek. On the South Platte you meet a trader called Antoine Janis, going up the Cache la Poudre with his brother, his friends, their families, and a hundred and fifty lodges of Arapaho.",
    "start_year": 1858, "start_month": 10, "start_day": 20,
    "food": 260, "ammunition": 20, "medicine": 2, "trade_goods": 10, "horses": 100, "morale": 70, "health": 85,
    "name_food": "Food", "name_ammunition": "Ammo", "name_medicine": "Medicine", "name_trade_goods": "Goods",
    "name_horses": "Oxen", "name_morale": "Spirits", "name_health": "Health",
    "rep_a": "Janis", "rep_b": "Friday", "rep_c": "Town",
    "food_per_day": 4, "miles_per_day": 12, "horse_wear": 2, "trail_chance": 55, "hunger_health": 2,
    "home_days": 20,
    "hunt_ammo": 3, "hunt_success": 65, "hunt_food": 30, "contradiction": 0,
    "start_footer": "The South Platte, October 1858.",
    "lost_title": "The Wagons Stop",
    "why_food": "The flour you hauled six hundred miles is gone, and nobody in a gold camp gives food away. Your household turns back east, busted.",
    "why_health": "Fever and hard work finish what the road started. Your household sells the wagons and goes home.",
    "why_horses": "The last of the oxen is down. Without a team, a freighter is a man with two wagons he cannot move.",
    "why_morale": "Nobody has the heart for another season. You paint 'Busted' on the wagon cover like so many others, and head for the Missouri.",
    "camp_body": "A day in camp rests the oxen and mends the wagons, and costs a day's food. A day's hunting costs 3 rounds and may bring in meat.",
    "camp_rest": "A day in camp. You grease the axles, mend a yoke, and let the oxen graze.",
    "hunt_good": "An antelope buck, and a deer at dusk. Meat for the household.",
    "hunt_bad": "The game is thin wherever the trains have passed. You come back with nothing.",
    "trade_title": "Janis's Store",
    "trade_body": "Flour, bacon, coffee, powder and lead, cloth and kettles. The prices go up when the trains are late.",
    "title_image": IMG["colona"], "camp_image": IMG["camp"], "victory_image": IMG["colona"], "lost_image": IMG["camp"],
    "ending1": "hauled_whiskey | Whiskey Freight | Whiskey paid for your wagons twice over, and you saw where it went: into the gold camps, and into the Arapaho camps, where it did what it always does. Colona stands. Your share of it was bought with that freight, and you know it.",
    "ending2": "kept_faith_arapaho&promised_friday | The Word Kept | Friday asked you to remember what you saw at the tree, and you promised. In Colona that kind of promise is not a small thing: the town stands on land the treaties left to the Arapaho, and it stands because its people keep their word. Whether the territory will keep it is another matter.",
    "ending3": "town_share | A Name on the Plat | Your name is on the town company's plat, between Janis's and a man from Denver you have never met. Lots, streets, a county seat. The Arapaho camp is not on the plat at all.",
    "ending4": " | Colona | You came for the gold camps and stayed on the Cache la Poudre, freighting, trading, and learning who your neighbours were. Colona is Laporte now, and the county seat of Larimer County. The road is coming.",
    "coda1": f"{GUEST} | You were a guest at the gathering beneath the great cottonwood. You will remember it long after the tree is the only thing left there.",
    "coda2": "owed_the_camp | You owe your life to a family at the Council Tree, and you know their names. That is a debt the territory has no ledger for.",
    "coda3": "store_hand | You worked Janis's counter: you know what a robe is worth, what a sack of flour is worth in a late winter, and what credit means to kin.",
    "coda4": "told_greeley_true | Horace Greeley printed what you told him, more or less. People in New York now know the valley has a river in it.",
    "coda5": "willow_trust | Little Willow still laughs at the way you say her family's names. You have stopped minding.",
    "coda6": "claim_at_cache | Janis once showed you a dry bench above the river and said his father buried powder there when he was a boy. He did not say why he had staked his claim around it. He didn't have to.",
    "history": "History: Antoine Janis's party of French and French-Canadian traders, with their Lakota, Arapaho and Cheyenne wives and about 150 lodges of Arapaho, settled on the Cache la Poudre in 1858 or 1859 and platted a town called Colona; Janis built his cabin store there in 1859. Horace Greeley reached Denver in June 1859. The Laporte Townsite Company was organized in 1860. In February 1861 the Fort Wise treaty ceded most of the Cheyenne and Arapaho lands of 1851; Friday's northern Arapaho refused to go south. In November 1861 Laporte became the seat of the new Larimer County.",
}

LOCATIONS = [
    # id, name, summary, miles, post, image, mapX, mapY
    ("platte_crossing", "The South Platte", "The crossing near the mouth of the Cache la Poudre: wide, shallow, sandy water, cottonwood islands, and the gold road south along the river.", 0, False, IMG["platte"], 99, 72),
    ("colona", "Colona", "A bend of the Cache la Poudre below the canyon: cottonwoods, good grass, a few log cabins rising, and the Arapaho lodges along the river.", 40, False, IMG["colona"], 32, 46),
    ("denver_city", "Denver City", "Two rival towns of log cabins, tents and wagons on Cherry Creek, full of men who have come six hundred miles for gold and found mostly each other.", 105, True, IMG["denver"], 74, 99),
    ("the_ferry", "The Ferry", "The crossing at Colona in summer, with the river high and a ferry where the ford used to be. The Cherokee Trail's wagons wait their turn.", 170, False, IMG["ferry"], 34, 48),
    ("janis_store", "Janis's Store", "Antoine Janis's log cabin on the south side of the river: a grocery and a saloon, a counter, shelves to the roof, and robes stacked in the back.", 172, True, IMG["store"], 31, 45),
    ("council_tree", "The Council Tree", "The great cottonwood where Boxelder Creek meets the Cache la Poudre. In summer the bands come together here.", 182, False, IMG["council"], 40, 64),
    ("laporte", "Laporte", "Colona has a new name, a townsite company, and, from November 1861, a county to be the seat of.", 190, False, IMG["colona"], 32, 46),
]

EVENTS = [
    # ---- The South Platte ----------------------------------------------------
    ("c1_contract", "platte_crossing", "Two Ways to Haul", IMG["platte"], "story", "",
     "At the crossing a man from a Leavenworth freighting company offers you a contract: haul his goods to the new towns on Cherry Creek at a fixed rate, paid on delivery. Or you can keep your own flour and tools and sell them yourself to the miners, at whatever the miners will pay.",
     [c("Sell your own load to the miners", "More risk, more money. You will find out what a sack of flour is worth when there isn't any.", goods=2, spirits=2, flags="own_freight", days=1),
      c("Take the company contract", "Steady money, and the company's name on your wagons. You give up the gamble.", goods=5, town=2, flags="company_freight", days=1),
      c("Split the load: half yours, half theirs", "The company man thinks you are hedging. You are.", goods=3, days=1)]),
    ("c1_meet_janis", "platte_crossing", "Janis's Party", IMG["platte"], "story", "",
     "Coming down to the water is the strangest outfit you have seen since Missouri: French traders with Lakota and Arapaho wives, their children, horse herds, and behind them lodge after lodge of Arapaho, a hundred and fifty of them, moving up the river. Their leader is a lean, dry man called Antoine Janis. 'We are going up the Poudre,' he says. 'Good grass. Good water. A town, maybe. You could come.'",
     [c("Go with him up the Cache la Poudre", "The gold can wait a month. Janis looks at your oxen, your flour and your children, and nods as if he has already decided something.", janis=4, flags="with_janis", days=1),
      c("Go on to Cherry Creek and come back", "'Come back, then,' says Janis. You will. Everybody does.", janis=1, days=1),
      c("Ask about the Arapaho travelling with him", "'Friday's people,' Janis says. 'And my wife's relatives come to visit. This is their country. We live in it because they let us.' He does not smile when he says it.", janis=2, friday=1, flags="asked_whose", days=1)]),

    # ---- Colona --------------------------------------------------------------
    ("c1_lodges", "colona", "Where to Put a Town", IMG["colona"], "story", "",
     "On the river bend Janis's party starts cutting logs for cabins, fifty houses on paper. The Arapaho camp is strung along the river where the wood and water are. A town needs both, and so does a camp of a hundred and fifty lodges. Janis asks the newcomers where they think the town should go.",
     [c("Put the town on the bench, away from the camp's water and wood", "A longer haul for water, and a camp that keeps its river. Friday's headmen notice.", friday=4, janis=2, health=-2, days=3),
      c("Put it on the best ground by the river", "The best ground was the camp's. They move, without complaint, which is worse.", friday=-4, town=3, days=3),
      c("Ask the Arapaho where they would put it", "An old man walks you to a spot on the bench and draws the town in the dirt with a stick. It is better than your plan.", friday=5, janis=3, flags="asked_whose", days=3)]),
    ("c1_counsel", "colona", "Friday's Council", IMG["friday"], "story", "",
     "Friday holds council beneath a big cottonwood on the river, with Janis interpreting, though Friday's English is better than yours. He is about thirty-six, careful and exact. The town may cut wood and graze its oxen, he says. In return the town will trade fairly, keep whiskey out of the camp, and remember whose country this is when the others come. 'And they will come,' he says.",
     [c("Agree, and mean it", "Friday looks at you for a long moment. 'Good,' he says. 'Now we will see.'", friday=5, flags="kept_faith_arapaho"),
      c("Agree, and keep your own counsel", "Janis translates your yes. Friday hears what you didn't say, too.", friday=1),
      c("Say the gold seekers will not listen to anyone", "'I know,' Friday says. 'That is why I am asking you.'", friday=2, spirits=-2)]),
    ("c1_oxen", "colona", "Grass", IMG["colona"], "story", "",
     "Your oxen are thin from six hundred miles of road, and the best grass on the river belongs, by every treaty and custom, to the Arapaho horse herds. A young woman of Friday's band, Little Willow, comes to ask, very politely, how long your oxen plan to eat her family's grass.",
     [c("Ask her family's leave and pay in flour", "Her mother drives a hard bargain and keeps it. Little Willow decides you are not hopeless.", food=-20, friday=3, oxen=10, flags="willow_trust", days=2),
      c("Graze them where they are", "The oxen fatten. The camp's horses go thin, and everyone knows whose oxen did it.", oxen=12, friday=-4, days=2),
      c("Pay Janis to arrange it", "Janis arranges it, and takes his share. It is how things work.", goods=-2, janis=2, oxen=8, days=2)]),
    ("c1_rations", "colona", "The Hard Winter", IMG["camp"], "story", "",
     "The winter of 1858 is long. The buffalo are far out on the plains, the game near the river is hunted out, and the Arapaho camp is hungry. Your wagons are still half full of flour meant for the gold camps, where it will sell for five times what you paid.",
     [c("Share the flour with the camp", "You will have less to sell in the spring. Nobody in the camp forgets it, and neither does Janis.", food=-30, goods=-4, friday=6, janis=3, spirits=4, flags="kept_faith_arapaho,shared_rations", days=150),
      c("Sell it to the camp on credit, against robes", "Fair trade, and a ledger full of robes owed in the spring.", goods=2, friday=1, days=150),
      c("Keep it for the gold camps", "The flour is still in the wagons in April. So is the memory of the winter.", friday=-4, goods=2, days=150)]),

    # ---- Denver City -----------------------------------------------------------
    ("c1_gold_camp", "denver_city", "Pikes Peak or Busted", IMG["denver"], "story", "",
     "Spring 1859. Denver City and Auraria face each other across Cherry Creek, all log cabins and tents and mud. Flour that cost four dollars a hundred in Missouri sells here for twenty, when there is any. Half the men in town are leaving: the gold in the creeks was thin, and they have painted 'Busted' on their wagon covers and are going home.",
     [c("Sell your flour at gold-camp prices", "You sell out in two days and feel rich. Your household eats the profits for two months waiting for a return load.", goods=12, town=2, days=62),
      c("Sell cheap to the busted men going home", "You make less, and a lot of hungry men make it back to the Missouri.", goods=6, spirits=6, town=1, days=62),
      c("Hold out for higher prices", "In May the word comes from the mountains: real gold, at Gregory's diggings. Prices go up again, and so does the crowd.", goods=15, spirits=-2, days=62)]),
    ("c1_whiskey", "denver_city", "The Best-Paying Freight", IMG["denver"], "story", "",
     "A saloon keeper offers you the best freight in the territory: whiskey, to haul north to the Platte and the Poudre. It pays three times what flour does, and it sells to anyone, which is the trouble. You know where it will end up. So does he.",
     [c("Refuse it", "He finds another freighter by dinner time. But not you.", spirits=2, friday=2),
      c("Haul it", "The best money you have made in your life. You do not watch where the kegs go.", goods=14, friday=-6, janis=-2, flags="hauled_whiskey"),
      c("Haul it to the gold camps only, never to the camps on the river", "A line you can draw on a map, if not anywhere else.", goods=8, friday=-1)]),
    ("c1_greeley", "denver_city", "The Editor", IMG["denver"], "story", "",
     "June 1859. Horace Greeley, editor of the New York Tribune, arrives on the stage with an umbrella and a great many questions. Everybody wants him to write that the gold is real, and he does. He also asks you, of all people, about the country north toward the Cache la Poudre.",
     [c("Tell him the truth: good water, good grass, and other people's land", "He writes it down, all of it, and prints about half.", town=2, friday=2, flags="told_greeley_true", days=2),
      c("Sell him the valley: farms waiting for farmers", "He writes it down with enthusiasm. In a few years the farmers will come, and the Arapaho will be in the way.", town=5, friday=-3, flags="told_greeley_boom", days=2),
      c("Tell him you are only a freighter", "He loses interest at once. Only the gold interests him today.", days=2)]),

    # ---- The Ferry ---------------------------------------------------------------
    ("c1_ferry_willow", "the_ferry", "High Water at the Crossing", IMG["ferry"], "story", "willow_trust",
     "Back at Colona the river is high with snowmelt, the ford is gone, and a ferry is running at the crossing for a dollar a wagon. The line of Cherokee Trail wagons waiting for it goes back a mile. Little Willow, watching from the bank, says there is another way across, upriver, if your oxen can swim.",
     [c("Follow Little Willow to her crossing", "Cold water to the wagon beds, one bad moment, and you are across by noon while the line still waits. She tells nobody else about the place.", oxen=-6, friday=2, spirits=4, days=1),
      c("Pay the ferry", "Two days in line and two dollars. Safe and slow.", goods=-2, days=2)]),
    ("c1_ferry", "the_ferry", "High Water at the Crossing", IMG["ferry"], "story", "!willow_trust",
     "Back at Colona the river is high with snowmelt, the ford is gone, and a ferry is running at the crossing for a dollar a wagon. The line of Cherokee Trail wagons waiting for it goes back a mile.",
     [c("Pay the ferry and wait your turn", "Two days in line and two dollars. Safe and slow.", goods=-2, days=2),
      c("Try the old ford anyway", "The river takes a wagon's worth of flour and nearly an ox. Your household gets across wet and very quiet.", food=-20, goods=-3, oxen=-30, health=-15, days=1)]),
    ("c1_horse_trouble", "the_ferry", "A Stolen Horse", IMG["ferry"], "story", "",
     "A gold seeker's horse is gone in the night, and there are pony tracks toward the Arapaho camp. The emigrants from the ferry line want to ride into the camp with guns and hang somebody. Janis and Friday want to talk first.",
     [c("Stand with Janis and Friday: talk first", "It was a young man showing off. The horse comes back, with a gift for the trouble, and nobody hangs. The emigrants call you an Indian lover. The camp calls you something better.", friday=5, janis=3, town=-3, flags="kept_faith_arapaho"),
      c("Ride with the emigrants", "Janis stands in the path to the camp and does not move. The horse comes back anyway. Friday remembers your face among the riders.", friday=-6, town=4),
      c("Stay out of it and see to your oxen", "It ends without you. You are not sure what you would have done.", spirits=-2)]),
    ("c1_claim_jumpers", "the_ferry", "Paper Claims", IMG["colona"], "story", "",
     "A party of men from Denver ride in with a paper from a claim club, saying the Janis bottom is theirs: they filed on it last month. Janis has been on that land since 1844. The paper says nothing about that, or about the Arapaho.",
     [c("Stand with Janis", "Twenty men from Colona, French, Lakota, Arapaho and Missourian, are suddenly standing around the claim jumpers. They decide the paper was a mistake.", janis=5, town=-2, flags="stood_with_janis", days=385),
      c("Tell them to take it to a court", "There is no court within five hundred miles. They take it to a saloon instead and leave in a week.", town=1, days=385),
      c("Buy their paper, cheap, for yourself", "Now you own a paper claim to land that belongs to your neighbour and his wife's people. Janis does not mention it. He doesn't have to.", goods=-4, janis=-6, town=3, days=385)]),
    ("c1_town_company", "the_ferry", "The Town Company", IMG["colona"], "story", "",
     "1860. Colona has a new name, Laporte, the door to the mountains, and a townsite company to sell its lots. The company wants shareholders, and it wants names on the plat. Not every family in Colona is going to be on it: not the Arapaho, and not, it turns out, all of the Lakota and Arapaho wives.",
     [c("Buy a share", "Your name goes on the plat. It is the first time your family has owned anything in a town.", goods=-6, town=5, flags="town_share", days=2),
      c("Buy a share and ask for the wives' names on it too", "The company men look at each other. Two of the names go on. The rest are 'pending'.", goods=-6, town=2, janis=3, friday=2, flags="town_share", days=2),
      c("Stay out of it", "You are a freighter. Lots and streets are for other people.", days=2)]),

    # ---- Janis's Store -----------------------------------------------------------
    ("s_counter", "janis_store", "Behind the Counter", IMG["store"], "story", "",
     "Summer 1860. Janis and First Elk Woman are going down to the great cottonwood, where the bands are gathering, and he asks you to keep the store for a few days. 'Flour, bacon, coffee, sugar, powder and lead to the emigrants,' he says. 'Cloth, kettles, knives, beads and blankets to the camps. Robes are money. Gold dust is money, if it is gold. Write everything down.'",
     [c("One price for everybody", "Simple and fair. Some of Janis's relatives look at you as if you had forgotten something.", janis=1, town=1, flags="store_hand"),
      c("Kin prices for his relatives, store prices for strangers", "This is how Janis does it. The emigrants grumble; the camps buy.", janis=3, friday=2, town=-1, flags="store_hand"),
      c("Charge the emigrants what the gold camps charge", "The money pours in, and so do the complaints.", goods=5, town=-3, flags="store_hand")]),
    ("s_robe", "janis_store", "A Robe", IMG["store"], "story", "",
     "An Arapaho woman lays a buffalo robe on the counter: a cow killed in winter, the hide scraped thin and soft, painted inside with a design of lines and diamonds. It took her weeks. She wants a kettle, cloth, and flour, and she watches to see what you think it is worth.",
     [c("Pay what Janis would pay, and say it is fine work", "She nods, once, as if you passed something.", goods=-2, friday=3),
      c("Pay the standard robe price", "A robe is a robe, the company says. She takes the kettle and goes.", goods=1),
      c("Pay more than it's worth to the company", "Janis will grumble about the ledger. She will tell her sisters.", goods=-4, friday=4, janis=-1)]),
    ("s_whiskey", "janis_store", "Across the Counter", IMG["store"], "story", "",
     "Evening. Teamsters off the Cherokee Trail want whiskey, and Janis's store is a saloon too. So do two young men from the camp, who have money from selling horses. Selling it to them is against the law, and it is also how half the stores on the Platte make their money.",
     [c("Sell to the teamsters, not to the young men", "The teamsters drink. The young men leave angry, and come back sober the next day to buy cloth.", goods=3, friday=1),
      c("Sell to anyone with money", "A good night for the till, and a fight at the camp by morning.", goods=6, friday=-5, flags="sold_whiskey"),
      c("Close the saloon until Janis is back", "The teamsters call you a preacher. The till is light.", goods=-1, friday=2, spirits=-2)]),
    ("s_brass", "janis_store", "Gold Dust", IMG["store"], "story", "",
     "A gold seeker pays for bacon and powder with a pinch of dust from his poke. It is the right colour, and too heavy, and too bright. Brass filings, you think, mixed with a little of the real thing.",
     [c("Weigh it in front of him and refuse it", "He blusters, then pays in coin. The men in line remember it.", town=2, goods=1),
      c("Take it and say nothing", "Janis will find out when he weighs the week's dust, and he will not be pleased.", goods=-3, janis=-2),
      c("Take it, and warn the other stores", "By the end of the week he cannot buy a cup of coffee between here and Denver.", town=3)]),
    ("s_flour", "janis_store", "Flour and Credit", IMG["store"], "story", "",
     "The supply trains are late, the flour is low, and the price has tripled since Monday. An Arapaho family who trade with Janis every season need flour now and will pay in robes after the hunt. A party of emigrants will pay cash, at the new price, for all of it.",
     [c("Give the family credit, as Janis would", "The emigrants buy what's left and complain all the way to the ferry. The family will be back in the fall with robes.", goods=-2, friday=3, janis=2),
      c("Sell it all for cash", "A great deal of money, and an empty shelf when the family comes back the next day.", goods=8, friday=-3),
      c("Divide it", "Nobody is happy, which in a store is sometimes the best you can do.", goods=3, friday=1)]),

    # ---- The Council Tree (main) ----------------------------------------------
    ("c1_passing", "council_tree", "From the Road", IMG["council"], "story", "!willow_trust&!kept_faith_arapaho",
     "From the road you can see the camps around the great cottonwood: hundreds of lodges, horse herds on the bottoms, smoke rising from the fires. Arapaho, Cheyenne, Lakota visitors. Nobody has asked you to stop. You realize that, in all your time on the river, you have never given anyone reason to.",
     [c("Drive on to Laporte", "The gathering goes on behind you, as it always has.", spirits=-2, days=490),
      c("Stop at the edge of the camp and ask for Janis", "Janis comes out, looks at you, and is polite. He does not invite you in.", janis=1, days=490)]),

    # ---- Side quest: the gathering at the Council Tree -------------------------
    ("g_invitation", "council_tree", "An Invitation", IMG["willow"], "story", "willow_trust|kept_faith_arapaho",
     "Little Willow comes to your wagons with word: the bands are coming together at the great cottonwood, Arapaho and Cheyenne, and her relatives say your household should come, because of the grass, or the winter, or the horse. Janis explains how to arrive: bring a gift, wait to be introduced, and do not be in a hurry about anything.",
     [c("Bring a proper gift: flour, coffee, sugar and cloth", "Little Willow's mother inspects the gift and approves of the coffee. You are introduced to more people than you can remember.", food=-30, goods=-3, friday=4, flags=GUEST, days=1),
      c("Bring a keg of whiskey", "The headmen refuse it in front of everyone, and Janis pours it on the ground himself. You are allowed to stay, under a cloud.", goods=-2, friday=-4, janis=-4, flags=GUEST, days=1),
      c("Arrive empty-handed", "Everyone is polite. It takes a while for anyone to be more than polite.", friday=-1, flags=GUEST, days=1)]),
    ("g_camp_circle", "council_tree", "The Camp Circle", IMG["circle"], "story", GUEST,
     "The camp is a great circle of lodges opening to the east, more than you can count, with the horse herds on the bottoms and smoke from every fire. Dogs, children, old men talking in the shade. Who camps where, Little Willow says, tells you who is related to whom, and who is not speaking to whom this summer.",
     [c("Walk the circle with Little Willow", "By evening you know which lodges are Cheyenne relatives, which belong to the Lakota visitors, and why two families at the north end are camped as far apart as they can manage.", friday=2, spirits=4, flags="knows_the_circle", days=1),
      c("Walk it on your own", "You cut across the circle's open end, which you should not have, and an old man explains this to you at length. Little Willow apologizes for you. It is mended by evening.", friday=-1, spirits=2, days=1)]),
    ("g_lodge_visit", "council_tree", "A Guest in a Lodge", IMG["lodge"], "story", GUEST,
     "Little Willow's uncle invites your household into his lodge. Inside it is larger than it looks: the painted liner around the walls, willow backrests, the fire in the middle, everybody's place known. A guest sits where he is shown, waits to be offered food, and does not walk between the fire and anyone sitting by it.",
     [c("Follow Little Willow's lead in everything", "You get it nearly right. Her uncle tells a long, funny story about the first white man who visited his lodge, who got it all wrong.", friday=3, spirits=4, days=1),
      c("Ask questions about everything you see", "He answers some of them, and smiles at others, and you understand that the smile is also an answer.", friday=1, spirits=3, days=1)]),
    ("g_council", "council_tree", "Beneath the Tree", IMG["council"], "story", GUEST,
     "Beneath the cottonwood Friday speaks about the gold seekers, the soldiers who will follow them, and the treaty men who want the nations to go south to the Arkansas. A Cheyenne man says it is time to fight. A Lakota visitor says the whites at Fort Laramie keep no promises. An old Arapaho man says they will not stop coming. Then Friday turns to your household and asks what you have seen on the road.",
     [c("Tell the truth: tens of thousands, and more every spring", "There is a silence. Some of the young men are angry at you for saying it. Friday is not. 'Thank you,' he says. 'Now we know.'", friday=6, flags="told_council_true", days=1),
      c("Soften it: many came, many went home", "It is true, as far as it goes. Friday will hear the rest from others, and remember who told him what.", friday=-2, spirits=2, days=1),
      c("Say what the treaty men would want you to say", "The council hears you out in silence. You are not asked again.", friday=-6, town=2, days=1)]),
    ("g_ute_rumour", "council_tree", "Horses Taken", IMG["circle"], "story", GUEST,
     "Word comes downriver: Ute raiders have taken horses from a band camped near the canyon. The young men want to ride after them at once. Your oxen and your one good horse are on the same grass as the camp's herds.",
     [c("Help guard the herds through the night", "A long, cold night with the young men on the bottoms. Nothing comes. In the morning they treat you a little differently.", health=-4, friday=3, days=1),
      c("Move your stock to Laporte", "Sensible. Some people in the camp think so too. Others notice who left.", friday=-1, days=1),
      c("Offer your horse to the pursuers", "It goes with them up the canyon. It comes back four days later, lame and with a better story than yours.", oxen=-8, friday=4, days=1)]),
    ("g_gathering_women", "council_tree", "Plums and Chokecherries", IMG["gather"], "story", GUEST,
     "Late summer, and the chokecherries and wild plums are ripe in the thickets along the river. Little Willow and the women of her family go out with bags and baskets, and take you along. They show you what is good to eat, what is not, and what is good to eat only after it has been dried or pounded.",
     [c("Go, and pay attention", "Your hands are purple to the wrist by evening. You know now what this country will feed you if the wagons do not come.", food=20, spirits=4, flags="knows_the_land", days=2),
      c("Go, and mostly eat plums", "The women find this very funny.", food=8, spirits=6, days=2)]),
    ("g_snakebite", "council_tree", "In the Plum Thicket", IMG["night"], "story", GUEST,
     "You reach into the plum thicket and something strikes your hand: a rattlesnake, coiled in the shade. Little Willow is beside you at once, makes you sit still, and sends a girl running. Her family carries you back to camp. Then there are days you do not remember well: fever, a dark lodge, a woman's voice, someone holding a cup to your mouth. (How the bite was treated is left untold until Arapaho advisers have reviewed it.) When the fever breaks, you are in Little Willow's uncle's lodge, and they are in no hurry to let you go.",
     [c("Listen, while you mend", "In the evenings people come to the lodge and talk, and you listen, and understand more of it every night.", food=32, health=-15, friday=4, spirits=4, flags="owed_the_camp", days=8),
      c("Watch the work around you", "Quillwork, a hide being scraped and softened, a parfleche being cut and painted, the children playing the hoop-and-pole game outside the door. Nobody hurries.", food=32, health=-15, friday=4, spirits=4, flags="owed_the_camp", days=8),
      c("Talk with the family who keeps you", "They want to know about Missouri, and your household, and why anyone would come so far for a yellow rock. You do your best.", food=32, health=-15, friday=5, spirits=2, flags="owed_the_camp", days=8)]),
    ("g_stories", "council_tree", "Stories by the Fire", IMG["night"], "story", GUEST,
     "On the last evening before you are well enough to go back to the wagons, an old woman comes to the lodge, and the children go quiet. She tells stories: how things came to be as they are, and the doings of the trickster Nih'oo3oo. (Which stories she tells, and in which season such stories may be told, is left untold until Arapaho advisers have reviewed it.) She tells them as hers to tell, and you listen as a guest.",
     [c("Listen", "When she finishes, she looks at you. 'Remember them as I told them,' she says, through Little Willow. You will try.", spirits=6, friday=2, flags="heard_stories", days=1),
      c("Ask if you may hear more another season", "She considers you. 'Another winter,' she says. 'If you are still here.'", spirits=4, friday=2, flags="heard_stories,asked_more", days=1)]),
    ("g_hunt", "council_tree", "After the Hunt", IMG["hunt"], "story", GUEST,
     "From a distance you see the preparations for the Offerings Lodge, which is not for you to watch. After it the camp moves out onto the plains for the summer buffalo hunt, and your household goes along as helpers, with knives and a wagon. You see how the kill is shared out, and how nothing is wasted: meat cut thin and dried, hides for robes and lodge covers, sinew, horn, bone.",
     [c("Help with the butchering", "Hard, bloody, happy work. You come back with meat for the winter and a better knife than you left with.", food=60, friday=3, health=-2, days=6),
      c("Ask to ride in the hunt", "Politely, firmly, no: it is not a thing for someone who has never done it. You haul meat, and are glad of the wagon.", food=40, friday=1, days=6)]),
    ("g_games", "council_tree", "Races on the Bottoms", IMG["races"], "story", GUEST,
     "Horse races on the bottoms in the long evening light, and wagers on everything. Janis's young sons are riding. Later there is a hand game in one of the big lodges: two teams, a hidden bone, singing, and a great deal of laughing at whoever guesses wrong.",
     [c("Wager your horse on Janis's eldest boy", "He wins by a length. You win a better horse than you bet, and the boy will not let you forget who won it for you.", oxen=8, spirits=6, janis=2),
      c("Watch, and cheer", "You cheer for the wrong horse, loudly, and the Cheyenne visitors adopt you as a mascot for the evening.", spirits=6, friday=1),
      c("Join the hand game", "You guess wrong every time. Your side loses gloriously, and pays in tobacco.", goods=-1, spirits=8, friday=2)]),
    ("g_farewell", "council_tree", "Breaking Camp", IMG["farewell"], "story", GUEST,
     "In the end the lodges come down, the poles are tied to the horses, and the bands go their ways: the Cheyenne south, the Lakota north, Friday's people out onto the plains. Friday rides over to your wagons. 'The treaty men will come,' he says. 'When they ask what this valley is, and whose, remember what you saw here.'",
     [c("Promise him you will", "He nods, and rides after his people. You stand there a long time.", friday=4, flags="promised_friday", days=462),
      c("Say you will try", "'Try, then,' he says. It sounds like more than it is.", friday=1, days=462)]),

    # ---- Laporte -------------------------------------------------------------------
    ("c1_fort_wise", "laporte", "The Treaty on the Arkansas", IMG["friday"], "story", "",
     "News comes up from the south: in February, at Fort Wise on the Arkansas, some of the southern Cheyenne and Arapaho chiefs signed a treaty giving up nearly all the country the 1851 treaty gave them, for a small reservation on the Arkansas. Friday's people did not sign, and will not go south. The Cache la Poudre, on paper, is no longer theirs.",
     [c("Go and tell Friday what you have heard", "He has heard. 'The men who signed did not speak for us,' he says. 'We will see whether that matters to Washington.' It will not.", friday=3, days=2),
      c("Say nothing; it is not your business", "In Laporte some people celebrate. You don't.", spirits=-3, days=2),
      c("Ask Janis what it means for Colona", "'It means the town company is happy,' he says, 'and my wife is not.'", janis=2, days=2)]),
    ("c1_county_seat", "laporte", "Larimer County", IMG["colona"], "story", "",
     "November 1861. The territorial legislature makes a new county, Larimer, and Laporte is its seat. There is a vote for county officers. The men vote. The women don't. Friday's people, whose country it is, are not asked. Neither are the Lakota and Arapaho wives of half the founders of the town.",
     [c("Vote, and say out loud who is missing", "Some men laugh. Janis doesn't. He says it is the first true thing he has heard all day.", town=-2, janis=3, friday=2, flags="said_who_missing"),
      c("Vote, and go home", "Your name is on the roll of the first election in Larimer County.", town=3),
      c("Don't vote", "It changes nothing, and you know it, and you don't anyway.", spirits=-2)]),

    # ---- Trail events -----------------------------------------------------------------
    ("t_c_axle", "", "A Broken Axle", IMG["freight"], "trail", "",
     "A front axle cracks on a rock in the road with a sound like a rifle shot.",
     [c("Cut a new one from a cottonwood", "A day's hard work with an axe and a drawknife. It will get you to a blacksmith.", health=-2, days=1),
      c("Buy one from a passing train", "They know what you need and price it accordingly.", goods=-2)]),
    ("t_c_busted", "", "Busted", IMG["freight"], "trail", "",
     "A line of wagons going the other way, east, with 'Busted' painted on the covers. A man asks if you can spare any flour for his children.",
     [c("Give them a sack", "He shakes your hand for a long time.", food=-15, spirits=4),
      c("Sell it to him", "He pays. He doesn't thank you.", food=-15, goods=1),
      c("Drive on", "You drive on.", spirits=-2)]),
    ("t_c_stray", "", "Strays", IMG["freight"], "trail", "",
     "In the morning two yoke of oxen are gone: strayed in the night, or helped.",
     [c("Track them down", "Half a day, and you find them grazing in a draw as if nothing happened.", days=1),
      c("Pay a rider to find them", "He brings them back by noon and has the nerve to ask for a bonus.", goods=-1)]),
    ("t_c_creek", "", "High Water on the Thompson", IMG["ferry"], "trail", "",
     "The Big Thompson is bank-full and brown.",
     [c("Double-team the wagons across", "Slow and safe. Everyone gets wet.", oxen=-4, days=1),
      c("Wait for morning", "Snowmelt runs lowest at dawn.", days=1)]),
    ("t_c_hail", "", "Hail", IMG["freight"], "trail", "",
     "A black cloud over the mountains, then hail the size of walnuts. The oxen bawl and try to bolt.",
     [c("Hold the teams", "Bruised all over, and the teams still yoked.", health=-5),
      c("Let them go and round them up after", "Half a day chasing oxen across the prairie.", oxen=-6, days=1)]),
    ("t_c_cholera", "", "Cholera on the Road", IMG["camp"], "trail", "",
     "The trains on the Platte road carry cholera with them. One morning someone in your household is sick: cramps, then the terrible thirst.",
     [c("Use the medicine and stop for two days", "Laudanum, water boiled over the fire, and two days of nursing. The fever breaks.", medicine=-1, health=-10, days=2),
      c("Keep moving and hope", "Moving on with a sick person in the wagon is cruel and sometimes fatal. This time, barely, it isn't.", health=-35),
      c("Camp by clean water and wait it out", "Four days by a spring above the road, away from the trains. Slow, and it works.", health=-15, days=4)]),
    ("t_c_antelope", "", "Antelope", IMG["freight"], "trail", "",
     "A band of antelope watching the wagons from a rise, curious.",
     [c("Try a long shot", "Meat for supper.", food=20, ammo=-2),
      c("Let them watch", "They follow you for a mile, then lose interest.")]),
]

TRADES = [
    # locationId, label, food, ammo, med, goods, oxen, spirits, health, rA, rB, rC, result
    ("denver_city", "Flour and bacon at gold-camp prices (+60 food, -6 goods)", 60, 0, 0, -6, 0, 0, 0, 0, 0, 0, "You pay what everyone pays, and wince."),
    ("denver_city", "A yoke of oxen from a busted outfit (+20 oxen, -4 goods)", 0, 0, 0, -4, 20, 0, 0, 0, 0, 0, "Good animals, sold cheap by men going home."),
    ("denver_city", "Powder and lead (+15 ammo, -2 goods)", 0, 15, 0, -2, 0, 0, 0, 0, 0, 0, "From a store with three walls and a tent."),
    ("janis_store", "Flour, bacon and coffee (+50 food, -3 goods)", 50, 0, 0, -3, 0, 2, 0, 0, 0, 0, "Janis's prices, which are fair, mostly."),
    ("janis_store", "Medicine from the shelf (+1 medicine, -2 goods)", 0, 0, 1, -2, 0, 0, 0, 0, 0, 0, "Quinine and a bottle of something brown."),
    ("janis_store", "Cloth and kettles for the camp (+3 Friday, -3 goods)", 0, 0, 0, -3, 0, 0, 0, 0, 3, 0, "Gifts that will be remembered."),
]

if __name__ == "__main__":
    write_chapter("ch2-colona", "colona.py", CHAPTER, LOCATIONS, EVENTS, TRADES)
