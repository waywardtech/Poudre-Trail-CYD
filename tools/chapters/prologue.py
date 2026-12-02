#!/usr/bin/env python3
"""The Prologue, "Cache la Poudre" (autumn 1836 - summer 1837), as data.

  python tools/chapters/prologue.py    -> data/ch0-prologue/ (CSVs, events/*.txt, chapter.txt)

Story and sources: docs/v2-story-bible.md, section 5, Prologue. The player is
Antoine Janis, twelve, on his first season with his father's trapping party.
Baptiste, the old engage, is a composite character (licence).

Resource slots are renamed by chapter.txt:
  food = Meat (days of food for the party)   ammunition = Powder (charges)
  medicine = Remedies    trade goods = Plews (beaver pelts)
  horses = Horses        morale = Spirits    health = Health
  standings: rep_janis = Father, rep_friday = Arapaho, rep_mason = Ute

Images are "v2:SLUG|FALLBACK": the v2 game shows the new painting when its file is
on the SD card and the fallback (an existing painting) until it is delivered.
"""
import csv, io, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "data", "ch0-prologue")

IMG = {
    "canyon": "v2:21-p-canyon-fall|04-canyon",
    "meadow": "v2:22-p-beaver-meadow|06-council-tree",
    "hides":  "v2:23-p-hide-camp|19-night-camp",
    "cache":  "v2:24-p-cache|15-stone-point",
    "winter": "v2:25-p-winter-camp|19-night-camp",
    "spring": "v2:26-p-spring-river|17-ford",
    "rendezvous": "v2:27-p-rendezvous|16-trail",
    "father": "v2:28-p-father|03-janis",
    "trail":  "v2:21-p-canyon-fall|16-trail",
}

CHAPTER = {
    "id": "prologue",
    "title": "Cache la Poudre",
    "intro": "Autumn, 1836. You are Antoine Janis, twelve years old, and this is your first season in the mountains with your father's trapping party. Beaver is still worth money, for now. The river you are going to has no name on any map you have seen.",
    "start_year": 1836, "start_month": 9, "start_day": 15,
    "food": 50, "ammunition": 40, "medicine": 2, "trade_goods": 0, "horses": 100, "morale": 70, "health": 90,
    "name_food": "Meat", "name_ammunition": "Powder", "name_medicine": "Remedies", "name_trade_goods": "Plews",
    "name_horses": "Horses", "name_morale": "Spirits", "name_health": "Health",
    "rep_a": "Father", "rep_b": "Arapaho", "rep_c": "Ute",
    "food_per_day": 1, "miles_per_day": 8, "horse_wear": 1, "trail_chance": 60, "hunger_health": 1,
    "hunt_ammo": 2, "hunt_success": 65, "hunt_food": 8, "contradiction": 0,
    "start_footer": "The canyon mouth, September 1836.",
    "lost_title": "The Season Lost",
    "why_food": "The meat ran out in the deep snow, and the game had gone down to the plains. The party does not come out of the mountains in the spring.",
    "why_health": "The cold water and the hard country wore you down past mending. Baptiste carries you out, and your trapping is over.",
    "why_horses": "The last of the horses is gone. Without them the plews cannot be carried, and a season's work stays in the mountains.",
    "why_morale": "The party has had enough. Your father calls the season off, and you walk back east with nothing to show for it.",
    "camp_body": "A day in camp mends gear and rests the horses, and costs a day's meat. A day's hunting costs 2 charges of powder and may bring in meat.",
    "camp_rest": "A day in camp. You mend moccasins, grease the traps, and let the horses graze. Baptiste sleeps in the sun like a cat.",
    "hunt_good": "You come back bloody to the elbows and proud of it. Meat for the party.",
    "hunt_bad": "The elk smelled you long before you saw them. You come back with wet feet and nothing else.",
    "trade_title": "The Company's Tent",
    "trade_body": "The fur company prices everything in plews, and the prices are high. Beaver is falling, they say.",
    "title_image": IMG["canyon"], "camp_image": IMG["winter"], "victory_image": IMG["rendezvous"], "lost_image": IMG["winter"],
    "ending1": "father_died | Antoine Alone | You came out of the mountains without your father, and the company man at the rendezvous paid you as if you were a man, because now you were. You will come back to that river. You will not be able to say why, except that he is there.",
    "ending2": "cheated_packs | A Light Pack | The company's clerk found the poor plews in the middle of your packs before your father did. He paid for the good ones and remembered your name. In the mountains, a name is most of what you own.",
    "ending3": "cache_recovered&honest_packs | The Name of the River | The powder you buried in the snow came out of the ground dry in the spring, and your packs were honest all the way through. Years later, when people ask how the river got its name, you will tell them: we hid the powder there. Cache la poudre.",
    "ending4": " | The First Season | You survived your first season, which is more than some of the men at the rendezvous can say about theirs. You know how to read a slide, set a trap, and keep your mouth shut in another people's country. It is a start.",
    "coda1": "learned_sign1&learned_sign2 | Baptiste says you read sign like someone who was raised to it. From him, that is the highest praise there is.",
    "coda2": "asked_leave | You think often about the family at the beaver meadow, and the girl who laughed at your Arapaho.",
    "coda3": "met_friday_boy | And there is the Arapaho boy with the English name, Friday, who said he would go home to his people one day. You believe him.",
    "coda4": "saw_missionaries | You will remember the two missionary wives at the rendezvous for the rest of your life, mostly the way the whole camp went quiet when they walked by.",
    "coda5": "killed_bear | The bear's claws hang around your neck. Baptiste says they make you look like a fool. You keep them anyway.",
    "history": "History: Antoine Janis was born in Missouri in 1824 and may have first come to the Cache la Poudre with his father in 1836. The story that a trapping party with his father buried its powder on the south bank comes from Janis himself, told to Abner Loomis; the river's name was already in use by 1835. Janis came back to stake a claim on the river in June 1844.",
}

LOCATIONS = [
    # id, name, summary, miles, post, image, mapX, mapY
    ("canyon_mouth", "Canyon Mouth", "Where the river leaves the mountains in a run of gravel and riffles. Nothing here is built. Your father says the beaver are thick upriver, if nobody has been there first.", 0, False, IMG["canyon"], 14, 36),
    ("beaver_meadows", "The Beaver Meadows", "Pond after pond behind beaver dams, willow and grass between, the mountains close on every side. This is the work of the season, and it is cold.", 14, False, IMG["meadow"], 6, 22),
    ("cottonwood_bottoms", "Cottonwood Bottoms", "Big cottonwoods along a bend of the river, out on the edge of the plains. Good grass, good wood, and the old trees where the people of this country meet.", 34, False, IMG["hides"], 40, 64),
    ("south_bank", "The South Bank", "A dry bench above the river, a single cottonwood, the foothills close. The sky to the west has gone the colour of lead.", 44, False, IMG["cache"], 24, 50),
    ("winter_camp", "Winter Camp", "A side valley in the foothills, out of the wind, with a rock wall at its back. You will be here until the snow lets you go.", 54, False, IMG["winter"], 8, 58),
    ("south_bank_spring", "The South Bank, Spring", "The bench above the river again, the snow gone to mud. The river is loud now, brown and rising.", 64, False, IMG["spring"], 25, 47),
    ("green_river", "Green River Rendezvous", "Over the mountains to the summer rendezvous: the fur company's tents, hundreds of lodges, horse races, whiskey and news. Here the season's plews become money.", 360, True, IMG["rendezvous"], 0, 4),
]


def ch(label, result, food=0, ammo=0, med=0, plews=0, horses=0, spirits=0, health=0,
       father=0, arapaho=0, ute=0, flags="", days=0):
    return [label, food, ammo, med, plews, horses, spirits, health, father, arapaho, ute, flags, result, days]


# Each event: id, location ("" for trail/timed), title, image, kind, requires, body, choices
EVENTS = [
    # ---- Canyon Mouth ------------------------------------------------------
    ("p_mouth", "canyon_mouth", "The Canyon Mouth", IMG["canyon"], "story", "",
     "Your father calls a halt where the river comes out of the rock. Four men, you, eleven horses and a hundred and twenty pounds of iron traps. Baptiste, who has trapped these mountains since before you were born, sits his horse and looks at the water a long time before he says anything. 'Beaver,' he says at last. 'And people. Both.'",
     [ch("Help your father make camp", "You cut poles, picket the horses and carry water. Your father does not say anything, which from him is approval.", father=2, spirits=2, days=1),
      ch("Walk the river with Baptiste", "Baptiste walks slowly and talks less. By dark you have seen three beaver slides, an old fire ring, and the place where a deer crossed this morning.", flags="with_baptiste", days=1)]),
    ("p_sign_mouth", "canyon_mouth", "Sign by the Water", IMG["meadow"], "story", "",
     "At the edge of a slide worn smooth by beaver, there is a print in the mud: a moccasin, small, the toe turned in. The edges are still sharp. Baptiste crouches and waits for you to tell him what it means.",
     [ch("Read it: one person, a day old, going upriver", "'Good,' Baptiste says. 'A woman, I think, carrying something. Arapaho cut, maybe. This is their country.' He covers the print with his hand as if to keep it.", spirits=2, flags="learned_sign1", days=1),
      ch("Set traps at the slide straight away", "You catch two beaver by morning. You also put your traps across someone's path to the water. Baptiste pulls them without a word.", plews=2, arapaho=-1, flags="careless_once", days=1),
      ch("Ask your father what it means", "Your father glances at it and back at you. 'Look first,' he says. 'Then ask.' It is all he says about it all week.", father=1, days=1)]),

    # ---- The Beaver Meadows ------------------------------------------------
    ("p_whose_meadow", "beaver_meadows", "Whose Meadow", IMG["meadow"], "story", "",
     "The best meadow on the river has a camp at its lower end: three lodges, horses, smoke, a rack of drying meat. An Arapaho family hunting the fall. They have seen you; nobody pretends otherwise. Your father looks at the beaver sign, at the lodges, and at you.",
     [ch("Ask leave, with a gift of tobacco and powder", "Your father does the talking, with his hands and twenty words of Arapaho. The old man takes the tobacco and gives you the upper ponds. His granddaughter laughs at your Arapaho, which is fair.", ammo=-5, arapaho=4, father=1, flags="asked_leave", days=2),
      ch("Trap the far end quietly", "You take beaver from the upper ponds for three days. On the fourth morning two of your traps are gone and the camp is gone with them.", plews=6, arapaho=-3, flags="trapped_quiet", days=3),
      ch("Move on to the next meadow", "Two days' hard climbing to a poorer meadow. Baptiste approves. Your father counts the days and doesn't.", food=-2, spirits=-3, days=4)]),
    ("p_fall_hunt", "beaver_meadows", "The Fall Hunt", IMG["meadow"], "story", "",
     "This is the work. Before dawn and again at dusk, wade into the ponds to the thigh, set the trap at the bank under a hand of water, stake the chain in deep water so the beaver drowns, and smear castoreum on a twig above it. Then raise the traps, skin, and do it all again. Your legs stop hurting after a week. Then they stop feeling anything.",
     [ch("Work the meadows three weeks", "Three weeks of cold water and beaver tail for supper. Twenty-four plews on the hoops and you cannot feel your feet.", plews=14, food=22, health=-8, days=21, flags="fall_hunt"),
      ch("Trap two weeks, then hunt elk", "Fewer plews, more meat. The elk come down early this year and you get two.", plews=9, food=30, ammo=-4, health=-5, days=14, flags="fall_hunt"),
      ch("Let Baptiste wade; you skin and stretch", "Baptiste sets the deep water. You skin, flesh and hoop until your hands crack. He is sixty and he never complains, which is worse.", plews=10, food=18, health=-3, father=-1, days=18, flags="fall_hunt")]),
    ("p_ice", "beaver_meadows", "Skim Ice", IMG["meadow"], "story", "",
     "One morning there is ice at the edges of the ponds, thin as paper. To set a trap you have to break it with your bare feet. The beaver are still working; the fur is getting better every day.",
     [ch("Break the ice and set anyway", "The best plews of the season, and a cough you will have until spring.", plews=5, health=-10, days=4),
      ch("Wait for a warm spell", "It comes, after four cold days of eating and waiting.", food=-4, spirits=-2, days=4),
      ch("Raise the traps and go down to the plains", "Your father agrees. 'The fur will be there in spring,' he says. 'So will we, if we're careful.'", father=2, days=1)]),

    # ---- Cottonwood Bottoms ------------------------------------------------
    ("p_hoops", "cottonwood_bottoms", "Plews on the Hoops", IMG["hides"], "story", "",
     "In the cottonwood bottoms you catch up on the hide work. Every plew has to be fleshed clean, laced into a willow hoop, dried in the shade and folded fur in. A poorly dressed plew rots in the pack. Your father inspects your work without comment and sets aside two of your hoops to do again.",
     [ch("Take care over every pelt", "Six days of scraping. Your father says a good plew is worth two poor ones, and for the first time you believe him.", spirits=2, father=2, flags="careful_work", days=6),
      ch("Hurry: the weather is turning", "Two days, and two of your plews go soft and stinking in the pack. Baptiste throws them in the river.", plews=-2, days=2)]),
    ("p_sign_bear", "cottonwood_bottoms", "Tracks at the Spring", IMG["hides"], "story", "",
     "At the spring below camp there are tracks in the mud you have not seen before: wide, toes close together and turned in, claw marks well ahead of the toes. The elk you hung in the trees last night is down and dragged.",
     [ch("A grizzly, big, last night: move the horses close", "'Yes,' says Baptiste, already moving. 'And he will come back for the rest.' You picket the horses inside the firelight.", horses=5, flags="learned_sign2,warned_bear"),
      ch("A black bear: nothing to worry about", "Baptiste looks at you and then at the claw marks, and says nothing, and moves the horses himself.", spirits=-2),
      ch("Wolves dragged it", "'Wolves don't leave that,' Baptiste says, pointing at the claw marks. 'Look again.'", spirits=-1)]),
    ("p_grizzly", "cottonwood_bottoms", "The Bear at the Carcass", IMG["hides"], "story", "",
     "At dusk the bear is there, between camp and the horses, tearing at what is left of the elk. It is bigger than any animal you have seen. It knows you are there and does not care.",
     [ch("Wait it out and guard the horses", "It feeds half the night and leaves. One horse breaks its picket and runs; it takes a day to find.", horses=-10, days=1),
      ch("Drive it off with noise and fire", "It runs at you, stops, and runs away. You find out later you were the one shouting loudest.", ammo=-2, health=-6, spirits=4, flags="faced_bear"),
      ch("Shoot it", "Four balls and it is still coming when it dies. Meat and a robe, and Baptiste's hands are shaking for an hour.", ammo=-6, food=20, health=-12, father=1, flags="killed_bear")]),

    # ---- The South Bank ----------------------------------------------------
    ("p_snow", "south_bank", "The First Snow", IMG["cache"], "story", "",
     "The storm comes over the mountains in an afternoon. By dark the snow is to the horses' knees and still falling. The pack horses cannot carry the traps, the powder and the plews through drifts to winter camp. Your father looks at the dry bench, the single cottonwood, and the packs.",
     [ch("Cache the powder and heavy goods here", "'We'll bury it,' your father says. 'Cache la poudre. We'll come back for it in spring.' The horses go on lighter.", ammo=-25, horses=10, flags="cached,winter", days=1),
      ch("Push on with everything", "Two days through drifts. Two horses go down and do not get up.", horses=-25, health=-6, flags="winter", days=2),
      ch("Turn back to the bottoms and wait it out", "Four days of waiting, and the snow does not stop. You go on in the end, carrying everything.", food=-6, spirits=-5, horses=-10, flags="winter", days=4)]),
    ("p_cache", "south_bank", "Making the Cache", IMG["cache"], "story", "cached",
     "A cache is a jug-shaped hole, narrow at the top and wide at the bottom, dug where water will not reach it, lined, filled and sealed so that no one who did not see it made can find it. Anyone watching while you dig will know exactly where it is. Your father gives you the choice of where, which is a test.",
     [ch("Dig deep on the dry bench; carry the spoil to the river", "Two days in the snow. You carry every basket of dirt to the river and throw it in, and you lay the sod back so the snow covers it smooth. Even you can barely find it.", health=-4, flags="cache_kept", days=2),
      ch("Dig quickly by the cottonwood and blaze the tree", "Done in a day. The blaze is clear and white on the trunk, so you will find it again. So will anyone.", flags="cache_blazed", days=1),
      ch("Dig in the soft bank by the water; it's faster", "Done by noon. The ground was soft for a reason, Baptiste says, and does not say what it is.", flags="cache_wet", days=1)]),

    # ---- Winter Camp -------------------------------------------------------
    ("p_winter_kin", "winter_camp", "The Starving Moon", IMG["winter"], "story", "asked_leave",
     "By the moon the Arapaho call the hungry one, the elk have gone down to the plains and the meat is nearly gone. Then smoke rises in the next valley: the family from the beaver meadow, wintering close. The old man remembers the tobacco and the boy who asked.",
     [ch("Visit their camp and trade plews for meat", "They feed you before they talk business, and drive a fair bargain after. You come back with meat, and with the girl's opinion of your Arapaho, which has not improved.", food=80, plews=-4, arapaho=3, spirits=4, health=8, days=70),
      ch("Eat one of the horses", "It keeps you alive. You do not name the horses after that.", food=74, horses=-30, spirits=-6, health=4, days=70),
      ch("Hunt in the deep snow", "Days of floundering in drifts to your waist for two thin deer.", food=60, ammo=-6, health=-12, days=70)]),
    ("p_winter", "winter_camp", "The Starving Moon", IMG["winter"], "story", "!asked_leave",
     "By the moon the Arapaho call the hungry one, the elk have gone down to the plains and the meat is nearly gone. Smoke rises in the next valley: an Arapaho family wintering close. They know who you are, and how you trapped their meadow, or didn't.",
     [ch("Go to their camp and offer plews for meat", "They trade, but they make you wait in the cold a long time first, and the price is high. You understand why.", food=72, plews=-7, arapaho=2, health=5, days=70),
      ch("Eat one of the horses", "It keeps you alive. You do not name the horses after that.", food=74, horses=-30, spirits=-6, health=4, days=70),
      ch("Hunt in the deep snow", "Days of floundering in drifts to your waist for two thin deer.", food=60, ammo=-6, health=-12, days=70)]),
    ("p_fever", "winter_camp", "Fever", IMG["father"], "story", "",
     "Your father has been coughing since the ice. Now he is burning, and talks in French to people who are not there. There are remedies in the possibles bag, enough for one bad sickness. 'Keep them,' he tells you, when he is clear. 'For the spring. For you.'",
     [ch("Give him the remedies anyway", "He is angry for a day and alive for a long time after. He never mentions it, and never forgets it.", med=-1, father=4, health=-2, flags="father_lived", days=7),
      ch("Do as he says", "He was always the one who knew. This once he was wrong. Baptiste and you bury him under rocks in the frozen ground, and Baptiste says the prayers.", spirits=-20, flags="father_died", days=7)]),
    ("p_neighbours", "winter_camp", "Two Camps on One Ridge", IMG["winter"], "story", "",
     "A Ute hunting party has come over the range and camped on the ridge above you, and the Arapaho are in the next valley. They are enemies over horses and hunting grounds. Your camp is between them, and both know it.",
     [ch("Keep your fires low and stay out of it", "Six tense days. Both parties leave you alone, mostly because you made yourselves easy to ignore.", spirits=-3, days=6),
      ch("Warn the Arapaho camp", "They move their horses in the night. The Ute go home with nothing, and with a good idea who to thank for it.", arapaho=4, ute=-5, flags="warned_arapaho", days=2),
      ch("Trade with the Ute hunters too", "They have powder to spare and want plews. The Arapaho see your visitors come and go, and remember.", plews=-3, ammo=8, ute=4, arapaho=-2, days=3)]),
    ("p_thaw", "winter_camp", "The Thaw", IMG["winter"], "story", "",
     "One morning the creek is running under the ice and water drips off the rock wall all day. The elk come up from the plains, thin and wary. It is not spring yet, but it is coming.",
     [ch("Hunt the elk as they come up", "Two cows and a young bull. You eat until you are sick and smoke the rest.", food=55, ammo=-4, spirits=6, health=10, flags="spring", days=40),
      ch("Break camp early and go for the cache", "The snow is still deep in the shade. You get there tired and hungry, but first.", food=34, health=-2, flags="spring", days=30)]),

    # ---- The South Bank, Spring --------------------------------------------
    ("p_cache_kept", "south_bank_spring", "The Cache", IMG["spring"], "story", "cache_kept",
     "You find the place by the cottonwood and the line of the hills, because there is nothing else to find it by. The sod is where you left it. Under it, the powder is dry.",
     [ch("Dig it out", "Dry powder, every keg. Baptiste laughs out loud, the first time all winter.", ammo=25, spirits=6, flags="cache_recovered")]),
    ("p_cache_blazed", "south_bank_spring", "The Blazed Tree", IMG["spring"], "story", "cache_blazed",
     "The blaze on the cottonwood is easy to see from a long way off. So is the hole under it: open, the hides torn, most of the powder gone. Tracks lead away east, a week old.",
     [ch("Follow the tracks", "Three days east to a camp of hunters who say they found it fair. You get some of it back, and a lesson for nothing.", ammo=10, health=-6, days=3),
      ch("Let it go", "It was a cache anyone could find. That was the lesson.", spirits=-6)]),
    ("p_cache_wet", "south_bank_spring", "Wet Powder", IMG["spring"], "story", "cache_wet",
     "The soft bank was soft because the river comes up into it every spring. The cache is half full of water. The powder is paste.",
     [ch("Dry what you can in the sun", "Three days of spreading powder on robes. A third of it will fire.", ammo=8, days=3),
      ch("Leave it", "You leave it.", spirits=-4)]),
    ("p_spring_hunt", "south_bank_spring", "Prime Fur, Rising Water", IMG["spring"], "story", "spring",
     "Spring fur is the best of the year, and the beaver are working every pond. But the snow is melting fast in the mountains and the river is rising by the day. Baptiste wants to go. One more week, he admits, would fill the last pack.",
     [ch("One more week of trapping", "A full pack, and a crossing so high that one of the pack horses is swept down and saved by luck.", plews=10, food=60, health=-6, horses=-10, days=40),
      ch("Raise the traps and go now", "You cross the river while it is only dangerous, and hunt your way west.", plews=3, food=42, spirits=-2, days=25)]),
    ("p_pack", "south_bank_spring", "Pressing the Packs", IMG["spring"], "story", "",
     "The plews go into packs for the horses, folded and pressed, about sixty to a pack. Some of yours are poor: the ones you hurried, the summer-thin ones. The company clerk at rendezvous will open a pack or two, not all of them.",
     [ch("Pack honestly, the poor ones on top", "The packs are lighter and honest. Baptiste nods once.", father=2, flags="honest_packs"),
      ch("Hide the poor plews in the middle", "Heavier packs. Baptiste watches you do it and goes to see to the horses.", plews=4, father=-3, flags="cheated_packs")]),

    # ---- Green River Rendezvous --------------------------------------------
    ("p_rendezvous", "green_river", "Rendezvous", IMG["rendezvous"], "story", "",
     "The Green River valley is full of people: trappers come in from every range, hundreds of lodges of Shoshone and others, the fur company's caravan with its bales and kegs, horse races, gambling, drinking, and news a year old. And this year, something no one here has seen before: two missionary wives from the East, in bonnets.",
     [ch("Go straight to the company's tent", "The clerk opens two of your packs and grades every plew. Beaver is down again this year, he says. It is always down this year.", father=1),
      ch("Watch the missionary women", "The whole camp goes quiet when they walk by. Mrs. Whitman smiles at you, and you forget your own name.", spirits=6, flags="saw_missionaries"),
      ch("Watch the races", "You bet a plew on a Shoshone horse and win three.", plews=2, spirits=4)]),
    ("p_friday", "green_river", "A Boy With an English Name", IMG["rendezvous"], "story", "",
     "Among the company men's camp there is an Arapaho boy about your age who speaks English better than you do. Tom Fitzpatrick found him lost on the Cimarron five years ago, the men say, and calls him Friday, and sent him to school in St. Louis. He asks where you trapped. When you say the river with the powder, he goes quiet. 'That is my people's country,' he says.",
     [ch("Tell him about the family at the beaver meadow", "He listens to every word. 'One day I will go back,' he says. You believe him.", arapaho=2, flags="met_friday_boy"),
      ch("Race him to the river", "He wins, easily, and laughs about it all afternoon.", spirits=4, flags="met_friday_boy")]),
    ("p_coda_father", "green_river", "The Price of Beaver", IMG["father"], "story", "father_lived",
     "On the last night your father sits with his pipe and the company's prices. 'Next year it will be worse,' he says. 'Silk hats, in Paris.' He looks east, toward the river where you buried the powder. 'But that valley. I would like to see that valley again.'",
     [ch("Say you want to go back too", "He laughs, and for once doesn't say you are too young.", father=2),
      ch("Ask him what comes after beaver", "'Trade,' he says. 'Horses. Robes. People.' He knocks out his pipe. 'Always people.'", father=1)]),
    ("p_coda_alone", "green_river", "The Price of Beaver", IMG["rendezvous"], "story", "father_died",
     "On the last night Baptiste sits with you and the company's prices. 'Your father would have argued,' he says. 'He always argued.' He looks east, toward the river where you buried the powder and your father. 'You will go back there,' he says. It is not a question.",
     [ch("Say that you will", "Baptiste nods. 'I'll show you the passes,' he says. 'Once.'"),
      ch("Say nothing", "Baptiste puts his hand on your shoulder and leaves it there.")]),

    # ---- Trail events (between stops) --------------------------------------
    ("t_elk", "", "Elk in the Aspens", IMG["trail"], "trail", "!winter",
     "A herd of elk in the yellow aspens above the trail, bulls bugling. Your father hands you the rifle.",
     [ch("Take the shot", "A clean shot, your first elk. You will tell this one for the rest of your life.", food=12, ammo=-2, spirits=4),
      ch("Let them pass", "You keep the powder, and the memory.")]),
    ("t_lame_horse", "", "A Lame Horse", IMG["trail"], "trail", "",
     "One of the pack horses comes up lame: a stone bruise, maybe worse.",
     [ch("Stop a day and rest it", "A day lost, a horse saved.", horses=5, days=1),
      ch("Shift its load and push on", "It limps the whole way and is no good for a week.", horses=-10)]),
    ("t_cold_rain", "", "Cold Rain", IMG["trail"], "trail", "!winter",
     "Rain turns to sleet in the afternoon. Everything you own is wet.",
     [ch("Make camp early and build a big fire", "A day lost, and everyone dry.", food=-1, days=1),
      ch("Keep moving", "You make the miles and lose the feeling in your hands.", health=-6)]),
    ("t_smoke", "", "Smoke on the Ridge", IMG["trail"], "trail", "!spring",
     "Smoke rises from the ridge ahead: a small camp. Ute, Baptiste thinks, a hunting party.",
     [ch("Ride in openly and say who you are", "They share their meat and their news, and look your traps over with professional interest.", food=6, ute=3),
      ch("Go around them", "A day out of your way, and they saw you anyway.", days=1, ute=-1)]),
    ("t_high_water", "", "Crossing High Water", IMG["spring"], "trail", "spring",
     "The creek you crossed on rocks in the fall is a brown torrent.",
     [ch("Swim the horses across", "Everyone makes it. One pack is soaked through.", horses=-12, health=-4),
      ch("Wait for the morning, when it's lower", "Snowmelt runs lowest at dawn. You cross wet to the waist and dry by noon.", days=1)]),
    ("t_buffalo", "", "Buffalo on the Plains", IMG["trail"], "trail", "spring",
     "Out on the plains on the way west, the buffalo are moving north: thousands, as far as you can see.",
     [ch("Run one for meat", "Baptiste shows you where to aim. Meat for the whole trip.", food=25, ammo=-3, spirits=4),
      ch("Let them pass", "It takes them half a day.")]),
]

TRADES = [
    # locationId, label, food, ammo, med, plews, horses, spirits, health, rA, rB, rC, result
    ("green_river", "Powder and lead for next season (+20 powder, -4 plews)", 0, 20, 0, -4, 0, 0, 0, 0, 0, 0, "The clerk weighs out the powder like it was gold."),
    ("green_river", "Coffee, sugar and flour (+12 meat, -3 plews)", 12, 0, 0, -3, 0, 2, 0, 0, 0, 0, "Coffee! Real coffee, the first since September."),
    ("green_river", "A new blanket capote (+8 health, -3 plews)", 0, 0, 0, -3, 0, 2, 8, 0, 0, 0, "White wool with blue stripes. You feel rich."),
    ("green_river", "Remedies from the company's chest (+1 remedies, -2 plews)", 0, 0, 1, -2, 0, 0, 0, 0, 0, 0, "Calomel, laudanum and a lecture."),
    ("green_river", "A horse, from a Shoshone trader (+15 horses, -5 plews)", 0, 0, 0, -5, 15, 0, 0, 0, 0, 0, "A good horse, paint, and a hard bargain."),
]


def write_csv(path, header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    for r in rows:
        w.writerow(r)
    open(path, "w", encoding="utf-8", newline="").write(buf.getvalue())


def main():
    os.makedirs(os.path.join(OUT, "events"), exist_ok=True)
    write_csv(os.path.join(OUT, "locations.csv"),
              ["id", "name", "summary", "milesFromStart", "hasTradingPost", "image", "mapX", "mapY"],
              [[i, n, s, m, "true" if p else "false", img, x, y] for i, n, s, m, p, img, x, y in LOCATIONS])
    cols = ["label", "food", "ammo", "med", "trade", "horse", "morale", "health",
            "rep_janis", "rep_friday", "rep_mason", "setFlag", "result", "days"]
    header = ["id", "locationId", "title", "bodyFile", "image", "kind", "requiresFlag"]
    for k in range(1, 4):
        header += [f"c{k}_{c}" for c in cols]
    rows = []
    for eid, loc, title, img, kind, req, body, choices in EVENTS:
        assert 1 <= len(choices) <= 3, eid
        open(os.path.join(OUT, "events", eid + ".txt"), "w", encoding="utf-8").write(body + "\n")
        row = [eid, loc, title, f"events/{eid}.txt", img, kind, req]
        for c in choices:
            row += c
        row += [""] * (len(header) - len(row))
        rows.append(row)
    write_csv(os.path.join(OUT, "events.csv"), header, rows)
    write_csv(os.path.join(OUT, "trades.csv"),
              ["locationId", "label", "foodDelta", "ammoDelta", "medicineDelta", "tradeDelta", "horseDelta",
               "moraleDelta", "healthDelta", "repJanisDelta", "repFridayDelta", "repMasonDelta", "resultText"],
              TRADES)
    lines = ["# Generated by tools/chapters/prologue.py - edit that file, not this one."]
    for k, v in CHAPTER.items():
        v = str(v)
        assert "\n" not in v, k
        lines.append(f"{k} = {v}")
    open(os.path.join(OUT, "chapter.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print(f"wrote {OUT}: {len(LOCATIONS)} stops, {len(EVENTS)} events, {len(TRADES)} trades")


if __name__ == "__main__":
    main()
