# Ankimon - Gamify Your Learning Experience with Anki
LATEST VERSION ON: 
[![https://github.com/h0tp-ftw/ankimon]](//github.com/h0tp-ftw/ankimon)

## Star History
[![Star History Chart](https://api.star-history.com/svg?repos=unlucky-life/ankimon&type=Date)](https://www.star-history.com/#unlucky-life/ankimon&Date)

Ankimon is an Anki addon designed to gamify your learning experience by allowing you to catch, collect, train, and fight with Pokémon within the Anki environment. With Ankimon, learning becomes an adventure where you can enhance your knowledge while having fun.

Support my Caffeine Addiction (something that helps building this Addon):

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/A0A7SGLI8)

## Features

- **Pokémon Collection:** Catch and collect Pokémon as you progress through your Anki decks.
- **Training:** Train your Pokémon to improve their abilities and strengths.
- **Battles:** Engage in battles with other users on Pokémon Showdown to test your knowledge and skills.
- **Interactive Learning:** Ankimon integrates seamlessly with Anki, enhancing your learning process by adding an element of excitement and challenge.

## How to Use

1. **Installation:** Download and install Ankimon addon for Anki.

   **Important:** You need to download: „Data Files, Sprite Files and Badges and Item Sprites“!

2. **Catch Pokémon:** As you review your Anki cards, encounter and catch Pokémon to add to your collection.
3. **Training:** Train your Pokémon using various methods to strengthen them for battles.
4. **Battles:** Challenge other users on Pokémon Showdown to battles using your trained Pokémon.
5. **Bug Reporting:** If you encounter any issues or bugs, please report them on the [GitHub Issues Page](https://github.com/Unlucky-Life/ankimon/issues). Your feedback helps improve the addon for everyone.

## Important Notes

- **Linux OS** Before reporting an issue on Linux, make sure you check if it works with the package downloaded directly from the [Anki github](https://github.com/ankitects/anki/releases) as it could be a problem with the package maintained by a third party (distro maintainer or flatpak)
- **Addon Status:** Ankimon is still in development. Please report any bugs you encounter to help improve the addon.
- **Backup Files:** Before updating the addon, ensure to copy your "mypokemon.json" and "mainpokemon.json" files to prevent data loss before any updates. Please check out my GitHub Ankimon Page before updating - I will let you know when an update is coming in.
- **Compatibility:** Currently, Ankimon is **only compatible with PyQt6**. Updates for compatibility with other versions will be provided in the future.

## Moving from the original Ankimon

Your Pokemon, items, trainer and badges carry over. Nothing is lost, and you do not need to copy any files by hand.

**Step 1: get the install file.** On this page click **Code > Download ZIP** and unzip it. Open the `src` folder, open the `Ankimon` folder inside it, and select everything inside (not the folder itself). Compress that selection into a zip, and rename the zip to `Ankimon.ankiaddon`.

**Step 2: install it over your current Ankimon.**
1. Optional but wise: close Anki and copy your Ankimon folder somewhere safe as a backup. (In Anki, **Tools > Add-ons**, select Ankimon, **View Files** shows where it is.)
2. In Anki, open **Tools > Add-ons > Install from file...** and choose `Ankimon.ankiaddon`.
3. Restart Anki.

That is all. This fork uses the same add-on ID as the original, so Anki treats it as an update to your existing Ankimon and keeps your saved `user_files`.

**Checked:** an original Ankimon with a played save (7 Pokemon, 4 achievements, Machop as main) was updated this way. After restarting, the same Pokemon and achievements were there, and the new Gym Journey menu worked.

Good to know:
- The install file is large (about 550 MB) because it includes the sprites. That is normal.
- A harmless line `An unexpected error occurred: unhashable type: 'dict'` may appear in Anki's console on start. It comes from the original add-on, not this fork.
- The new gym journey saves to its own `journey.json`, created the first time you start it. The new gym badges (numbers 68 to 76) are added to your achievements when you earn them.
- Animation and sound effects are on by default for new settings. If your saved settings already turn sound off, it stays off.
- **If you install it as a brand new add-on instead** (for example you removed the original first), your saves are not carried over. Copy these files from your old backup into the new add-on's `user_files` folder: `mypokemon.json`, `mainpokemon.json`, `items.json`, `badges.json`, `team.json`, `data.json`, `rate_this.json`. Do not replace the whole folder, because it also holds the game data and sprites.

## Screenshots
<div style="display:flex;flex-wrap:wrap;justify-content:center;">
  <img src="https://github.com/Unlucky-Life/ankimon/assets/77027147/d3d62c70-8473-407a-92b1-daf37817a9e6" alt="image" width="300" height="200">
    <img src="https://github.com/Unlucky-Life/ankimon/assets/77027147/6a1a4979-10d1-4618-81f4-f8865caf7206" alt="image" width="250" height="300">
  <img src="https://github.com/Unlucky-Life/ankimon/assets/77027147/ad3bf54f-24dd-4150-abdc-25aa23b6543a" alt="image" width="600" height="200">
    <img src="https://github.com/Unlucky-Life/ankimon/assets/77027147/cf131fdc-1ff4-4d67-a6a3-e9d1ec2a3d42" alt="image" width="600" height="200">
  <img src="https://github.com/Unlucky-Life/ankimon/assets/77027147/a6f2f1cf-e308-4a02-8c15-9f8a32b32cd7" alt="image" width="600" height="200">
  <img src="https://github.com/Unlucky-Life/ankimon/assets/77027147/6bdd303d-3055-4520-b0ae-bc144c3d55b9" alt="image" width="400" height="200">
  <img src="https://github.com/Unlucky-Life/ankimon/assets/77027147/ed6330ad-db26-4894-8375-869704a78a08" alt="image" width="400" height="200">
</div>

Start your Pokémon journey with Ankimon and make learning an adventure!
![image](https://github.com/user-attachments/assets/1e5b9f0e-18c4-4115-a73e-08fc2e97f4d8)

