"""Gym journey: Hoenn gym leaders, a rival, the Elite Four and the Champion.

Pure logic (no Anki imports) so it can be unit tested. The game side lives in
``__init__.py``: it turns the current team member into the enemy Pokemon and
calls ``advance`` / ``lose`` as the fight goes on.

A fight is a trainer with a team. Win every battle in the team and you earn the
stage's badge (or the next rival win) and the next stage unlocks.
"""
import json
import os
import random

try:
    from . import journey_cast
except ImportError:  # run as a plain module
    import journey_cast

STARTER_LINES = {
    "grass": ("treecko", "grovyle", "sceptile"),
    "fire": ("torchic", "combusken", "blaziken"),
    "water": ("mudkip", "marshtomp", "swampert"),
}

# The rival picks the starter that beats yours (grass > water > fire > grass).
_COUNTER = {"grass": "fire", "fire": "water", "water": "grass"}


def rival_line_for(player_types):
    """Return the starter line key the rival uses against ``player_types``."""
    for t in player_types or []:
        key = str(t).lower()
        if key in _COUNTER:
            return _COUNTER[key]
    return "water"


def _s(idx, level):
    """A rival team slot that follows the rival's starter line."""
    return ("@starter", idx, level)


PROLOGUE = (
    "<b>Chapter 0: The Deck of Destiny</b><br><br>"
    "Professor Birch's lab. It smells like old coffee and panic.<br><br>"
    "Prof. Birch: \"Ah, there you are! Quick, quick! The Pokemon League is in a few weeks "
    "and every trainer in Hoenn is training. The brilliant ones study. The foolish ones... also study, "
    "but less. The strange thing about this region is that Pokemon here only respond to "
    "<i>correct answers</i>. Don't ask me why. I wrote a paper on it, and it was rejected for being "
    "'too weird even for science'.\"<br><br>"
    "He pushes a stack of flashcards into your arms.<br><br>"
    "Prof. Birch: \"Win eight Gym Badges, beat the Elite Four, become Champion. Easy! "
    "I did it once. Okay, I did it zero times. But I believe in you! Also, watch out for Kai. "
    "He's been telling everyone he's 'basically already the Champion'.\""
)

STAGES = [
    dict(id="rival1", kind="rival", name="Kai", title="Rival", badge=None,
         team=[_s(0, 7), ("poochyena", 5)],
         intro=("Kai leaps out of a bush like he rehearsed it. There is a leaf on his head.<br><br>"
                "Kai: \"HA! I knew you'd come this way! I've been hiding here since breakfast.\"<br><br>"
                "He spins a Poke Ball on one finger, drops it, picks it up, and pretends that was the plan.<br><br>"
                "Kai: \"I chose the starter that beats yours. That's called strategy. "
                "I wrote it down. It says 'win'. Ready?\""),
         last="Kai: Plan B! I have a plan B!",
         win=("Kai stares at his fainted Pokemon in disbelief.<br><br>"
              "Kai: \"That... that wasn't in the plan. The plan said 'win'!\"<br><br>"
              "Kai: \"Fine! You got lucky! Just wait: I'm going to beat every Gym Leader before you do, "
              "and I'll mention it constantly!\""),
         lose=("Kai: \"Ha! Ha ha! I mean... of course I won. I'm Kai.\"<br><br>"
               "Kai: \"Go study something. I'll be here, hiding in a different bush.\""),
         teaser="Kai scribbles in a notebook as he runs off. You think you saw the words \"Rustboro Gym\" and \"sandwiches\"."),

    dict(id="roxanne", kind="gym", name="Roxanne", title="Rustboro Gym Leader", badge="Stone Badge",
         team=[("geodude", 12), ("nosepass", 15)],
         intro=("Roxanne's gym is basically a classroom. There are desks. There is a chalkboard. "
                "Someone has drawn a very detailed diagram of a rock.<br><br>"
                "Roxanne: \"Welcome! I became a Gym Leader so I could apply what I learned at school. "
                "I have notes on everything. I have notes on my notes.\"<br><br>"
                "She adjusts her glasses and slides a Poke Ball across the desk like a pop quiz.<br><br>"
                "Roxanne: \"Today's exam: can you hit what I'm teaching? Pencils down. Pokemon up.\""),
         last="Roxanne: Final question!",
         win=("Roxanne closes her notebook and, for once, has nothing to add.<br><br>"
              "Roxanne: \"Remarkable. I'm going to give you full marks. Here: the Stone Badge.\"<br><br>"
              "Roxanne: \"I'm writing a footnote about you. A long footnote.\""),
         lose=("Roxanne: \"I'm afraid that's a fail. But don't worry, there's always a retake.\"<br><br>"
               "Roxanne: \"Review your flashcards and come back. I'll prepare a nicer chalkboard diagram.\""),
         teaser="A note slides under the door as you leave: \"Kai came through earlier. He asked if Nosepass was 'a rock or a vibe'. Be careful. - R.\""),

    dict(id="brawly", kind="gym", name="Brawly", title="Dewford Gym Leader", badge="Knuckle Badge",
         team=[("machop", 16), ("makuhita", 19)],
         intro=("Dewford is a tiny island, and Brawly's gym is a dark cave with waves crashing outside.<br><br>"
                "Brawly: \"Duuude! You made it across the sea! Did you see the sunrise? I didn't. I was asleep. "
                "I sleep a lot between waves.\"<br><br>"
                "He cracks his knuckles, loudly, and then looks mildly surprised at the sound.<br><br>"
                "Brawly: \"Okay, let's ride the biggest wave of all! Show me your best answers!\""),
         last="Brawly: Surf's up, dude!",
         win=("Brawly flops onto the sand, arms spread wide, grinning.<br><br>"
              "Brawly: \"Whoa! Wipeout! That was gnarly! Here, the Knuckle Badge. You earned it.\"<br><br>"
              "Brawly: \"I'd high-five you, but I'm just going to lie here now.\""),
         lose=("Brawly: \"Wiped out, bro! Even the best surfers eat sand sometimes.\"<br><br>"
               "Brawly: \"Paddle back out and give it another go.\""),
         teaser="Brawly: \"Oh yeah! A guy named Kai was here asking for 'a shortcut to Mauville'. I told him there's one. It's called swimming. He's still out there.\""),

    dict(id="wattson", kind="gym", name="Wattson", title="Mauville Gym Leader", badge="Dynamo Badge",
         team=[("voltorb", 20), ("electrike", 20), ("magneton", 22), ("manectric", 24)],
         intro=("Mauville Gym is one giant maze of electric doors. You get zapped twice before you even "
                "reach the leader.<br><br>"
                "Wattson: \"WAHAHAHAH! Did you enjoy the greeting? Wahahah! I built it myself!\"<br><br>"
                "He wiggles his eyebrows at you in a way that is definitely not electric.<br><br>"
                "Wattson: \"My jokes are shocking, my Pokemon are shocking, and my electricity bill is "
                "<i>extremely</i> shocking! Wahaha! Let's battle!\""),
         last="Wattson: Wahahah, full power!",
         win=("Wattson's hair is somehow even more static than before.<br><br>"
              "Wattson: \"Wahahah! A shocking performance! You've earned the Dynamo Badge!\"<br><br>"
              "Wattson: \"And since I'm so impressed, I'll tell you a secret: that's not a real doorbell. "
              "Never press it.\""),
         lose=("Wattson: \"Wahahah! Not quite enough voltage! Come back and recharge!\"<br><br>"
               "Wattson: \"And watch the floor on the way out. It bites. Wahaha!\""),
         teaser="As you leave, a strange figure in the distance is whispering to a Pokemon: \"Next time, I won't lose.\" He runs when he sees you. It looked like Kai... wearing sunglasses."),

    dict(id="rival2", kind="rival", name="Mira", title="Rival", badge=None,
         team=[("roselia", 21), ("delcatty", 23), ("swellow", 24)],
         intro=("A spotlight clicks on from nowhere. A stage has appeared in the middle of the road.<br><br>"
                "Mira: \"Ahh, my audience arrives!\" She bows to nobody in particular.<br><br>"
                "Mira: \"I'm Mira, Pokemon Coordinator, future Champion, current owner of three fan clubs "
                "(all three are my cousins). I've heard you've been beating Gym Leaders.\"<br><br>"
                "She tosses her hair back dramatically, and a petal lands on your shoe.<br><br>"
                "Mira: \"Battles aren't just about winning. They're about <i>style</i>. Let's see if you "
                "have any. Judges, please be kind!\""),
         last="Mira: Now, my grand finale!",
         win=("Mira freezes mid-pose, then collapses onto a convenient chair that definitely was not there before.<br><br>"
              "Mira: \"My performance! My hair! My dignity!\" Then, quietly, she smiles.<br><br>"
              "Mira: \"...That was a spectacular battle. Okay. I respect you. I will mention it in my diary. Several times.\""),
         lose=("Mira: \"And scene!\" She takes a bow while you stand there, defeated.<br><br>"
               "Mira: \"Don't be sad, darling. Every great trainer has a bad rehearsal. Try again!\""),
         teaser="Mira: \"Oh, and one more thing, darling. Someone in a hoodie has been following us both. Smells like instant noodles. Be careful.\""),

    dict(id="flannery", kind="gym", name="Flannery", title="Lavaridge Gym Leader", badge="Heat Badge",
         team=[("numel", 26), ("slugma", 26), ("camerupt", 28), ("torkoal", 29)],
         intro=("You climb a volcano to reach Lavaridge Gym. It is a hot spring town and also a gym, which is "
                "confusing, but nobody complains.<br><br>"
                "Flannery: \"Oh! A challenger! Okay, okay, let me put on my serious voice...\"<br><br>"
                "She clears her throat, takes a deep breath, and says very seriously:<br><br>"
                "Flannery: \"I am a Gym Leader. I have fire. Please respect me.\" Then she giggles.<br><br>"
                "Flannery: \"Sorry! I'm still new! My grandpa trained me, so I'll show you what he taught me. "
                "It mostly involved yelling. Let's go!\""),
         last="Flannery: I'm not scared!",
         win=("Flannery fans herself with a hand as the room cools down.<br><br>"
              "Flannery: \"Wow! That was <i>hot</i>! I mean it! I'm sweating through my gym uniform!\"<br><br>"
              "Flannery: \"The Heat Badge is yours! Grandpa's going to be so jealous.\""),
         lose=("Flannery: \"Oh no, I won?! Wait, that's good, right? That's good.\"<br><br>"
               "Flannery: \"Please come back and try again! I'll try to be scarier next time!\""),
         teaser="Flannery: \"Oh, a boy with a notebook asked if lava counts as 'hot soup'. I said yes. I hope that was okay.\""),

    dict(id="norman", kind="gym", name="Norman", title="Petalburg Gym Leader", badge="Balance Badge",
         team=[("slaking", 28), ("vigoroth", 30), ("slaking", 31)],
         intro=("Petalburg Gym. Your hometown. Everyone you've ever met is lining the walls, cheering.<br><br>"
                "Your mom is holding a banner. It says \"GO KID!\" in glitter. You pretend not to see it.<br><br>"
                "Norman: \"So. You've come all this way. I've been waiting for this.\"<br><br>"
                "He takes a long breath.<br><br>"
                "Norman: \"I'm the Gym Leader. You're the challenger. I've also been your parent for eleven years. "
                "That makes this awkward. For both of us.\"<br><br>"
                "Norman: \"No holding back, kid. Show me everything you've learned.\""),
         last="Norman: Give it your all!",
         win=("Norman is silent for a long moment. Your mom is crying into the glitter banner.<br><br>"
              "Norman: \"...You've grown up so much.\" He clears his throat. \"I mean, <i>well battled</i>. "
              "Here. The Balance Badge.\"<br><br>"
              "Norman: \"I'm very proud of you. And also I need to go sit down.\""),
         lose=("Norman: \"Hm. Not yet. But I can see how hard you've been working.\"<br><br>"
               "Norman: \"Come back when you're ready. Dinner's at six, by the way. You're still grounded.\""),
         teaser="Norman: \"Oh, and a boy came by before you. He claimed he was 'about to win the League' and asked if he could borrow money for a sandwich. I gave him a sandwich.\""),

    dict(id="winona", kind="gym", name="Winona", title="Fortree Gym Leader", badge="Feather Badge",
         team=[("swablu", 29), ("tropius", 29), ("pelipper", 30), ("skarmory", 31), ("altaria", 33)],
         intro=("Fortree City is built in the treetops. You cross six rope bridges. One of them squeaks the whole way. "
                "You do not look down.<br><br>"
                "Winona: \"Welcome to the clouds. I'm Winona. I've spent my life with bird Pokemon, "
                "and I've picked up a few of their habits.\"<br><br>"
                "She tilts her head very quickly, exactly like a bird.<br><br>"
                "Winona: \"...Sorry. Habit. Anyway! The air is thin up here, so don't waste your breath. "
                "Spread your wings and show me what you've got!\""),
         last="Winona: Take flight!",
         win=("Winona tilts her head, ruffles an imaginary feather, then nods.<br><br>"
              "Winona: \"You flew higher than I expected. The Feather Badge is yours. Wear it proudly.\"<br><br>"
              "Winona: \"Also, please take the elevator down. The bridge is... squeaky for a reason.\""),
         lose=("Winona: \"Grounded! Spread your wings and try again.\"<br><br>"
               "Winona: \"And if you're scared of heights, close your eyes on the way down. It doesn't help, but it's tradition.\""),
         teaser="A familiar notebook is stuck to the tree outside. A page reads: \"Dax is at the bridge. Do NOT make eye contact. He's... serious.\" Underneath, in different handwriting: \"Too late. - K.\""),

    dict(id="rival3", kind="rival", name="Dax", title="Rival", badge=None,
         team=[("flygon", 35), ("manectric", 33), ("crobat", 34), ("aggron", 35)],
         intro=("A long bridge. A thick fog. At the other end stands a figure with his arms folded, "
                "wearing a hoodie, and absolutely nobody has seen him blink.<br><br>"
                "Dax: \"...You're late.\"<br><br>"
                "Dax: \"Kai brags. Mira performs. I train. Every morning at four, while you were asleep, "
                "I trained until my Pokemon could barely stand. Then I trained again.\"<br><br>"
                "He lowers his hood. He is, somehow, holding instant noodles.<br><br>"
                "Dax: \"They're for energy. Don't judge. The League is mine. "
                "Show me you deserve it, or turn around now.\""),
         last="Dax: This ends here.",
         win=("Dax says nothing. His Pokemon are exhausted. So is he. The noodles are cold.<br><br>"
              "Dax: \"...I lost.\" He stares at his hands for a long time.<br><br>"
              "Dax: \"You earned it. Go to the League. Don't you dare lose. And... tell Kai he was right. "
              "You do have a plan. It says 'win'.\""),
         lose=("Dax: \"Not good enough. Not even close.\" He sips his noodles.<br><br>"
               "Dax: \"Come back when you've trained until you can't stand. Then train some more.\""),
         teaser="Dax, as you walk past: \"Hey. One more thing. The Mossdeep gym leaders... they talk in sync. Don't let it get in your head.\""),

    dict(id="tateliza", kind="gym", name="Tate & Liza", title="Mossdeep Gym Leaders", badge="Mind Badge",
         team=[("claydol", 41), ("xatu", 41)],
         intro=("Mossdeep Space Center. A rocket launches in the background. Nobody reacts.<br><br>"
                "Tate: \"We've been expecting you.\"<br>Liza: \"We've been expecting you.\"<br>"
                "Tate: \"Stop copying me.\"<br>Liza: \"Stop copying me.\"<br><br>"
                "Together: \"We are twins, which means we share one mind. Sometimes it's a very <i>crowded</i> mind.\"<br><br>"
                "Tate: \"We've never lost a battle.\"<br>Liza: \"We've never <i>won</i> a conversation.\"<br><br>"
                "Together: \"Let's battle! Please say something clever. We're running out of material!\""),
         last="Tate & Liza: Together!",
         win=("Tate: \"We lost.\"<br>Liza: \"We lost.\"<br>Tate: \"I hate when we agree.\"<br>Liza: \"I hate it more.\"<br><br>"
              "Together: \"Okay. Fine. The Mind Badge is yours. Our minds are blown.\""),
         lose=("Tate: \"Better luck next time.\"<br>Liza: \"Better luck next time.\"<br><br>"
               "Together: \"Fufufu! Please think harder. We believe in you, in stereo.\""),
         teaser="Tate: \"The next Gym Leader is Juan. He is very polite.\" Liza: \"He is VERY polite.\" Together: \"Please don't ask him to repeat anything. It takes a while.\""),

    dict(id="juan", kind="gym", name="Juan", title="Sootopolis Gym Leader", badge="Rain Badge",
         team=[("luvdisc", 41), ("whiscash", 41), ("sealeo", 43), ("crawdaunt", 43), ("kingdra", 46)],
         intro=("Sootopolis City is built inside a volcano crater, and Juan's gym is full of water. "
                "A lot of water. You get wet before you've even said hello.<br><br>"
                "Juan: \"Welcome. Please, forgive the dampness. The gym is... mostly pond.\"<br><br>"
                "Juan: \"I am Juan. I train water Pokemon, perform magic tricks, and I am deeply "
                "interested in how rain works.\"<br><br>"
                "He pulls a flower out of nowhere. It is soaking wet. He hands it to you anyway.<br><br>"
                "Juan: \"Prove to me that you are a trainer worthy of the Rain Badge. And please, "
                "do take the flower. It is yours.\""),
         last="Juan: Behold my finale!",
         win=("Juan is silent. A single tear, or possibly a raindrop, rolls down his cheek.<br><br>"
              "Juan: \"You are a true trainer. A beautiful performance. The Rain Badge is yours.\"<br><br>"
              "Juan: \"I will now disappear in a puff of smoke.\" He does not. He is still standing there, damp."),
         lose=("Juan: \"I am sorry. It was not your day. But I have faith.\"<br><br>"
               "Juan: \"Practise and return. And please, take another flower. I have thousands.\""),
         teaser="Juan: \"You now have eight badges. The Pokemon League awaits at Ever Grande. They say the Elite Four... have a lot to say.\""),

    dict(id="sidney", kind="elite", name="Sidney", title="Elite Four", badge=None,
         team=[("mightyena", 46), ("shiftry", 48), ("cacturne", 46), ("crawdaunt", 48), ("absol", 49)],
         intro=("The Pokemon League. Finally. You walk up a very long staircase and a man in sunglasses, a leather "
                "jacket, and an unreasonable amount of chains waits at the top.<br><br>"
                "Sidney: \"Yo, kid. Welcome to the big leagues.\"<br><br>"
                "He lowers his shades. He is, somehow, wearing a second pair underneath.<br><br>"
                "Sidney: \"I'm Sidney. I'm the coolest Elite Four member. Don't tell the others. They're very sensitive.\"<br><br>"
                "Sidney: \"Let's make this fun. I haven't lost since... actually I lose all the time. "
                "I just don't mention it.\""),
         last="Sidney: Whoa, you're good!",
         win=("Sidney slowly removes both pairs of sunglasses, revealing eyes that are mostly confused.<br><br>"
              "Sidney: \"That... that was actually really cool. Okay. You may pass.\"<br><br>"
              "Sidney: \"I'm going to tell everyone you cheated. Nobody will believe me. Go on.\""),
         lose=("Sidney: \"Ha! Not bad. But not good enough either.\"<br><br>"
               "Sidney: \"Come back when you've trained. I'll be here. Wearing sunglasses. Indoors. Obviously.\""),
         teaser="Sidney: \"Next up is Phoebe. She's... spiritual. Don't make any ghost puns. She's heard them all.\""),

    dict(id="phoebe", kind="elite", name="Phoebe", title="Elite Four", badge=None,
         team=[("dusclops", 48), ("banette", 49), ("sableye", 50), ("banette", 49), ("dusclops", 51)],
         intro=("The room is cold. A candle flickers. A voice whispers from nowhere.<br><br>"
                "Phoebe: \"I trained under the mountains for years. I speak with spirits. Do you feel it?\"<br><br>"
                "You do not feel it. You feel a draft.<br><br>"
                "Phoebe: \"The spirits say you're hungry. And that you owe somebody a text.\"<br><br>"
                "She is, annoyingly, right on both counts.<br><br>"
                "Phoebe: \"Let's see if the spirits are on your side. They're usually on mine. They're loyal.\""),
         last="Phoebe: The spirits whisper...",
         win=("Phoebe stares at the ceiling, then at you.<br><br>"
              "Phoebe: \"The spirits are... shocked. They've never lost before. Neither have I.\"<br><br>"
              "Phoebe: \"Go on ahead. And answer that text. They won't stop bringing it up.\""),
         lose=("Phoebe: \"The spirits say you aren't ready.\" A candle blows out on its own.<br><br>"
               "Phoebe: \"They also say you should drink some water. Take that as you will.\""),
         teaser="Phoebe: \"Glacia is next. She's cold. Not in personality. Just... temperature. Bring a jacket.\""),

    dict(id="glacia", kind="elite", name="Glacia", title="Elite Four", badge=None,
         team=[("sealeo", 50), ("glalie", 50), ("sealeo", 52), ("glalie", 52), ("walrein", 53)],
         intro=("A blast of icy wind hits you in the face. It is somehow even colder inside than outside.<br><br>"
                "Glacia: \"At last. A challenger who isn't terrified. I'm impressed. Mildly.\"<br><br>"
                "She does not blink. You are not sure she can.<br><br>"
                "Glacia: \"I've travelled the world looking for a worthy challenger. I found a lot of "
                "people who talked a lot. I found fewer who could fight.\"<br><br>"
                "Glacia: \"Show me you're the exception. Or at least try to look cool while losing.\""),
         last="Glacia: Chill out!",
         win=("Glacia, to your surprise, smiles. It makes the room slightly warmer.<br><br>"
              "Glacia: \"You're the real thing. Go on. Drake is waiting. Be warned: he's... dramatic.\"<br><br>"
              "Glacia: \"Also, keep your jacket. It's a gift.\""),
         lose=("Glacia: \"Frozen out. Try again when you've warmed up.\"<br><br>"
               "Glacia: \"And take a cup of cocoa on the way out. It's the only warm thing here.\""),
         teaser="Glacia: \"Drake will test you. He's a dragon master, and he does not believe in small talk. Or in gravity.\""),

    dict(id="drake", kind="elite", name="Drake", title="Elite Four", badge=None,
         team=[("shelgon", 52), ("altaria", 54), ("flygon", 53), ("flygon", 53), ("salamence", 55)],
         intro=("A massive dragon-shaped hall. A very old sailor stands in the middle, arms crossed, looking at you "
                "like a disappointed ship captain.<br><br>"
                "Drake: \"I'm Drake. I've sailed the seas, tamed the dragons, and lost a bet to a Magikarp. "
                "I don't talk about the last one.\"<br><br>"
                "Drake: \"Dragons are not easy to handle. They require respect, discipline, and a lot of snacks.\"<br><br>"
                "He takes out a snack. He eats it. He offers none.<br><br>"
                "Drake: \"Show me your resolve! Or at least show me you've practised!\""),
         last="Drake: By the dragons!",
         win=("Drake sits down on a very large anchor and wipes a tear from his eye.<br><br>"
              "Drake: \"Superb. Truly superb. You've earned the right to face the Champion.\"<br><br>"
              "Drake: \"I'd tell you more, but the snack ran out. Go. Win. For all the sailors.\""),
         lose=("Drake: \"Dragons demand more. Come back stronger, lad.\"<br><br>"
               "Drake: \"And bring snacks next time. I'm hungry.\""),
         teaser="Drake: \"The Champion is Wallace. He's elegant. He's also, somehow, always dripping wet. Do not ask why.\""),

    dict(id="champion", kind="champion", name="Wallace", title="Hoenn Champion", badge="Champion",
         team=[("wailord", 57), ("tentacruel", 55), ("ludicolo", 56), ("whiscash", 56), ("gyarados", 56), ("milotic", 58)],
         intro=("The Champion's Room. A grand hall with a stage and a single spotlight. At the centre, "
                "Wallace stands elegantly, as water drips softly from his sleeve.<br><br>"
                "Wallace: \"Welcome, challenger. I've been watching your journey. Kai's bravado, Mira's flair, "
                "Dax's grit... and you, through all of it.\"<br><br>"
                "He sweeps an arm dramatically, accidentally spraying water on a nearby plant.<br><br>"
                "Wallace: \"I am Wallace, Champion of Hoenn. I fight with beauty. I fight with grace. "
                "I also fight with a very expensive hairdo.\"<br><br>"
                "Wallace: \"Show me the beauty of your battle. Show me everything you've learned. "
                "And please, mind the water on the floor. It's not a trap. Probably.\""),
         last="Wallace: Behold, beauty!",
         win=("Wallace is silent. The spotlight flickers. Then, slowly, he applauds.<br><br>"
              "Wallace: \"Magnificent... Truly magnificent. You are the new Champion of Hoenn.\"<br><br>"
              "Kai bursts through the doors, Mira follows with a bouquet, and Dax slowly claps from the back.<br><br>"
              "Kai: \"I KNEW you'd do it! I told everyone! I had a plan!\"<br>"
              "Mira: \"Darling, you were <i>wonderful</i>.\"<br>"
              "Dax: \"...Not bad.\"<br><br>"
              "<b>You are the Champion of Hoenn!</b> Every flashcard you answered, every tough fight, "
              "led you here. Congratulations, trainer."),
         lose=("Wallace: \"A beautiful try. Truly. But not yet.\"<br><br>"
               "Wallace: \"Come back. I'll be here, standing in a puddle. Challenge me again!\""),
         teaser=""),
]

# Ankimon achievement numbers for the journey badges (see addon_files/badges.json
# and user_files/sprites/badges/<n>.png).
BADGE_IDS = {
    "Stone Badge": 101, "Knuckle Badge": 102, "Dynamo Badge": 103, "Heat Badge": 104,
    "Balance Badge": 105, "Feather Badge": 106, "Mind Badge": 107, "Rain Badge": 108,
    "Champion": 109,
}


# Story arcs for the endless tours. tour 1 (the second time through) uses ARCS[0],
# tour 2 uses ARCS[1], and so on; after the last arc they repeat, with the tour
# number still climbing. "lines" maps a stage id (or a stage kind) to a line spoken
# at the start of that fight; a stage id wins over its kind.
ARCS = [
    dict(title="The Great Forgetting",
         premise=("A strange silver fog rolls over Hoenn overnight. Pokemon everywhere forget their moves, "
                  "trainers forget their own names, and Prof. Birch forgets where he left his glasses (they were on his head).<br><br>"
                  "Prof. Birch: \"Good news! The fog only lifts for correct answers. Bad news: that means it's up to you. "
                  "Everyone you know will test you to find out if the fog got to you.\""),
         lines={
             "rival": "{name}: \"Do I know you? The fog took my last three memories. One was my own name. It's {name}, apparently.\"",
             "gym": "\"Quiet in here, isn't it? The fog is thick. Prove you remember how to battle!\"",
             "elite": "\"The fog hits hard at the top. If you can still battle through this, you're the real deal.\"",
             "champion": "Wallace: \"I've forgotten my own signature pose. Please, battle well and remind me what beauty looks like.\"",
         }),
    dict(title="{r1}'s Comeback Tour",
         premise=("{r1} has gone on a world tour. Nobody asked for it. He has posters, a theme song and a single fan (his mum).<br><br>"
                  "{r1}: \"I'm back, and I've written a book called 'How To Beat Someone Who Keeps Beating Me'. "
                  "It has one chapter and it's just the word 'practice'. Let's go!\""),
         lines={
             "rival": "{name}: \"Did you hear? There's a Comeback Tour. I'm either performing in it or selling mugs. I forgot which.\"",
             "gym": "\"{r1} came by with a poster and asked me to 'say nice things'. I refused. He's still on the doorstep.\"",
             "elite": "\"{r1} tried to sell me merchandise. I took a mug. Don't tell him it's already cracked.\"",
             "champion": "Wallace: \"I'm told there's a theme song. I've heard it four times. I'm humming it. Help.\"",
         }),
    dict(title="The Mirror Cup",
         premise=("Hoenn is hosting its first Mirror Cup: a tournament where every trainer fights in costume, "
                  "and the audience votes on style. Prof. Birch is a judge. He has brought a clipboard and snacks.<br><br>"
                  "{r2}: \"Style counts for sixty percent. Flashcards count for the rest. Don't look so shocked, "
                  "I wrote the rules.\""),
         lines={
             "rival": "{name}: \"It's the Mirror Cup, so I came in costume as myself. Nobody can tell the difference. That's the whole costume.\"",
             "gym": "\"I'm in costume as a Gym Leader. Wait, I always look like this. Never mind, battle!\"",
             "elite": "\"The Elite Four are the final judges. Impress us, and mind the sparkles on the floor.\"",
             "champion": "Wallace: \"The Cup's final! I wore my third-best hairdo for this. Show me a battle worth the outfit.\"",
         }),
    dict(title="What {r3} Remembers",
         premise=("{r3} finally tells you why he trains at four in the morning. There was a little sibling who "
                  "always said 'one day you'll be the Champion', and who is now watching every League match from home.<br><br>"
                  "{r3}: \"I'm not doing this for the title. I'm doing it so someone can say 'that's my brother' "
                  "and mean it. ...Don't make it weird. Fight me.\""),
         lines={
             "rival": "{name}: \"Did you hear {r3}'s story? I cried for an hour. Then I trained for two. Don't tell anyone about the first part.\"",
             "gym": "\"I heard about {r3}'s story. It's inspiring. It does not mean I'll go easy on you, though.\"",
             "elite": "\"Everyone has a reason to be here. Show me yours before you pass.\"",
             "champion": "Wallace: \"I've watched every journey. Some trainers fight for glory. The best fight for someone. Who do you fight for?\"",
         }),
    dict(title="The Sleeper Under Sootopolis",
         premise=("The ground in Sootopolis is humming. Juan says something ancient is waking, and that it only trusts "
                  "trainers who keep their word. Rumour says the whole League has been secretly preparing for this for years.<br><br>"
                  "Prof. Birch: \"I can't tell you what's down there. Partly because it's classified. "
                  "Mostly because I keep falling asleep in the briefings.\""),
         lines={
             "rival": "{name}: \"The ground hummed this morning and my Pokemon refused to move. I'm told that's ancient energy. I think it's just Tuesday.\"",
             "gym": "\"The ground hums louder each day. Keep your promises, and win this one first.\"",
             "elite": "\"Whatever's under Sootopolis, the League is ready. Are you? Prove it.\"",
             "champion": "Wallace: \"The sea is restless. Fight beautifully tonight; the Sleeper will be watching.\"",
         }),
]


def tour_names(state):
    """The names of this tour's three rivals, for the story text."""
    return {f"r{i}": resolve_stage(state, STAGE_BY_ID[f"rival{i}"])["name"] for i in (1, 2, 3)}


def tour_arc(tour, names=None):
    """The story arc for a tour (tour 0 is the original journey and has none).

    With ``names`` (see ``tour_names``) the rivals' names are filled in.
    """
    if tour <= 0:
        return None
    arc = ARCS[(tour - 1) % len(ARCS)]
    if names is None:
        return arc
    return {"title": arc["title"].format(**names), "premise": arc["premise"].format(**names),
            "lines": {k: v.replace("{name}", "\0").format(**names).replace("\0", "{name}")
                  for k, v in arc["lines"].items()}}


def tour_line(tour, stage, names=None):
    """The arc's line for a stage (by id, else by kind), or '' if there isn't one."""
    arc = tour_arc(tour, names)
    if not arc:
        return ""
    line = arc["lines"].get(stage["id"]) or arc["lines"].get(stage["kind"], "")
    return line.replace("{name}", stage["name"])


STAGE_BY_ID = {s["id"]: s for s in STAGES}

RIVAL_SLOTS = ["rival1", "rival2", "rival3"]
ELITE_SLOTS = ["sidney", "phoebe", "glacia", "drake"]


def _cast_pool(slots):
    """Who can fill these slots: the original characters plus the extra cast."""
    originals = [{"key": f"orig:{sid}"} for sid in slots]
    extra = journey_cast.RIVALS if slots is RIVAL_SLOTS else journey_cast.TRAINERS
    return originals + [{"key": c["key"]} for c in extra]


def cast_tour(state, rng=None):
    """Randomly pick who plays each rival and Elite Four seat this tour."""
    rng = rng or random
    met = state.get("met")
    if not met:  # tour 0: everyone from the original story has been met
        met = [f"orig:{sid}" for sid in RIVAL_SLOTS + ELITE_SLOTS]
    cast, returning = {}, []
    for slots in (RIVAL_SLOTS, ELITE_SLOTS):
        keys = [c["key"] for c in _cast_pool(slots)]
        fresh = [k for k in keys if k not in met]
        # new faces first; once everyone has been met, the longest-absent come back
        if len(fresh) >= len(slots):
            picks = rng.sample(fresh, len(slots))
        else:
            old = [k for k in met if k in keys]          # oldest first
            picks = fresh + old[:len(slots) - len(fresh)]
            rng.shuffle(picks)
        returning += [k for k in picks if k in met]
        cast.update(dict(zip(slots, picks)))
    state["met"] = [k for k in met if k not in cast.values()] + list(cast.values())
    state["cast"] = cast
    state["returning"] = returning
    return cast


def _character(key):
    if key.startswith("orig:"):
        return STAGE_BY_ID[key[5:]]
    for c in journey_cast.RIVALS + journey_cast.TRAINERS:
        if c["key"] == key:
            return c
    raise KeyError(key)


def _species_of(slot):
    return ("@starter", slot[1]) if slot[0] == "@starter" else slot[0]


GENERIC_TEASERS = {
    "gym": ["The gym doors swing shut behind you. Somewhere ahead, a notice board reads: \"Wild Pokemon sighted. Bring snacks.\"",
            "As you leave, the leader calls out: \"Next time bring a bigger team. And a hat. It's windy out.\"",
            "A trainer waves from the corridor: \"Tough road ahead. Eat something first!\""],
    "rival": ["Your rival jogs away muttering about a rematch. Fair enough.",
              "A notebook falls out of their bag. The first page just says \"WIN NEXT TIME\" underlined three times.",
              "They vanish round a corner. A moment later they come back for the umbrella they dropped."],
}


def _cast_names(state):
    cast = state.get("cast") or {}
    return {n: _character(cast[sid])["name"] for n, sid in
            (("Kai", "rival1"), ("Mira", "rival2"), ("Dax", "rival3")) if sid in cast}


def _retell(text, names):
    """Swap the original rivals' names for whoever plays their slot this tour."""
    for old, new in names.items():
        text = text.replace(old, "\0" + new)
    return text.replace("\0", "")


def resolve_stage(state, stage):
    """The stage as played this tour: from tour 1 on, rivals and Elite Four are re-cast."""
    tour = state.get("tour", 0)
    if tour <= 0:
        return stage
    sid = stage["id"]
    if sid not in RIVAL_SLOTS + ELITE_SLOTS:
        if sid == "champion":      # Wallace talks about this tour's rivals
            names = _cast_names(state) if state.get("cast") else {}
            if not names:
                cast_tour(state)
                names = _cast_names(state)
            out = dict(stage)
            for k in ("intro", "win", "lose", "teaser"):
                out[k] = _retell(stage[k], names)
            return out
        if stage["kind"] == "gym":  # gym teasers named the original rivals
            out = dict(stage)
            out["teaser"] = GENERIC_TEASERS["gym"][STAGES.index(stage) % 3]
            return out
        return stage
    cast = state.get("cast") or {}
    if sid not in cast:
        cast_tour(state)
        cast = state["cast"]
    char = _character(cast[sid])
    species = [_species_of(sl) if isinstance(sl, tuple) else sl for sl in char["team"]]
    levels = [sl[-1] for sl in stage["team"]]
    team = []
    for i, lv in enumerate(levels):
        sp = species[i % len(species)]
        team.append(("@starter", sp[1], lv) if isinstance(sp, tuple) else (sp, lv))
    out = dict(stage)
    out.update({k: char[k] for k in ("name", "intro", "last", "win", "lose", "teaser")})
    out["team"] = team
    out["returning"] = cast[sid] in (state.get("returning") or [])
    if cast[sid].startswith("orig:"):  # an original rival in a new slot: drop the cross-references
        for k in ("intro", "win"):
            out[k] = (out[k].replace("Kai brags. Mira performs. I train.", "Some brag. Some perform. I train.")
                      .replace("tell Kai he was right", "tell the others they were right"))
        if char["kind"] == "rival":
            out["teaser"] = GENERIC_TEASERS["rival"][STAGES.index(stage) % 3]
    return out


def stage_for(state, stage_id):
    return resolve_stage(state, STAGE_BY_ID[stage_id])


def stages_for(state):
    return [resolve_stage(state, st) for st in STAGES]


TOUR_BONUS = 5   # every trainer is this many levels stronger each tour
TOUR_SLACK = 3   # and may sit this many levels further above you each tour
MAX_LEVEL = 100


def effective_level(base_level, player_level, stage_index, tour=0):
    """Scale a team level to the player so early fights are fair.

    Never above the trainer's real level. The first fight is an even match
    (same level as you); the gap grows by one per stage so it stays a climb.
    """
    base = int(base_level) + TOUR_BONUS * int(tour)
    cap = int(player_level) + int(stage_index) + TOUR_SLACK * int(tour)
    return max(2, min(base, cap, MAX_LEVEL))


WILD_GAP = (25, 30)  # wild Pokemon to beat or catch between story fights


def default_state():
    return {"stage": 0, "badges": [], "wins": [], "fight": None, "rival_line": None,
            "prologue_seen": False, "wild_needed": 0, "wild_seen": 0, "tour": 0,
            "cast": {}, "met": [], "returning": []}


def load_state(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            state = json.load(fh)
        base = default_state()
        base.update({k: state[k] for k in base if k in state})
        return base
    except (OSError, ValueError):
        return default_state()


def save_state(path, state):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2)


def current_stage(state):
    """The next stage the player has to beat, or None once the League is won."""
    idx = state["stage"]
    return resolve_stage(state, STAGES[idx]) if idx < len(STAGES) else None


def is_complete(state):
    """The journey is endless, so it is never complete."""
    return False


def fight_active(state):
    return state.get("fight") is not None


def start_fight(state, player_level, player_types=()):
    """Begin the current stage. Returns the fight dict (also stored in state)."""
    stage = current_stage(state)
    if stage is None:
        raise ValueError("journey already complete")
    if not state.get("rival_line"):
        state["rival_line"] = rival_line_for(player_types)
    line = STARTER_LINES[state["rival_line"]]
    team = []
    for slot in stage["team"]:
        if slot[0] == "@starter":
            species, base = line[slot[1]], slot[2]
        else:
            species, base = slot
        team.append({"species": species,
                     "level": effective_level(base, player_level, state["stage"], state.get("tour", 0))})
    state["fight"] = {"stage_id": stage["id"], "team": team, "index": 0}
    return state["fight"]


def current_member(state):
    fight = state.get("fight")
    return fight["team"][fight["index"]] if fight else None


def advance(state, rng=None):
    """The current team member fainted. Returns ("next", member) or ("won", stage)."""
    fight = state["fight"]
    fight["index"] += 1
    if fight["index"] < len(fight["team"]):
        return "next", fight["team"][fight["index"]]
    stage = current_stage(state)
    if stage["badge"] and stage["badge"] not in state["badges"]:
        state["badges"].append(stage["badge"])
    state["wins"].append(stage["id"])
    state["stage"] += 1
    cycled = state["stage"] >= len(STAGES)
    if cycled:  # the journey never ends: a harder tour begins
        state["stage"] = 0
        state["tour"] = state.get("tour", 0) + 1
        cast_tour(state, rng)
    state["fight"] = None
    # Wild Pokemon come between story fights, a random number each time.
    state["wild_needed"] = (rng or random).randint(WILD_GAP[0], WILD_GAP[1])
    state["wild_seen"] = 0
    return ("cycle" if cycled else "won"), stage


def lose(state):
    """The player's Pokemon fainted. The fight ends; the stage stays open."""
    stage = stage_for(state, state["fight"]["stage_id"])
    state["fight"] = None
    return stage


def summary(state):
    nxt = current_stage(state)
    return {
        "tour": state.get("tour", 0) + 1,
        "badges": len([b for b in state["badges"] if b != "Champion"]),
        "total_badges": sum(1 for s in STAGES if s["badge"] and s["kind"] == "gym"),
        "next": None if nxt is None else f"{nxt['title']}: {nxt['name']}",
    }


def wild_remaining(state):
    return max(0, state.get("wild_needed", 0) - state.get("wild_seen", 0))


def note_wild_defeated(state):
    """A wild Pokemon was defeated or caught. True when this makes the next trainer ready."""
    if wild_remaining(state) == 0 or fight_active(state) or is_complete(state):
        return False
    state["wild_seen"] = state.get("wild_seen", 0) + 1
    return wild_remaining(state) == 0


def ready(state):
    """Can the next story fight be started?"""
    return not is_complete(state) and wild_remaining(state) == 0
