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

This fork keeps the original save format, so players can bring their Pokemon, items, trainer and badges with them.

1. Close Anki. Open **Tools > Add-ons**, select Ankimon and choose **View Files**. The original is usually installed under the number `1908235722`.
2. Copy that folder's `user_files` folder (and `meta.json`, which holds your settings) somewhere safe.
3. Disable or remove the original, then install this fork (see below). Only one version should be enabled at a time.
4. Put your saved `user_files` into the fork's add-on folder, replacing the empty one, and start Anki.

Notes:
- Anki only keeps `user_files` on its own when an add-on is updated in place. Installing the fork as a new add-on means copying the folder by hand, as above.
- The new gym journey saves to its own `journey.json`, created the first time you start it. The new gym badges (numbers 68 to 76) are added to your badge list when you earn them.
- Animation and sound effects are on by default for new settings. If your saved settings already turn sound off, it stays off.

**Installing this fork:** Anki cannot install from a GitHub link. Download the repository, zip the *contents* of `src/Ankimon/` (so `__init__.py` is at the top of the zip), rename it `Ankimon.ankiaddon`, and use **Tools > Add-ons > Install from file...**. Or clone the repository and link `src/Ankimon` into Anki's `addons21` folder under the name `Ankimon`.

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

