#!/usr/bin/env python3
"""The Interlude, "The Claim" (summer 1844 - autumn 1851), as data.

  python tools/chapters/interlude.py    -> data/ch1-interlude/

Story and sources: docs/v2-story-bible.md, section 5, Interlude. The player is
Antoine Janis at twenty: he stakes his claim on the Cache la Poudre (June 1, 1844),
works out of Fort Laramie with his brother Nicholas, marries First Elk Woman of the
Oglala (1846), and is at the Horse Creek council (1851).

A short, quiet chapter, mostly reading. Long stretches of time pass inside events
(the "days" of a choice), so food is not eaten by the day here: Provisions are spent
on gifts, feasts and the road, and only run out if the player gives too much away.

Flags from the Prologue carry in when the player goes on from it: cache_recovered,
father_died / father_lived, asked_leave, met_friday_boy, learned_sign1/2, killed_bear.
Without them (started from the title) the chapter reads as if the cache was lost and
the father lived.

Resource slots, renamed by chapter.txt:
  food = Provisions   ammunition = Powder   medicine = Remedies   trade goods = Robes
  horses = Horses     morale = Spirits      health = Health
  standings: rep A = Nicholas (his brother), rep B = Oglala (her family), rep C = Arapaho

Licence (marked in the bible): how he finds the spot, the riders on Crow Creek, his
part in Kearny's council and at Horse Creek, the meeting with Francis Parkman (who
was at Fort Laramie in June 1846), First Elk Woman's words and choices.
"""
from chapterlib import ch, write_chapter

IMG = {
    "ridge":  "v2:29-i-ridge-1844|04-canyon",
    "claim":  "v2:29-i-ridge-1844|17-ford",
    "fort":   "v2:30-i-fort-laramie|08-virginia-dale",
    "elk":    "v2:31-i-first-elk-woman|05-willow",
    "camp":   "v2:31-i-first-elk-woman|19-night-camp",
    "horse_creek": "v2:32-i-horse-creek|06-council-tree",
    "friday": "v2:32-i-horse-creek|07-friday",
    "trail":  "v2:16-trail",
    "night":  "v2:19-night-camp",
}


def c(label, result, provisions=0, powder=0, remedies=0, robes=0, horses=0, spirits=0, health=0,
      nicholas=0, oglala=0, arapaho=0, flags="", days=0):
    return ch(label, result, food=provisions, ammo=powder, med=remedies, plews=robes, horses=horses,
              spirits=spirits, health=health, father=nicholas, arapaho=oglala, ute=arapaho, flags=flags, days=days)


CHAPTER = {
    "id": "interlude",
    "title": "The Claim",
    "intro": "Summer, 1844. You are Antoine Janis, twenty years old, a scout and interpreter out of Fort Laramie. Eight years ago you trapped this river as a boy. Now you have ridden back to it alone, to put your name on a piece of it.",
    "start_year": 1844, "start_month": 5, "start_day": 30,
    "food": 30, "ammunition": 20, "medicine": 1, "trade_goods": 4, "horses": 100, "morale": 70, "health": 95,
    "name_food": "Provisions", "name_ammunition": "Powder", "name_medicine": "Remedies", "name_trade_goods": "Robes",
    "name_horses": "Horses", "name_morale": "Spirits", "name_health": "Health",
    "rep_a": "Nicholas", "rep_b": "Oglala", "rep_c": "Arapaho",
    "food_per_day": 0, "hunger_health": 0, "miles_per_day": 20, "horse_wear": 1, "trail_chance": 50,
    "hunt_ammo": 2, "hunt_success": 70, "hunt_food": 10, "contradiction": 0,
    "start_footer": "The ridge above the Cache la Poudre, May 1844.",
    "lost_title": "The Road Lost",
    "why_food": "You gave away more than you had, and the country did not give it back. You turn for the fort with nothing, and the claim waits for someone else.",
    "why_health": "The fever, the cold and the long rides catch up with you. Nicholas brings you back to the fort, and it is a long time before you ride anywhere again.",
    "why_horses": "Your last horse is gone. On foot, a hundred and eighty miles from the fort, a man is not a trader. He is a walker.",
    "why_morale": "You have had enough of forts and roads and other men's bargains. You go back east to Missouri, and the valley becomes a story you tell.",
    "camp_body": "A day in camp rests the horses and mends gear. A day's hunting costs 2 charges of powder and may bring in meat.",
    "camp_rest": "A day in camp. You mend a bridle, smoke, and watch the river do what it has always done.",
    "hunt_good": "An antelope, taken clean at long range. Provisions for the road.",
    "hunt_bad": "Nothing but wind and grasshoppers all day.",
    "trade_title": "The Company's Store",
    "trade_body": "At Fort Laramie everything is priced in buffalo robes. The company sets the prices, and the company is not in a hurry.",
    "title_image": IMG["ridge"], "camp_image": IMG["night"], "victory_image": IMG["horse_creek"], "lost_image": IMG["night"],
    "ending1": "false_promise | A Promise Too Large | You promised her the valley would always be her people's as much as yours. You meant it, and it was not yours to promise. She remembers it, in 1851 and long after. One day the government will ask you to choose, and that promise will be the first thing you think of.",
    "ending2": "she_chose | Two Claims | She looked at the valley, and then she chose it: not because you asked, but because the water was good, the grass was good, and her people could reach it in a few days' ride. There are two claims on the Cache la Poudre now, and only one of them is written down at the fort.",
    "ending3": " | The Claim | Your name is on a piece of the Cache la Poudre, in a book at Fort Laramie and in the minds of the people who watched you put it there. It will be twelve more years before you come back to stay.",
    "coda1": "claim_at_cache | Your claim takes in the bench where the powder was buried. You never tell anyone why that spot.",
    "coda2": "claim_by_father | Your claim runs up to the foothills where your father is buried, under the rocks you and Baptiste piled on him.",
    "coda3": "met_friday_1851&met_friday_boy | At Horse Creek, Friday remembered the boy he raced at the Green River. 'You said you would come back,' he said. 'So did I.'",
    "coda4": "met_friday_1851&!met_friday_boy | At Horse Creek you met Friday of the Arapaho, who speaks better English than the commissioners. You will meet him again, on the river.",
    "coda5": "learned_lakota | You speak Lakota now well enough to be lied to in it, Nicholas says, which is how you know you speak it.",
    "coda6": "sold_whiskey | You traded whiskey for robes like everyone else at the fort. You saw what it did in the camps, and you will see it again, across your own counter.",
    "coda7": "told_true | Parkman's book will come out in 1849. Whatever he wrote about the Oglala, he did not get it from you dressed up.",
    "history": "History: Antoine Janis staked a squatter's claim on the river bottom west of present Laporte on June 1, 1844, by his own account the first in what became Larimer County. He worked as a scout and interpreter out of Fort Laramie with his brother Nicholas, and in 1846 married First Elk Woman, an Oglala Lakota, at Fort Laramie; her brother Swift Bird gave her in marriage. Col. Stephen Kearny held council with the Lakota at Fort Laramie in June 1845, and Francis Parkman spent June 1846 there. The Fort Laramie (Horse Creek) Treaty was signed in September 1851; Friday of the Arapaho attended and went on to Washington. Janis returned to the Poudre to stay in 1858.",
}

LOCATIONS = [
    # id, name, summary, miles, post, image, mapX, mapY
    ("the_ridge", "The Ridge", "A hogback above the river, where the mountains end and the plains begin. Below you, the Cache la Poudre runs through its cottonwoods exactly as you remember it.", 0, False, IMG["ridge"], 24, 40),
    ("the_bottom", "The River Bottom", "A wide flat of grass and cottonwoods on the river's bend, a few miles below the canyon. Good water, good grass, shelter from the north wind. No one lives here year round. Yet.", 8, False, IMG["claim"], 31, 46),
    ("crow_creek", "Crow Creek", "A thin creek across the high plains north of the river. Antelope country, and a road for anyone going between the Platte and the mountains.", 70, False, IMG["trail"], 62, 10),
    ("fort_laramie", "Fort Laramie", "The American Fur Company's adobe fort where the Laramie River meets the North Platte: whitewashed walls, a blockhouse over the gate, and Lakota lodges on every side. The trade in buffalo robes runs through here, and lately so do the emigrants.", 180, True, IMG["fort"], 58, 1),
    ("oglala_camp", "The Oglala Camp", "A camp of Oglala lodges up the Laramie River from the fort: horse herds on the hills, meat on the racks, children everywhere. First Elk Woman's family camps here.", 186, False, IMG["elk"], 54, 2),
    ("the_valley", "The Valley Again", "Back on the Cache la Poudre, at the claim, with someone who has never seen it.", 366, False, IMG["claim"], 30, 46),
    ("horse_creek", "Horse Creek", "The mouth of Horse Creek on the North Platte, September 1851: more people than any of you has ever seen in one place, gathered to make a treaty.", 590, False, IMG["horse_creek"], 66, 1),
]

EVENTS = [
    # ---- The Ridge ---------------------------------------------------------
    ("i_return", "the_ridge", "Eight Years On", IMG["ridge"], "story", "!father_died",
     "You come over the hogback at evening and there it is: the river in its cottonwoods, the canyon mouth to the west, the plains going on forever to the east. Eight years. You were twelve, and you thought every river looked like this. Now you have seen a good many rivers, and none of them did.",
     [c("Camp on the ridge and watch the valley", "You don't sleep much. At first light a herd of elk crosses the river below you as if it were theirs, which it is.", spirits=6, days=1),
      c("Ride down while there is light", "You find the old trail along the bench in the dusk, mostly by memory, and camp by the water.", days=1)]),
    ("i_return_father", "the_ridge", "Eight Years On", IMG["ridge"], "story", "father_died",
     "You come over the hogback at evening and there it is: the river in its cottonwoods, the canyon mouth to the west, the foothills where you and Baptiste buried your father under a pile of rocks in the frozen ground. You were twelve. You have not been back since.",
     [c("Ride to the foothills and find his grave", "The rocks are still there, grown over with lichen and kinnikinnick. You add one more and stand there until it is dark.", spirits=8, flags="visited_grave", days=1),
      c("Not yet. Look at the valley first", "You watch the river until the light goes. He would have done the same.", spirits=4, days=1)]),

    # ---- The River Bottom --------------------------------------------------
    ("i_stake_cache", "the_bottom", "June 1, 1844", IMG["claim"], "story", "cache_recovered",
     "There is no land office within six hundred miles, and no law yet that lets a man own any of this. What you can do is claim it: mark the corners, tell the people who matter, and come back when the law catches up. You find yourself on the dry bench above the bottoms, looking at a patch of sod that is not quite like the rest. The cache. You could put your stakes here, or on the best grass on the river.",
     [c("Stake the claim around the old cache", "You pace it out from the cache: the bench, the bottoms below it, the bend of the river. It is not the best grass. It is the right place.", spirits=6, flags="claim_at_cache", days=1),
      c("Stake the best grass on the river", "Sensible. The bottom land will grow hay and graze horses, and that is what a claim is for.", spirits=2, flags="claim_on_grass", days=1)]),
    ("i_stake_father", "the_bottom", "June 1, 1844", IMG["claim"], "story", "father_died&!cache_recovered",
     "There is no land office within six hundred miles, and no law yet that lets a man own any of this. What you can do is claim it: mark the corners, tell the people who matter, and come back when the law catches up. The best grass is on the river bend. Up toward the foothills, the land is poorer, and your father is there.",
     [c("Run the claim up to the foothills, to his grave", "Poorer land, and a long walk to water. You don't care.", spirits=6, flags="claim_by_father", days=1),
      c("Stake the best grass on the river", "He would have told you to. 'Grass,' he would have said. 'You can't eat a view.'", spirits=2, flags="claim_on_grass", days=1)]),
    ("i_stake", "the_bottom", "June 1, 1844", IMG["claim"], "story", "!cache_recovered&!father_died",
     "There is no land office within six hundred miles, and no law yet that lets a man own any of this. What you can do is claim it: mark the corners, tell the people who matter, and come back when the law catches up. You walk the bottoms all day before you choose.",
     [c("Stake the best grass on the river bend", "The bottom land will grow hay and graze horses, and that is what a claim is for.", spirits=4, flags="claim_on_grass", days=1),
      c("Stake the dry bench above the floods", "Poorer grass, but the river will never come into your house. You have seen what this river does in June.", spirits=2, flags="claim_on_bench", days=1)]),
    ("i_riders", "the_bottom", "Visitors", IMG["claim"], "story", "",
     "While you are cutting stakes, three riders come down the river and stop at a polite distance: Arapaho men, out hunting. They watch you drive a stake into the ground, and one of them asks you, in signs and a little Lakota, what you think you are doing.",
     [c("Explain honestly, and give them coffee and tobacco", "You tell them you want to live here one day and trade. They tell you whose country it is, which you knew. They drink your coffee, and the oldest says he will tell his chief. It is the beginning of a conversation that will take the rest of your life.", provisions=-4, arapaho=5, flags="told_arapaho", days=1),
      c("Say you are only passing through", "They nod, and look at the stakes, and ride on. You were not passing through, and they know it.", arapaho=-3),
      c("Ask them about the old man at the beaver meadows", "One of them knows the family. The old man is dead, but the granddaughter who laughed at your Arapaho has three children. They laugh at your Arapaho too.", arapaho=4, spirits=4, flags="told_arapaho", days=1)]),

    # ---- Crow Creek ---------------------------------------------------------
    ("i_crow_creek", "crow_creek", "Riders on Crow Creek", IMG["trail"], "story", "",
     "On Crow Creek you meet a party of Oglala men coming home from a fight with the Pawnee, with horses that were not theirs last week. They are in a good mood. They are also thirty and you are one.",
     [c("Ride in openly and ask the news in Lakota", "Your Lakota makes them laugh, which is the best thing it could do. You ride the rest of the way to the fort with them, and learn more words than you did all last winter.", oglala=4, spirits=4, flags="learned_lakota"),
      c("Offer powder as a gift", "A generous gift, and well received.", powder=-6, oglala=3),
      c("Wait in the willows until they pass", "They pass. One of them looks straight at your hiding place and grins.", spirits=-3, days=1)]),

    # ---- Fort Laramie ---------------------------------------------------------
    ("i_fort", "fort_laramie", "Fort Laramie", IMG["fort"], "story", "",
     "Fort John on the Laramie, the company calls it, and everyone else calls it Fort Laramie: adobe walls, a gate with a blockhouse over it, a yard full of robes, horses, dogs and arguments. Nicholas is in the trade room interpreting between a company clerk and an Oglala man who is getting the worse of the deal. He sees you and grins. 'You staked it, then,' he says. 'Good. Now come and earn something.'",
     [c("Work as an interpreter with Nicholas", "All summer and fall you stand in the trade room and the council yard, turning Lakota into English and back. You learn that the hardest words are the numbers.", robes=8, nicholas=4, oglala=2, flags="learned_lakota,interpreter", days=150),
      c("Trade on your own account", "You take goods out to the camps on credit and bring robes back. Some trades go well.", robes=12, health=-4, nicholas=1, flags="i_trader", days=150),
      c("Hunt meat for the fort", "The fort eats a great deal of buffalo. You spend the season keeping it fed.", provisions=15, powder=-6, robes=5, health=-3, days=150)]),
    ("i_whiskey", "fort_laramie", "The Robe Trade", IMG["fort"], "story", "",
     "Winter is the season for robes, and robes come in faster where there is whiskey. It is against the law to trade it in Indian country, and every post on the Platte does it anyway: the company with its kegs, and the traders up from Taos with their 'lightning'. The clerk gives you a keg to take out to the winter camps.",
     [c("Refuse the keg and trade goods only", "Fewer robes, and the clerk calls you a Methodist. In the camps they remember who came without it.", robes=3, oglala=4, spirits=-2, flags="no_whiskey", days=218),
      c("Take it, like everyone else", "The robes come in fast. So do the fights, and the morning after in a camp where a man has been killed over nothing. You do not take a second keg.", robes=10, oglala=-4, spirits=-6, flags="sold_whiskey", days=218),
      c("Spend the winter in the fort keeping the books", "Warm, dull and safe. You learn how the company counts, which is a kind of education.", robes=4, nicholas=2, days=218)]),
    ("i_kearny", "fort_laramie", "The Colonel's Council", IMG["fort"], "story", "",
     "June 1845. Colonel Stephen Kearny comes up the Platte with five companies of dragoons, the first soldiers most of the Lakota have seen, and holds a council outside the fort. He tells the chiefs to leave the emigrants alone and to stay away from whiskey, and he fires a howitzer to make his point. The chiefs say the emigrants are killing their buffalo and burning their wood. Nicholas is interpreting for the colonel, and he gives you the chiefs' side.",
     [c("Interpret every word exactly", "It is harder than it sounds: the colonel's words are a threat, and the chiefs' words are a complaint, and neither man wants to hear the other. You give both of them exactly what was said.", oglala=3, nicholas=2, flags="interpreted_true", days=3),
      c("Soften the colonel's threats", "The council goes smoothly, and a chief thanks the colonel for his kind words, which were not kind. Nicholas looks at you a long time afterward.", oglala=1, nicholas=-3, days=3),
      c("Make sure the chiefs' complaint is heard", "You tell the colonel exactly how many buffalo the emigrants shot for sport. He writes it down. Whether anyone in Washington ever reads it is another matter.", oglala=4, nicholas=1, flags="interpreted_true", days=3)]),
    ("i_emigrants", "fort_laramie", "The Emigrant Road", IMG["trail"], "story", "",
     "All that summer the wagons come up the Platte, thousands of them, bound for Oregon: white tops, worn-out oxen, people who have never slept outdoors before April. They stop at the fort to rest, trade, and throw away the furniture they should never have brought.",
     [c("Trade fresh horses for their worn-out cattle", "The cattle fatten on the Laramie grass, and next year you sell them to the next wagons. It is the best trade on the river, and you are not the only one who knows it.", robes=6, horses=-10, days=324),
      c("Guide a train over South Pass for pay", "Six weeks on the road and back, and the worst part is the people. You get them over the pass alive.", robes=8, health=-8, provisions=-6, days=324),
      c("Tell them how to camp without burning out the Lakota's grass", "Most of them don't listen. A few do. The Lakota notice which ones.", oglala=3, spirits=2, days=324)]),

    # ---- The Oglala Camp ---------------------------------------------------
    ("i_first_elk", "oglala_camp", "First Elk Woman", IMG["elk"], "story", "",
     "Spring 1846. You have been coming to this camp all winter, with your brother and on your own, and not always on business. First Elk Woman is about twenty-five, older than you, quick with her hands and quicker with her tongue, and not impressed by traders. Today she sits down across the fire from you and asks you straight out where you would live, among whose people, and what you would do when the whites come.",
     [c("Tell her the truth: the valley, the trading, and that the whites will come", "You tell her about the Cache la Poudre, and that you mean to trade there, and that you do not know what will happen when the emigrants find it. She listens to the whole thing. 'At least you know you don't know,' she says.", oglala=4, flags="honest_answer"),
      c("Promise her the valley will always be her people's as much as yours", "You mean it. She looks at you a long time. 'That is a large promise,' she says. 'Who will keep it, after you?'", oglala=2, spirits=4, flags="false_promise"),
      c("Ask her what she wants", "She is quiet for a while. 'Good water. My mother close enough to visit. A man who comes home.' Then she laughs at you. 'You thought I would want the river.'", oglala=3, flags="asked_her")]),
    ("i_swift_bird", "oglala_camp", "Swift Bird's Terms", IMG["camp"], "story", "",
     "Her brother, Swift Bird, does the talking now. A marriage is between families, not only two people, and he wants to know what kind of family you are. Horses, of course. But also: will you feed her relatives when they come to you hungry? Will you trade fairly with her people? Will you stand with them when it matters?",
     [c("Give horses, the best you have", "Swift Bird looks them over carefully and says nothing, which is good.", horses=-25, oglala=5, days=36),
      c("Give robes and trade goods", "Generous, if a little like a trader.", robes=-8, oglala=3, days=36),
      c("Give horses, and promise to feed her family when they come", "Swift Bird holds you to it with his eyes. 'They will come,' he says. 'Every winter.' They will.", horses=-20, provisions=-8, oglala=7, flags="kin_promise", days=36)]),
    ("i_parkman", "oglala_camp", "The Man With the Notebook", IMG["fort"], "story", "",
     "June 1846. A young man from Boston, Francis Parkman, has come to the fort with his cousin to see the West before it is gone, and he is going out to live with an Oglala band for the summer. He is sick and stubborn and writes everything down. He asks you about the Lakota: their ways, their wars, their character.",
     [c("Tell him plainly what you know", "He writes it down, though not, you suspect, all of it. Some of what you say does not fit the book he already has in his head.", spirits=2, flags="told_true"),
      c("Tell him the stories he wants to hear", "Scalps, war parties, wild horses. His pencil flies. You will read some of it, years from now, and wince.", spirits=4, oglala=-2, flags="told_tales"),
      c("Say you are busy", "You are. He finds other people to tell him things.")]),
    ("i_marriage", "oglala_camp", "The Marriage", IMG["elk"], "story", "",
     "Swift Bird gives his sister in marriage at Fort Laramie in the summer of 1846. Her relatives come, and yours, which means Nicholas, two clerks and a man from Taos who wandered in. The company's books record the marriage of Antoine Janis; they do not record her name.",
     [c("Hold a feast for her relatives", "Everything you have goes into the kettles, and her family talks about it for years.", provisions=-12, robes=-3, oglala=4, spirits=6, flags="married", days=40),
      c("Keep it simple and save for the claim", "Her mother thinks you are mean. First Elk Woman says you are careful. It amounts to the same thing for now.", spirits=2, oglala=-2, flags="married", days=40)]),

    # ---- The Valley Again --------------------------------------------------
    ("i_show_her", "the_valley", "Showing Her the River", IMG["claim"], "story", "",
     "Late summer, 1846. You bring her to the Cache la Poudre for the first time. She rides the whole length of the claim without saying anything, looks at the river, the grass, the cottonwoods, the line of the foothills. Then she gets down and puts her hand in the water.",
     [c("Wait for her to speak", "'It is a good place,' she says at last. 'My people can reach it. The Arapaho will have to agree.' It is a decision, and it is hers.", spirits=6, flags="she_chose", days=4),
      c("Tell her your plans for the house and the store", "She listens politely. 'Here?' she says, pointing at a spot thirty yards from where you meant. 'Here is better. The water won't come here.' She is right.", spirits=4, flags="she_chose", days=4),
      c("Show her the cache, or your father's grave", "You tell her why this place. She doesn't say much, but that night she asks your father's name, and says it once, carefully, the Lakota way.", spirits=8, oglala=1, days=4)]),
    ("i_years", "the_valley", "The Years Between", IMG["night"], "story", "",
     "You do not stay. There is no store yet, and no one to trade with but the Arapaho, who come and go with the buffalo. So you go back north, to the fort and her people, and the claim waits. The years pass: children, winters, the robe trade. In 1849 word comes that wagons have come up the Cache la Poudre for the first time, gold hunters bound for California on what people are calling the Cherokee Trail. They crossed your claim.",
     [c("Ride down to see what they left", "Wheel ruts across the bottoms, burned cottonwoods, a broken wagon tongue, and a grave. The first of many.", spirits=-4, health=-2, flags="saw_ruts", days=1841),
      c("Let it be; you are needed at the fort", "Nicholas says the road will bring trade one day. You say it will bring a great deal more than trade.", robes=6, nicholas=2, days=1841),
      c("Tell her family what is coming", "They have heard. The emigrants on the Platte are already more than the buffalo can stand. Swift Bird says the whites are like the grasshoppers: no one of them matters, and together they eat everything.", oglala=3, days=1841)]),

    # ---- Horse Creek ---------------------------------------------------------
    ("i_horse_creek", "horse_creek", "The Great Council", IMG["horse_creek"], "story", "",
     "September 1851. Ten thousand people, maybe more, camped along the North Platte at the mouth of Horse Creek: Lakota, Cheyenne, Arapaho, Shoshone, Crow, Arikara, Assiniboine, Mandan and Gros Ventre, many of them enemies, and a few hundred white men with a treaty, and a wagon train of presents that is late. Nicholas is busy from dawn to dark. So are you.",
     [c("Interpret for the Oglala headmen", "Long days, every word weighed. The commissioners want lines on a map; the headmen want to know who will keep the emigrants off their grass.", nicholas=3, oglala=3, health=-4, flags="at_council", days=13),
      c("Watch the camps and listen", "You see more nations together in one place than anyone has ever seen. You will not see it again; no one will.", spirits=6, flags="at_council", days=13)]),
    ("i_friday", "horse_creek", "Friday", IMG["friday"], "story", "",
     "In the Arapaho camp, interpreting for the Arapaho, is a man about your age who speaks English better than the commissioners do. They call him Friday. Thomas Fitzpatrick, the Indian agent running this council, found him as a lost boy twenty years ago, raised him and sent him to school in St. Louis, and he went home to his people in 1838. He asks you where you are from. When you say the Cache la Poudre, he looks at you properly for the first time.",
     [c("Tell him about your claim, and ask his leave", "'You are asking now?' he says. 'Good. Most of them don't ask at all.' He says he will speak to his people about a trader on the river. He does not say yes.", arapaho=5, flags="met_friday_1851", days=1),
      c("Ask him what the treaty means for the Arapaho", "'It means they will draw a line around us,' he says, 'and pay us to stay inside it, for fifty years. We will see about the fifty years.' The Senate will cut it to ten.", arapaho=3, flags="met_friday_1851", days=1),
      c("Leave him to his work", "He is busy, and so are you.")]),
    ("i_treaty", "horse_creek", "The Paper", IMG["horse_creek"], "story", "",
     "The treaty is signed on September 17. It draws lines around each nation's country, promises fifty thousand dollars of goods a year for fifty years, and gives the government the right to build roads and posts on Indian land. The Cache la Poudre is inside the country of the Cheyenne and Arapaho. Swift Bird asks you what the paper really says.",
     [c("Tell him exactly what it says", "He listens to the whole thing, including the roads. 'So they are buying the right to come,' he says. 'And we are selling it for blankets.' You don't argue.", oglala=4, flags="told_treaty"),
      c("Tell him it means peace", "It does, for a while. He finds out about the roads from someone else.", oglala=-3),
      c("Say you don't know yet", "It is true, as far as it goes. He looks at you the way his sister does when you are being careful.", oglala=1)]),

    # ---- Trail events ------------------------------------------------------
    ("t_i_buffalo", "", "Buffalo on the Plains", IMG["trail"], "trail", "",
     "A herd of buffalo grazing across the road, a few hundred, in no hurry.",
     [c("Run one for meat", "A cow, cleanly. Meat for a week and a robe to trade.", provisions=10, powder=-2, robes=1),
      c("Ride around them", "Half a day out of your way.")]),
    ("t_i_hail", "", "Hail", IMG["trail"], "trail", "",
     "Out of a clear afternoon a black cloud, and then hail the size of plums. There is no shelter on the plains.",
     [c("Shelter under your saddle", "Bruised all over. The horses scatter and take an hour to catch.", health=-5, horses=-5),
      c("Ride for the creek bank", "You make the cut bank as it starts, and come out of it with a story.", spirits=2)]),
    ("t_i_graves", "", "Graves by the Road", IMG["trail"], "trail", "",
     "Along the Platte road, the emigrants' graves: a board with a name and a date, a ring of stones, a shallow hole where wolves have been. Cholera, mostly, someone says.",
     [c("Stop and put the stones back", "It takes an hour. Nobody will know you did it.", spirits=2, days=1),
      c("Ride on", "You ride on. There are more ahead.", spirits=-2)]),
    ("t_i_horses", "", "Horse Thieves", IMG["night"], "trail", "",
     "In the night something spooks the horses. In the morning two are gone, and there are pony tracks going north: Crow, maybe, a long way from home.",
     [c("Follow the tracks", "A day's hard riding gets one horse back. The other is in the Crow country by now.", horses=-6, health=-3, days=1),
      c("Let them go", "It is part of the price of the country.", horses=-12)]),
    ("t_i_river", "", "The Laramie in Flood", IMG["trail"], "trail", "",
     "The Laramie River is running bank-full and brown.",
     [c("Swim the horses across", "Everyone makes it. Your powder does not stay dry.", powder=-4, horses=-4),
      c("Wait a day for it to drop", "A day lost, and an easy crossing.", days=1)]),
]

TRADES = [
    # locationId, label, food, ammo, med, robes, horses, spirits, health, rA, rB, rC, result
    ("fort_laramie", "Powder and lead (+12 powder, -3 robes)", 0, 12, 0, -3, 0, 0, 0, 0, 0, 0, "The clerk weighs it out and writes it down."),
    ("fort_laramie", "Flour, coffee and sugar (+15 provisions, -3 robes)", 15, 0, 0, -3, 0, 2, 0, 0, 0, 0, "Coffee at the fort costs a dollar a pint, and it is worth it."),
    ("fort_laramie", "A good horse (+20 horses, -6 robes)", 0, 0, 0, -6, 20, 0, 0, 0, 0, 0, "A buckskin with a hard mouth and good legs."),
    ("fort_laramie", "Remedies (+1 remedies, -2 robes)", 0, 0, 1, -2, 0, 0, 0, 0, 0, 0, "Calomel and quinine, and advice for free."),
    ("fort_laramie", "Blue cloth and beads for her family (+3 Oglala, -4 robes)", 0, 0, 0, -4, 0, 0, 0, 0, 3, 0, "Her mother approves of the blue."),
]

if __name__ == "__main__":
    write_chapter("ch1-interlude", "interlude.py", CHAPTER, LOCATIONS, EVENTS, TRADES)
