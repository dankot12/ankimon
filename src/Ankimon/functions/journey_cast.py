"""Extra characters for the endless tours.

Each tour re-casts the three rival slots and the four Elite Four seats from
these pools (plus the original Kai, Mira and Dax for the rivals). A cast entry
only supplies who they are and what they say; the *level* of each team member
still comes from the slot, so difficulty keeps climbing with the journey.

Entry fields: key, name, team (species, in order; reused if a slot needs more),
intro, last (<=32 chars, shown when they send out their final Pokemon), win,
lose, teaser.
"""

RIVALS = [
    dict(key="juno", name="Juno", team=["taillow", "zigzagoon", "ralts", "swellow", "kirlia"],
         intro=("A girl in a delivery uniform skids to a stop on a bike with no brakes.<br><br>"
                "Juno: \"Express challenge for you! I deliver Poke Balls AND defeat. Same day. Free shipping.\"<br><br>"
                "She checks a clipboard.<br><br>"
                "Juno: \"Signature required. Your signature is a battle.\""),
         last="Juno: Final delivery!",
         win=("Juno stares at her empty hands.<br><br>"
              "Juno: \"Package... returned to sender. That's never happened. I'm going to need a form.\""),
         lose=("Juno: \"Delivered! Sorry, that's a defeat. No refunds, but I do accept feedback.\""),
         teaser="Juno zooms off. The bike, you notice, is on fire. She doesn't."),
    dict(key="sol", name="Sol", team=["numel", "slakoth", "trapinch", "camerupt", "vigoroth"],
         intro=("A boy in a sleeping bag rolls out of a hedge.<br><br>"
                "Sol: \"Five more minutes.\"<br><br>"
                "He sits up, hair like a haystack, and sends out a Pokemon without opening his eyes.<br><br>"
                "Sol: \"Training montage is, like, half napping. I'm very, very good at the napping.\""),
         last="Sol: ...huh? Oh. Last one.",
         win=("Sol blinks at his fainted Pokemon.<br><br>"
              "Sol: \"Was that a dream? Please say that was a dream.\" He lies back down. \"Okay. Wake me when I'm Champion.\""),
         lose=("Sol: \"I won? I didn't even... okay.\" He yawns. \"Best nap ever.\""),
         teaser="Sol is already asleep. His Pokemon is carrying him home like a very patient mum."),
    dict(key="vesper", name="Vesper", team=["gastly", "sableye", "shuppet", "banette", "dusclops"],
         intro=("The lights flicker. A pale kid in a velvet cape is standing exactly where nobody was a second ago.<br><br>"
                "Vesper: \"You've been summoned. By me. I sent a postcard.\"<br><br>"
                "Vesper: \"Do you believe in ghosts? Good. Because I need the audience.\""),
         last="Vesper: Behold my final spirit!",
         win=("Vesper's cape deflates slightly.<br><br>"
              "Vesper: \"You've... exorcised my confidence. It will haunt you. Gently. With a small apology.\""),
         lose=("Vesper: \"Wooo. Spooky win. I'll pencil you in for next Halloween.\""),
         teaser="Vesper vanishes dramatically, then walks back in to collect the cape he dropped."),
    dict(key="tobias", name="Tobias", team=["machop", "meditite", "makuhita", "medicham", "hariyama"],
         intro=("A boy with a headband bigger than his head is mid-push-up on a log.<br><br>"
                "Tobias: \"Forty-one! Forty-two! Don't mind me! I'm training my body AND my Pokemon's!\"<br><br>"
                "He leaps up, sweating motivationally.<br><br>"
                "Tobias: \"Rule one: no skipping leg day. Rule two: also don't skip flashcards. Let's GO!\""),
         last="Tobias: One more rep!",
         win=("Tobias collapses onto his log, delighted.<br><br>"
              "Tobias: \"That was the best workout of my LIFE. I'm so sore. Thank you!\""),
         lose=("Tobias: \"VICTORY SET! Have a protein bar. They're mostly chalk, but they're the thought that counts.\""),
         teaser="Tobias jogs away backwards, because he thinks it counts as double."),
    dict(key="lenore", name="Lenore", team=["skitty", "spoink", "chimecho", "delcatty", "grumpig"],
         intro=("A girl in a deerstalker hat steps out of a hedge with a magnifying glass.<br><br>"
                "Lenore: \"Aha! Someone stole the Pokemon League's biscuits, and YOU have crumbs on your jacket.\"<br><br>"
                "You check. They're yours. From breakfast. She nods smugly.<br><br>"
                "Lenore: \"Case closed. Now, a battle, to confirm my findings.\""),
         last="Lenore: The plot thickens!",
         win=("Lenore lowers the magnifying glass.<br><br>"
              "Lenore: \"Interesting. My deductions were entirely wrong. I'll need to deduce why.\""),
         lose=("Lenore: \"As I predicted! ...Mostly. The biscuit thing is still unsolved.\""),
         teaser="Lenore dusts for fingerprints on her own hat. It takes her a while."),
    dict(key="rune", name="Rune", team=["aron", "bagon", "swablu", "shelgon", "altaria"],
         intro=("A tall, quiet trainer sits on a rock reading a poetry book upside down.<br><br>"
                "Rune: \"I've been waiting. Not for you. For the right wind. ...You'll do.\"<br><br>"
                "Rune closes the book.<br><br>"
                "Rune: \"I write haiku about every battle. Don't worry. Yours will be short.\""),
         last="Rune: Fifth line, last Pokemon.",
         win=("Rune opens the book and writes furiously.<br><br>"
              "Rune: \"'A loss, quick and bright. / The wind carried it away. / My haiku is bad.' ...Yes. Good.\""),
         lose=("Rune: \"'You came. You were beaten. / The rock does not forgive this. / I forgot the rhyme.'\""),
         teaser="Rune wanders off into the wind. It was not windy. He's committed."),
]

RIVALS += [
    dict(key='pip', name='Pip', team=['pikachu', 'eevee', 'skitty', 'delcatty', 'raichu'],
         intro='A tiny trainer in an oversized raincoat jumps out of a puddle.<br><br>Pip: "Surprise! I\'ve been in this puddle since Tuesday. Worth it."<br><br>Pip: "Small trainer, BIG ambitions. Also big raincoat. Let\'s go!"',
         last='Pip: Last one, puddle power!',
         win='Pip: "Wow. Okay. I\'m going to go sit in my puddle and think about what I\'ve done."',
         lose='Pip: "I WON! Tell my puddle!"',
         teaser="Pip hops back into the puddle. It's, somehow, deeper than before."),
    dict(key='garrick', name='Garrick', team=['mightyena', 'sharpedo', 'crawdaunt', 'cacturne', 'absol'],
         intro='A man in a pirate hat with a glued-on parrot blocks the road.<br><br>Garrick: "Arr! Hand over your Pokemon! Or battle me. Or buy a map. Maps are cheap!"<br><br>The parrot says nothing. It\'s a plastic parrot.',
         last='Garrick: Walk the plank!',
         win='Garrick: "Blimey. I\'m retiring. Back to the sea. ...Which is a pond. Behind my house."',
         lose='Garrick: "Arr, plunder\'s mine! The parrot approves."',
         teaser="Garrick sails away on a rowing boat. It's on wheels."),
    dict(key='hana', name='Hana', team=['roselia', 'lotad', 'seedot', 'ludicolo', 'breloom'],
         intro='A gardener in muddy gloves kneels beside a patch of flowers.<br><br>Hana: "Shh! They\'re sleeping. ...Oh, hello! Wanna battle? Quietly. Please."<br><br>She whispers all her battle calls. It\'s hard to follow.',
         last='Hana: Last one, in bloom!',
         win='Hana: "Oh no. My flowers saw that. They\'re tutting."',
         lose='Hana: "Yay! Sorry. I mean, shh. Yay, quietly."',
         teaser='Hana tiptoes away so loudly that every flower wakes up.'),
    dict(key='felix', name='Felix', team=['voltorb', 'magneton', 'electrike', 'manectric', 'electrode'],
         intro='A kid with wild hair and static-cling socks appears, sparking slightly.<br><br>Felix: "Don\'t touch me! I\'m charged. Also I forgot to ground myself this morning."<br><br>A spark jumps. He yelps happily.',
         last='Felix: Maximum voltage!',
         win='Felix: "Ow! Ha! That was shocking! Get it? I\'m not sorry."',
         lose='Felix: "Zap! Won! I\'d high five you, but, you know. Safety."',
         teaser='Felix leaves a trail of fizzing footprints. A passing Pikachu looks concerned.'),
    dict(key='odessa', name='Odessa', team=['wingull', 'pelipper', 'masquerain', 'swellow', 'altaria'],
         intro='A trainer in a pilot\'s cap lands a glider on a hill. Badly.<br><br>Odessa: "Welcome aboard! Next stop: your defeat. Please keep arms inside the battle."<br><br>She salutes. Then falls over. Then salutes again.',
         last='Odessa: Final approach!',
         win='Odessa: "We\'re experiencing turbulence. And a defeat. Please remain calm."',
         lose='Odessa: "Landing successful! Thank you for flying with me."',
         teaser='Odessa takes off again. The glider is mostly an umbrella.'),
    dict(key='knox', name='Knox', team=['poochyena', 'mightyena', 'sableye', 'absol', 'banette'],
         intro='A trainer in a trench coat with a very serious hat steps out of the shadows. The shadows were a lamppost.<br><br>Knox: "I work alone. I\'ve no name. ...It\'s Knox. Fine."<br><br>Knox: "This is a stakeout. And you\'re the suspect. Battle."',
         last='Knox: Case closed. Last one.',
         win='Knox: "Hm. The suspect was innocent. And annoyingly good."',
         lose='Knox: "Case closed. The culprit: you. The crime: losing."',
         teaser="Knox vanishes into the shadows. It's a bush. He gets caught on a branch."),
    dict(key='lark', name='Lark', team=['swablu', 'taillow', 'wingull', 'altaria', 'swellow'],
         intro='A girl with a pet bird on each shoulder is singing off-key.<br><br>Lark: "Don\'t mind us! We\'re rehearsing! The birds think I\'m great."<br><br>The birds look away.',
         last='Lark: Final chorus!',
         win='Lark: "Even my birds clapped for you. Traitors."',
         lose='Lark: "Encore! The birds loved it. They had no choice."',
         teaser='Lark flies off. By which I mean she walks. Her birds carry her hat.'),
    dict(key='bram', name='Bram', team=['aron', 'lairon', 'nosepass', 'claydol', 'metang'],
         intro='A stern trainer in an enormous helmet is carrying a rock. He\'s been carrying it for years.<br><br>Bram: "It\'s my training rock. Don\'t touch it. It has feelings."<br><br>He sets it down gently, like a baby.',
         last='Bram: Last one, rock solid!',
         win='Bram: "Hm. You\'ve cracked my confidence. Not the rock. The rock\'s fine."',
         lose='Bram: "I won. The rock approves." He kisses the rock. You look away.',
         teaser="Bram picks up the rock and carries it off, carefully. It's heavier on the way back."),
    dict(key='willa', name='Willa', team=['sandshrew', 'trapinch', 'baltoy', 'claydol', 'flygon'],
         intro='A trainer in a sunhat is digging a hole in the middle of the path.<br><br>Willa: "Oh! Sorry! Looking for treasure. Found a sock. Anyway, battle?"<br><br>She holds up the sock like a trophy.',
         last='Willa: Digging deep!',
         win='Willa: "You win! I\'ll go back to my hole. It\'s cosy."',
         lose='Willa: "Dug up another win! Treasure at last."',
         teaser='Willa jumps back into her hole. A second sock floats out.'),
    dict(key='ignatius', name='Ignatius', team=['numel', 'slugma', 'torkoal', 'camerupt', 'magcargo'],
         intro='A boy in an oven mitt on each hand is toasting a marshmallow over a Pokemon\'s tail.<br><br>Ignatius: "Hot take: I\'m the best trainer in Hoenn. ...Hot. Take. Get it?"<br><br>Nobody laughs. His Pokemon sighs smoke.',
         last='Ignatius: Final blaze!',
         win='Ignatius: "Burned! ...By you. Not literally. Okay, slightly literally."',
         lose='Ignatius: "Flame on! I won! Have a marshmallow."',
         teaser='Ignatius leaves, smouldering faintly. The marshmallow is still on.'),
    dict(key='nadia', name='Nadia', team=['feebas', 'barboach', 'whiscash', 'milotic', 'corphish'],
         intro='A trainer with a fishing rod and no fish is sitting on an upturned bucket.<br><br>Nadia: "Haven\'t caught anything in three days. Maybe you\'ll bite?"<br><br>She casts the line at you. It lands in your shoe.',
         last='Nadia: Reeling in the last!',
         win='Nadia: "You win. I\'m taking this as a sign. To fish somewhere else."',
         lose='Nadia: "Caught one! A big one! Wait. It\'s just you. Still counts."',
         teaser="Nadia reels her line back in. There's a boot on the end."),
    dict(key='remy', name='Remy', team=['spoink', 'grumpig', 'chimecho', 'meditite', 'medicham'],
         intro='A kid in a yoga mat as a cape is meditating on top of a bin.<br><br>Remy: "Breathe in. Breathe out. Also: beat you."<br><br>He opens one eye. Closes it. Opens the other.',
         last='Remy: One... last... breath.',
         win='Remy: "Inner peace achieved. Outer peace shattered. Worth it."',
         lose='Remy: "Namaste. Also: told you."',
         teaser="Remy floats off. By which I mean he's on a skateboard. It's the same thing."),
    dict(key='zora', name='Zora', team=['gulpin', 'swalot', 'shroomish', 'seviper', 'cacturne'],
         intro='A trainer with a witch\'s hat and a suspiciously large cauldron stirs something bubbling.<br><br>Zora: "It\'s soup. Soup! Don\'t ask what\'s in it. The bubbles are optimistic."<br><br>The cauldron burps.',
         last='Zora: Final potion!',
         win='Zora: "Oh dear. A defeat. I\'ll add it to the soup."',
         lose='Zora: "Hex me! No wait, that\'s my line. I win!"',
         teaser='Zora wheels her cauldron away. It leaves a trail of gently glowing footprints.'),
    dict(key='dmitri', name='Dmitri', team=['spheal', 'sealeo', 'snorunt', 'glalie', 'walrein'],
         intro='A boy in an enormous fur hat is building a snowman in the middle of June.<br><br>Dmitri: "It\'s from my Pokemon. Don\'t ask. It\'s cold. It\'s working."<br><br>The snowman has a tiny scarf.',
         last='Dmitri: The last snowball!',
         win='Dmitri: "My snowman has melted. And my heart. A little."',
         lose='Dmitri: "Chilled you out! Ha! That was a pun!"',
         teaser="Dmitri shuffles off, leaving small snowdrifts behind him. It's very warm out."),
    dict(key='thea', name='Thea', team=['lunatone', 'solrock', 'baltoy', 'claydol', 'castform'],
         intro='A stargazer with a telescope on a tripod points it at the ground.<br><br>Thea: "It\'s the sky. Reflected. In a puddle. I\'m very advanced."<br><br>She looks up. It\'s cloudy. She sighs.',
         last='Thea: A final star!',
         win='Thea: "A shooting star! It was you. I\'ll make a wish. For a rematch."',
         lose='Thea: "Written in the stars! Specifically, by me. In crayon."',
         teaser="Thea lugs the telescope away. It's pointed at her own foot."),
    dict(key='quill', name='Quill', team=['kecleon', 'castform', 'ditto', 'delcatty', 'linoone'],
         intro='A shopkeeper in a vest stands behind a tiny table of used Poke Balls.<br><br>Quill: "Discount! Everything half price! Including your Pokemon. Kidding. Battle?"<br><br>He rings a tiny bell for no reason.',
         last='Quill: Last item, final sale!',
         win='Quill: "Refund! You get a refund! There\'s no refund. But you won."',
         lose='Quill: "Sold! To the highest bidder: me." He rings the bell.',
         teaser='Quill packs up his table. A Poke Ball rolls away. He chases it.'),
]

# Elite-Four-style trainers: a pool of seats to be drawn from each tour.
TRAINERS = [
    dict(key="gideon", name="Gideon", team=["tentacruel", "pelipper", "sharpedo", "crawdaunt", "wailord"],
         intro=("A seaside shack stands where a staircase should be. A salty old captain polishes a trophy shaped like a fish.<br><br>"
                "Gideon: \"Ahoy, landlubber. I've fought storms, sharks, and one very rude seagull.\"<br><br>"
                "Gideon: \"The seagull won. Don't ask. Let's battle.\""),
         last="Gideon: Anchors aweigh!",
         win=("Gideon salutes the sea.<br><br>"
              "Gideon: \"Good battle, sailor. You've the heart of a lighthouse. Go. Before I cry into my chowder.\""),
         lose=("Gideon: \"Back to port, little fish. The ocean teaches slowly.\""),
         teaser="Gideon: \"Whoever's next, mind the floor. I may have left some fish on it.\""),
    dict(key="marisol", name="Marisol", team=["ninetales", "arcanine", "camerupt", "torkoal", "flareon"],
         intro=("The room is a furnace. Marisol, in a chef's hat, stirs a pot the size of a car.<br><br>"
                "Marisol: \"Welcome! I'm making soup. Very, very hot soup. It has opinions.\"<br><br>"
                "Marisol: \"Also, I'm an Elite Four member. The soup and the battle are both ready. Choose!\""),
         last="Marisol: Main course time!",
         win=("Marisol tastes the soup, nods, and hands you a ladle.<br><br>"
              "Marisol: \"You win! Have some soup. It'll make you stronger. Or hungrier. Or both.\""),
         lose=("Marisol: \"Overcooked! Come back when you're ready for the chef's special.\""),
         teaser="Marisol: \"The next one's chilly. Bring a jumper. And hum something warm.\""),
    dict(key="thaddeus", name="Thaddeus", team=["glalie", "walrein", "sealeo", "snorunt", "lapras"],
         intro=("It's chilly. Thaddeus, in an enormous scarf, sits in a very small igloo. It's too small. He's wedged in.<br><br>"
                "Thaddeus: \"Ah, a visitor! I'd stand, but... I don't think I can.\"<br><br>"
                "Thaddeus: \"Don't worry. My Pokemon will handle things. Mostly the standing.\""),
         last="Thaddeus: My last, Frostbite!",
         win=("Thaddeus waves a mitten.<br><br>"
              "Thaddeus: \"Lovely! I'd congratulate you properly, but I'm... stuck. Could someone help?\""),
         lose=("Thaddeus: \"Win for me! Very pleased. Could you pull me out of the igloo?\""),
         teaser="Thaddeus: \"The next one is a dragon. A real, fire-breathing one. A very polite one.\""),
    dict(key="octavia", name="Octavia", team=["chimecho", "exploud", "loudred", "swellow", "altaria"],
         intro=("A concert hall rises from nowhere. Octavia, in a long coat, raises a baton at a Pokemon orchestra.<br><br>"
                "Octavia: \"Silence! The Elite Four is in session.\" Everyone is already silent.<br><br>"
                "Octavia: \"Today's piece is called 'Your Defeat in Three Movements'. First movement: Allegro.\""),
         last="Octavia: Finale, fortissimo!",
         win=("Octavia lowers the baton slowly.<br><br>"
              "Octavia: \"A cadenza I did not expect. The audience applauds.\" Nobody does. They're all asleep.\""),
         lose=("Octavia: \"Encore! Not yours. Mine. I won. Please return for the sequel.\""),
         teaser="Octavia: \"Whoever's next owes me a rehearsal. Remind them. Politely.\""),
    dict(key="barnaby", name="Barnaby", team=["zangoose", "seviper", "kecleon", "linoone", "slaking"],
         intro=("Barnaby's chamber is a library, except every book is a cookbook. He peers over half-moon glasses.<br><br>"
                "Barnaby: \"Welcome. I was reading 'Soufflé: A Life'. It's a tragedy.\"<br><br>"
                "Barnaby: \"Now. I'm told there's a battle. I prefer cheese, but I'll make an exception.\""),
         last="Barnaby: Last chapter, then.",
         win=("Barnaby closes the book.<br><br>"
              "Barnaby: \"A satisfying end. I'll add a footnote about you. A long one.\""),
         lose=("Barnaby: \"The ending was predictable. Come back for a rewrite.\""),
         teaser="Barnaby: \"Next up has strong opinions about clouds. Don't ask about the clouds.\""),
    dict(key="cordelia", name="Cordelia", team=["gardevoir", "claydol", "metang", "medicham", "grumpig"],
         intro=("Cordelia floats a metre above the floor. It doesn't look comfortable.<br><br>"
                "Cordelia: \"I can read your thoughts.\" A long pause. \"You're thinking about lunch.\"<br><br>"
                "You were. Cordelia nods knowingly.<br><br>"
                "Cordelia: \"I also know you'll lose. ...I'm usually wrong about that one. Let's see.\""),
         last="Cordelia: I saw this coming.",
         win=("Cordelia drifts down to the floor, defeated.<br><br>"
              "Cordelia: \"I didn't see that. I'm sure I'll see it next time. In hindsight.\""),
         lose=("Cordelia: \"I knew it. I always know. Well, mostly. Bye.\""),
         teaser="Cordelia: \"I see a dragon in your future. And a very big bill for the carpet.\""),
]
