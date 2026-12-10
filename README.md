# Ankimon: Gym Journey

Study your Anki flashcards, and your Pokemon fight. This edition turns that into a story: earn eight Gym Badges, get past your rivals and the Elite Four, become Champion of Hoenn, and then keep going.

## Thank you

This project is built on [**Ankimon**](https://github.com/Unlucky-Life/ankimon), created by [Unlucky-Life](https://github.com/Unlucky-Life) and its contributors. The catching, collecting, training and the whole idea of Pokemon living inside Anki are their work. Thank you for making it and for sharing the code. It is used here under the license in [LICENSE](LICENSE).

## What is different from the original

### A story to play through
- **Prologue:** Professor Birch hands you a stack of flashcards, because Pokemon in this region only respond to correct answers.
- **16 chapters:** eight gym leaders (Roxanne to Juan), three rival fights, the Elite Four and Champion Wallace, each with their own dialogue and team.
- **Gym Badges** are saved to your achievements as you win them.
- **Wild encounters in between:** 25 to 30 wild Pokemon before the next challenger is ready.
- **Losing is not the end:** the stage stays open and you can try again.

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

### Battles
- Choose your Pokemon's next move.
- Answer "Again" and your attack misses. Answer correctly in a row for guaranteed critical hits, and eventually two attacks in one turn.
- Animated battle window and sound effects, on by default.

### Removed
Donation links, the rating pop-up and the links to the original project's community pages.

## Playing

Everything is in the **Ankimon** menu under **Game**:
- **Battle Now** starts studying your current deck.
- **Choose Next Move** picks your attack.
- **Gym Journey: Challenge Next** starts the next story fight.
- **Gym Journey: Progress** shows how far you are.

To use an item on a resting Pokemon, open your Pokemon collection and click **Use item to recover**.

## Install (or move from the original Ankimon)

If you already play Ankimon, your Pokemon, items, trainer and badges carry over. Nothing is lost, and you do not need to copy any files by hand.

**Step 1: get the install file.** On this page click **Code > Download ZIP** and unzip it. Open the `src` folder, open the `Ankimon` folder inside it, and select everything inside (not the folder itself). Compress that selection into a zip, and rename the zip to `Ankimon.ankiaddon`.

**Step 2: install it over your current Ankimon.**
1. Optional but wise: close Anki and copy your Ankimon folder somewhere safe as a backup. (In Anki, **Tools > Add-ons**, select Ankimon, **View Files** shows where it is.)
2. In Anki, open **Tools > Add-ons > Install from file...** and choose `Ankimon.ankiaddon`.
3. Restart Anki.

That is all. This edition uses the same add-on ID as the original, so Anki treats it as an update to your existing Ankimon and keeps your saved `user_files`.

**Checked:** an original Ankimon with a played save (7 Pokemon, 4 achievements, Machop as main) was updated this way. After restarting, the same Pokemon and achievements were there, and the new Gym Journey menu worked.

Good to know:
- The install file is large (about 550 MB) because it includes the sprites. That is normal.
- A harmless line `An unexpected error occurred: unhashable type: 'dict'` may appear in Anki's console on start. It comes from the original add-on, not this edition.
- The new gym journey saves to its own `journey.json`, created the first time you start it. The new gym badges (numbers 68 to 76) are added to your achievements when you earn them.
- Animation and sound effects are on by default for new settings. If your saved settings already turn sound off, it stays off.
- **If you install it as a brand new add-on instead** (for example you removed the original first), your saves are not carried over. Copy these files from your old backup into the new add-on's `user_files` folder: `mypokemon.json`, `mainpokemon.json`, `items.json`, `badges.json`, `team.json`, `data.json`, `rate_this.json`. Do not replace the whole folder, because it also holds the game data and sprites.

## Notes
- Requires an Anki version with PyQt6.
- Found a bug? Open an [issue](https://github.com/dankot12/ankimon/issues).
- Pokemon is the property of Nintendo, Creatures Inc. and GAME FREAK inc. This is an unofficial fan project.
