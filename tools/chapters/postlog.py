#!/usr/bin/env python3
"""The Postlog, "The Door" (December 1864 - today), as data.

  python tools/chapters/postlog.py    -> data/ch5-postlog/

Story and sources: docs/v2-story-bible.md, section 5, Postlog, and section 6 (the
atrocities and how we tell them). La porte means the door; the Postlog is the door
closing. Short vignettes, mostly reading, each on a painting and a date. The few
choices are about how the household and the Janis family meet what happens, never
whether it happens. A content note opens the chapter. There is one ending, the same
for everyone, coloured by the flags the player carried from every chapter.

Sand Creek is told through the people who hear the news, never as a scene. The
removals of 1869 and 1878 are told plainly and with their full weight.

The calendar runs to today: the last stop is the Janis cabin as it stands now, in the
Heritage Courtyard in Library Park, Fort Collins.

Resource slots, renamed by chapter.txt; nobody starves in the Postlog
(food_per_day 0, like the Interlude). Standings: rep A = Janis, rep B = Friday,
rep C = Town.

Licence (marked in the bible): the household's part in every scene; what Colfax
and Bowles say at the table; Friday's goodbye; the scene in Washington; the
household's last visit to Pine Ridge.
"""
from chapterlib import ch, write_chapter

IMG = {
    "winter":   "v2:58-x-laporte-winter|02-laporte",
    "julesburg": "v2:59-x-julesburg-burning|19-night-camp",
    "train":    "v2:60-x-first-train|12-fort-collins",
    "leaves":   "v2:61-x-friday-leaves|06-council-tree",
    "order":    "v2:62-x-the-order|03-janis",
    "pine":     "v2:63-x-pine-ridge|05-willow",
    "today":    "v2:64-x-cabin-today|03-janis",
    "laporte":  "v2:02-laporte",
    "janis":    "v2:03-janis",
    "friday":   "v2:07-friday",
    "fort":     "v2:12-fort-collins",
    "council":  "v2:06-council-tree",
    "night":    "v2:19-night-camp",
}


def c(label, result, food=0, goods=0, spirits=0, health=0, janis=0, friday=0, town=0, flags="", days=0):
    return ch(label, result, food=food, plews=goods, spirits=spirits, health=health,
              father=janis, arapaho=friday, ute=town, flags=flags, days=days)


CHAPTER = {
    "id": "postlog",
    "title": "The Door",
    "intro": "La porte means the door. This last chapter runs from the winter of 1864 to today, in short scenes. It tells of the massacre at Sand Creek and of the removals that took Friday's band and the Janis family from the valley. It does not show violence, but it does not look away.",
    "start_year": 1864, "start_month": 12, "start_day": 20,
    "food": 100, "ammunition": 10, "medicine": 2, "trade_goods": 10, "horses": 80, "morale": 60, "health": 80,
    "name_food": "Food", "name_ammunition": "Ammo", "name_medicine": "Medicine", "name_trade_goods": "Goods",
    "name_horses": "Horses", "name_morale": "Spirits", "name_health": "Health",
    "rep_a": "Janis", "rep_b": "Friday", "rep_c": "Town",
    "food_per_day": 0, "hunger_health": 0, "miles_per_day": 25, "horse_wear": 0, "trail_chance": 0,
    "home_days": 20, "contradiction": 0,
    "hunt_ammo": 2, "hunt_success": 60, "hunt_food": 20,
    "start_footer": "Laporte, December 1864.",
    "lost_title": "The Door Closes",
    "why_food": "The household's stores are gone.",
    "why_health": "The years are hard on everyone.",
    "why_horses": "The horses are gone.",
    "why_morale": "The household has no heart left for the valley.",
    "camp_body": "A day's rest.",
    "camp_rest": "A quiet day.",
    "hunt_good": "Meat for the table.",
    "hunt_bad": "Nothing today.",
    "trade_title": "The Store",
    "trade_body": "Flour, coffee and cloth.",
    "title_image": IMG["winter"], "camp_image": IMG["night"], "victory_image": IMG["today"], "lost_image": IMG["night"],
    "ending1": " | The Door | La porte means the door. The Cache la Poudre still runs out of the canyon and past the place where Colona stood. The Council Tree is gone. Virginia Dale station still stands on its own ground, the only Overland station that does. Antoine Janis's cabin stands in Fort Collins. The names on the old maps are not all the names this river has had.",
    "coda1": "cache_recovered | You know where the powder was buried in 1836, and that it was found again in the spring. Most people who say the river's name do not.",
    "coda2": "false_promise | Antoine once promised First Elk Woman's family more than he could keep. In 1878 she went to Pine Ridge anyway, and he went with her.",
    "coda3": "honest_answer | Antoine told First Elk Woman's family the truth about the valley in 1846. It was harder then, and it held.",
    "coda4": "gathering_guest | You were a guest at the gathering beneath the great cottonwood. The tree is gone. You were there.",
    "coda5": "promised_friday | You promised Friday you would remember what you saw at the tree. You have.",
    "coda6": "stood_with_friday_1864 | In the summer of the fear you stood at the camp gate. It was the right side, and you have never been sorry.",
    "coda7": "joined_the_panic | In the summer of the fear you stood with the crowd. You have spent a long time since trying to stand somewhere else.",
    "coda8": "told_twain_legend | Roughing It came out in 1872 with Slade in it, bigger than life. You have never told anyone which story was yours.",
    "coda9": "believed_cody | In 1883 a playbill for Buffalo Bill's Wild West comes up the road: the Pony Express, ridden by the man himself. You believed him first.",
    "coda10": "map_true | If Ames's map survives in some army archive, there are names in its margin, in small letters, that you gave him, with the people you learned them from.",
    "coda11": "map_mason | Mason's line is on every map of Fort Collins. It is good ground. He was right about that.",
    "coda12": "willow_trust | Little Willow went north with her band in 1869. Her granddaughter, a long time later, came back to see the river.",
    "coda13": "helped_flood | The people you pulled from the bank in June 1864 told the story for the rest of their lives, and you were in it.",
    "coda14": "left_point | The stone point you left in the gravel at Virginia Dale is still there, or it is not. Either way, it is not in a drawer.",
    "history": "History: On November 29, 1864, Colorado volunteers under Col. John Chivington attacked Black Kettle's and White Antelope's camp at Sand Creek; between about 150 and more than 200 Cheyenne and Arapaho were killed, most of them women, children and old people. Julesburg was attacked in January 1865 and burned in February. In 1868 the county seat moved to Fort Collins, and the stage on the Laporte road ended. In 1869 Governor Hunt forced Friday's band out of Colorado. The Denver Pacific reached Denver by way of Greeley in 1870; the Colorado Central came down Mason Street in Fort Collins in 1877. Antoine Janis interpreted for Red Cloud's delegations in Washington. In 1878, when Native wives were ordered to the reservations, Janis sold his cabin and went with his family to Pine Ridge, where he died in 1890. First Elk Woman is last recorded in the 1905 census. Their cabin stands today at the Fort Collins Museum of Discovery.",
}

LOCATIONS = [
    # id, name, summary, miles, post, image, mapX, mapY
    ("laporte_1864", "Laporte", "Laporte in the winter after the flood: the soldiers gone downstream to Fort Collins, the stage still running, the town smaller than it was.", 0, False, IMG["winter"], 32, 46),
    ("fort_collins_1868", "Fort Collins", "The army has gone from Fort Collins, and the town that grew beside the post has stayed: stores, a school, a newspaper soon, and the county's records.", 4, False, IMG["fort"], 86, 62),
    ("council_tree_1869", "The Council Tree", "The great cottonwood where Boxelder Creek meets the river, and the bottoms where Friday's band has camped every winter.", 12, False, IMG["council"], 40, 64),
    ("laporte_1872", "Laporte", "The Janis cabin on the south side of the river, a little apart from what is left of the town.", 20, False, IMG["janis"], 31, 45),
    ("pine_ridge", "Pine Ridge", "The Red Cloud Agency at Pine Ridge, Dakota Territory: open hills, log houses and lodges, a long way from the Cache la Poudre.", 320, False, IMG["pine"], 66, 1),
    ("cabin_today", "The Cabin Today", "Antoine Janis's cabin, moved and preserved in the Heritage Courtyard in Library Park, beside the old Carnegie library.", 640, False, IMG["today"], 86, 60),
]

EVENTS = [
    # ---- Laporte, December 1864 - June 1865 ----------------------------------------------
    ("x_note", "laporte_1864", "Before You Go On", IMG["winter"], "story", "",
     "This chapter tells, briefly, of the massacre at Sand Creek, of the attacks that answered it, and of the removals that took Friday's band and the Janis family from the valley. It shows no violence. It is told as news reaching the people you know, and as what they did next.",
     [c("Go on", "The winter of 1864.")]),
    ("x_sand_creek", "laporte_1864", "Sand Creek", IMG["winter"], "story", "",
     "December. The news comes up from Denver. On November 29, Colonel Chivington's volunteers attacked Black Kettle's and White Antelope's camp on Sand Creek, a camp that had been told it was under the army's protection, and killed between a hundred and fifty and two hundred people, most of them women, children and old people. In Denver the soldiers are welcomed as heroes. In the store at Laporte some men cheer. Little Willow's family has relatives among the Cheyenne and the southern Arapaho.",
     [c("Go to Little Willow's family", "Nobody in the lodge says anything to you for a long time. Then her mother hands you a cup of coffee and you sit with them until dark.", spirits=-6, friday=4, flags="sat_with_willow_1864", days=45),
      c("Say in the store what it was", "A massacre, you say, of people who had been promised they were safe. Two men walk out. Janis, behind the counter, nods once.", spirits=-4, janis=3, town=-4, flags="named_sand_creek", days=45),
      c("Say nothing", "The cheering stops on its own. The silence afterwards is worse.", spirits=-8, days=45)]),
    ("x_julesburg", "laporte_1864", "Julesburg Burns", IMG["julesburg"], "story", "",
     "February 1865. In answer to Sand Creek, Cheyenne, Arapaho and Lakota warriors have struck Julesburg twice, in January and again at the start of February, and the second time they burned it. The telegraph wire is cut for a hundred miles. No coach, no freight and no news comes up the Platte. In Laporte flour costs more than anyone can pay.",
     [c("Share what the household has with the neighbours", "A thin winter for everyone, and no one in Laporte goes hungry who asked.", food=-30, spirits=4, town=3, days=130),
      c("Ration the household and wait for spring", "You get through it, as everyone does who gets through it.", food=-15, spirits=-2, days=130),
      c("Hunt the foothills with Janis's sons", "Deer, and once an elk. Janis's sons are better shots than you.", food=10, janis=2, health=-4, days=130)]),
    ("x_colfax", "laporte_1864", "Dinner at the Station", IMG["laporte"], "story", "",
     "June 1865. The road is open again, and a party of important men on their way to California stops for dinner at the Laporte station: Schuyler Colfax, Speaker of the House, the editor Samuel Bowles, and William Bross of Chicago. They talk about the war that has just ended, and about railroads. A railroad will come across the plains within five years, they say, and everything you know will change.",
     [c("Ask them where it will run", "Not through Laporte, Bowles says kindly. The mountains are in the way. Cheyenne, perhaps, up on the plains.", spirits=-2, flags="asked_colfax", days=1000),
      c("Tell them whose country this is", "Bowles writes something down. You never find out what.", friday=2, flags="told_bowles", days=1000),
      c("Serve the soup and listen", "They are good company, and they will be gone in an hour, and they will decide a great deal.", days=1000)]),

    # ---- Fort Collins, 1868 ------------------------------------------------------------------
    ("x_county_seat", "fort_collins_1868", "The County Seat", IMG["fort"], "story", "",
     "1868. The Union Pacific reached Cheyenne in the autumn of 1867, and the coaches on the Laporte road have stopped: the trains have taken their business. This spring the county seat goes to Fort Collins. Laporte, which was Colona, the door to the mountains, is a village now.",
     [c("Move the household to Fort Collins", "A lot on a new street, a school for the children, a town that means to stay.", goods=-3, town=4, flags="moved_to_fort", days=450),
      c("Stay at Laporte, near the Janis cabin", "Janis says he has seen towns come and go. He does not seem sorry about this one.", janis=4, spirits=2, flags="stayed_at_laporte", days=450),
      c("Freight to the railroad at Cheyenne", "The wagons have one more good road in them, north to the rails.", goods=6, health=-4, days=450)]),

    # ---- The Council Tree, 1869 ------------------------------------------------------------------
    ("x_friday_leaves_stood", "council_tree_1869", "Friday's Band Leaves", IMG["leaves"], "story", "stood_with_friday_1864",
     "1869. Governor Hunt has ordered Friday's band out of Colorado. They are to go north, to the Shoshone reservation at Wind River, by the threat of starvation and the hostility of the settlers. The day before they leave, Friday comes to the Janis cabin, where you are, to say goodbye. 'You stood at the gate,' he says. 'Five summers ago. I remember who stood there.' Little Willow and her family ride with the band.",
     [c("Take his hand", "He holds it a moment, then rides after his people. The bottoms by the Council Tree are empty by evening.", spirits=-4, friday=6, flags="friday_goodbye", days=1130),
      c("Ride with them as far as the Wyoming line", "Three days north with the band. At the line Friday turns his horse and lifts his hand, and you go home.", spirits=-2, friday=6, health=-4, flags="friday_goodbye,rode_north", days=1130)]),
    ("x_friday_leaves_guest", "council_tree_1869", "Friday's Band Leaves", IMG["leaves"], "story", "!stood_with_friday_1864&gathering_guest",
     "1869. Governor Hunt has ordered Friday's band out of Colorado, north to Wind River, by the threat of starvation and the hostility of the settlers. You watch them go from the road. Afterwards you walk down to the Council Tree. Where the camp circle stood the summer you were a guest, there is grass, and the marks of lodge poles, and nothing else. You remember the old woman's stories as well as you can, once, out loud, to nobody.",
     [c("Stay until dark", "The tree is very old. It has seen people leave before. This time they will not be back.", spirits=-6, friday=2, days=1130)]),
    ("x_friday_leaves", "council_tree_1869", "Friday's Band Leaves", IMG["leaves"], "story", "!stood_with_friday_1864&!gathering_guest",
     "1869. Governor Hunt has ordered Friday's band out of Colorado, north to Wind River, by the threat of starvation and the hostility of the settlers. You see them go from the road: a long line of families with horses and travois, moving north away from the river, Friday riding at the rear. Some of your neighbours come out to watch. One or two of them wave.",
     [c("Take off your hat", "Nobody in the line looks back. You do not blame them.", spirits=-4, days=1130),
      c("Go back inside", "By the time you look again, the road is empty.", spirits=-6, days=1130)]),

    # ---- Laporte, 1872 - 1878 ---------------------------------------------------------------------
    ("x_washington", "laporte_1872", "Washington", IMG["janis"], "story", "",
     "Summer 1872. Janis is home from Washington, where he went with Red Cloud's Oglala delegation as interpreter. He tells you about it in the store: the great white buildings, the speeches, the President. 'I translated promises,' he says. 'Every word, exactly. I have translated the same promises before, at Fort Laramie, more than once.' He goes back to weighing coffee.",
     [c("Ask what Red Cloud said", "'That his people were not asking for anything but what was promised,' Janis says. 'I translated that too.'", janis=3, days=1900),
      c("Ask whether they will keep them this time", "He does not answer. First Elk Woman, in the doorway, answers for him with a look.", janis=2, spirits=-2, days=1900)]),
    ("x_rails", "laporte_1872", "The First Train", IMG["train"], "story", "",
     "Autumn 1877. The Colorado Central comes into Fort Collins at last, down the middle of Mason Street, a little engine and a string of cars. The Denver Pacific went through Greeley seven years ago. The railroad does not come to Laporte. Half of Fort Collins is at the depot. Janis is not.",
     [c("Go down and watch it come in", "The engine screams, the crowd cheers, and a boy beside you says he will ride it to Denver one day. He will.", spirits=4, town=2, days=240),
      c("Stay at Laporte with Janis", "You hear the whistle from the cabin, faint, down the valley. Janis says nothing.", janis=2, spirits=-1, days=240)]),
    ("x_the_order", "laporte_1872", "The Order", IMG["order"], "story", "!false_promise",
     "1878. A federal order: Native wives and their children are to go to the reservations. Their husbands may go with them, or not. In Laporte the men who came with Janis in 1858 have to choose. All but one of them chooses to go. Janis sells the cabin. First Elk Woman packs the household she has kept on this river for twenty years, and the grown children load the wagon. She looks at the river once, from the door, and does not look again.",
     [c("Help them load the wagon", "It takes a day. At the end of it Janis shakes your hand and gives you the key to the cabin, as if it were still his to give.", spirits=-8, janis=6, flags="loaded_the_wagon", days=30),
      c("Ride with them to Pine Ridge", "A long road north. You will not be back for a month.", spirits=-6, janis=6, health=-4, flags="loaded_the_wagon,rode_to_pine_ridge", days=30)]),
    ("x_the_order_promise", "laporte_1872", "The Order", IMG["order"], "story", "false_promise",
     "1878. A federal order: Native wives and their children are to go to the reservations. Their husbands may go with them, or not. In Laporte the men who came with Janis in 1858 have to choose. All but one of them chooses to go. Janis sells the cabin. In 1846 he promised First Elk Woman's family this valley as a home for her, and more besides. She has not forgotten. Neither has he. She packs the household she has kept on this river for twenty years, and she does not say a word about the promise. She does not have to.",
     [c("Help them load the wagon", "It takes a day. At the end of it Janis shakes your hand and gives you the key to the cabin, as if it were still his to give.", spirits=-10, janis=6, flags="loaded_the_wagon", days=30),
      c("Ride with them to Pine Ridge", "A long road north. You will not be back for a month.", spirits=-8, janis=6, health=-4, flags="loaded_the_wagon,rode_to_pine_ridge", days=30)]),

    # ---- Pine Ridge, 1878 - 1890 --------------------------------------------------------------------
    ("x_pine_ridge", "pine_ridge", "Pine Ridge", IMG["pine"], "story", "",
     "The Red Cloud Agency at Pine Ridge. Janis builds a log house beside his wife's relatives' lodges, and the grandchildren run between them. He is in his fifties, then his sixties. He interprets when he is asked. First Elk Woman is home among her own people, which is a thing, she says, that you would understand if you had been away from yours for thirty years.",
     [c("Visit, when the road allows", "Every few years, a long road north. The grandchildren call you by a Lakota name you never quite learn to pronounce.", spirits=4, janis=4, flags="visited_pine_ridge", days=4300),
      c("Write, when you can", "Letters go north and come back, a few lines at a time, in a grandson's hand.", spirits=2, janis=2, days=4300)]),
    ("x_janis_dies", "pine_ridge", "1890", IMG["pine"], "story", "",
     "1890. Word comes down from Pine Ridge: Antoine Janis is dead. He saw the Cache la Poudre first as a boy of twelve, claimed it at twenty, founded a town on it at thirty-four, and left it at fifty-four because a law said his wife could not stay. First Elk Woman outlives him by many years. The last record of her is the census of 1905, at Pine Ridge.",
     [c("Remember him", "A lean, dry man who knew who the country belonged to, and said so, and lived accordingly.", spirits=2, days=49890)]),

    # ---- The cabin, today ---------------------------------------------------------------------------
    ("x_epilogue", "cabin_today", "The Cabin Today", IMG["today"], "story", "",
     "Today. The Janis cabin stands in a courtyard in Library Park in Fort Collins, beside the old Carnegie library, a long way from where it was built. The river still comes out of the canyon and runs past the place where Colona stood. The Council Tree is gone. Virginia Dale station still stands on its own ground. And somewhere there is your journal: what you believed, what you wrote down, and what you left out.",
     [c("Close the journal", "The door closes. The river goes on.")]),
]

TRADES = []

if __name__ == "__main__":
    write_chapter("ch5-postlog", "postlog.py", CHAPTER, LOCATIONS, EVENTS, TRADES)
