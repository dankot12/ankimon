# Ankimon: Gym Journey

Study your Anki flashcards, and your Pokemon fight. This edition turns that into a story: earn eight Gym Badges, get past your rivals and the Elite Four, become Champion of Hoenn, and then keep going.

## Thank you

This project is built on [**Ankimon**](https://github.com/Unlucky-Life/ankimon), created by [Unlucky-Life](https://github.com/Unlucky-Life), and on the [experimental community build](https://github.com/h0tp-ftw/ankimon) by h0tp-ftw and its contributors. The catching, collecting, training, the battle system and the whole idea of Pokemon living inside Anki are their work. Thank you for making it and for sharing the code. It is used here under the license in [LICENSE](LICENSE).

## What this edition adds

### A story to play through
- **Prologue:** Professor Birch hands you a stack of flashcards, because Pokemon in this region only respond to correct answers.
- **16 chapters:** eight gym leaders (Roxanne to Juan), three rival fights, the Elite Four and Champion Wallace, each with their own dialogue and team.
- **Gym Badges** are saved to your achievements as you win them.
- **Wild encounters in between:** 25 to 30 wild Pokemon before the next challenger is ready.
- **Losing is not the end:** the stage stays open and you can try again.

Winning a gym gives you its badge and an evolution stone for your Item Bag.

### It never ends
After you become Champion a new tour starts, stronger than the last, with its own storyline. Five arcs rotate:
*The Great Forgetting*, *A Rival's Comeback Tour*, *The Mirror Cup*, *What Your Rival Remembers* and *The Sleeper Under Sootopolis*.

### New faces every tour
Later tours cast rivals from a pool of 25 and shuffle who sits in the Elite Four, including new characters. Meet someone again and they return as a challenger who remembers you.

### Your team matters
- A fainted Pokemon **rests for 20 answered cards**, and your next one steps in.
- A **berry** takes 10 cards off the wait, a **potion** 15, and a **revive** brings it back at once.
- In a story fight you can use your party of six (your chosen team first, then your highest levels).
- You are never stuck: if everyone is resting, the closest one gets back up. With only one Pokemon, it recovers instantly.

### Your cards decide the battle
- Get a whole round right and your move lands, with a 50% chance to dodge the enemy.
- Press "Again" once and your Pokemon misses, and the enemy hits you.
- Pick your move with the buttons under the battle window (keys 1-4 or X/Y/A/B there, Shift+X/Y/A/B while reviewing, Shift+H for details). Without a pick, the game chooses.
- The same window has the **Gym Journey** button that shows your progress and starts the next story fight.

### Streaks hit harder
- **3 correct answers in a row:** your next attack is a critical hit.
- **6 in a row:** your Pokemon attacks twice.
- Pressing "Again" resets the streak.

### Emerald-style battle animation
Open the Ankimon window to watch each turn: lunges, move effects, draining HP bars and fainting. Set `battle.animation` to `fast` or `off` if you prefer.

### Also different
Sound effects are on by default. Donation links, the rating pop-up and community chat links are gone. Updates come from this repository.

## Playing

Everything new is in the **Ankimon** menu under **Game**:
- **Gym Journey: Challenge Next** starts the next story fight.
- **Gym Journey: Progress** shows how far you are.
- **Help a Pokemon Recover** spends a berry, potion or revive on a resting Pokemon.

To pick your own attacks, turn on move choosing in the Ankimon settings. **Smart Battle** picks moves and switches your team for you.

## Install (or move from an older Ankimon)

**Back up first.** On the first start your save is converted to a database. In Anki, open **Tools > Add-ons**, select Ankimon, click **View Files**, close Anki, and copy that folder somewhere safe.

Download **Ankimon.ankiaddon** from the [latest release](https://github.com/dankot12/ankimon/releases/latest).

In Anki choose **Tools > Add-ons > Install from file...**, pick `Ankimon.ankiaddon` (or just double-click it) and restart. It uses the same add-on ID as the original, so your saved `user_files` are kept. Sprites are downloaded the first time you start it.

## Notes
- Found a bug? Open an [issue](https://github.com/dankot12/ankimon/issues).
- Pokemon is the property of Nintendo, Creatures Inc. and GAME FREAK inc. This is an unofficial fan project.
