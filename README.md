# heavensmp-website

Website and store for the Heaven SMP Minecraft server, in English and Khmer.
Players choose ranks, keys, pets and more, see the total, and send the order on Telegram.

**Website: https://heavensmpwebsite.netlify.app**

## What is here

| Name | What it is |
| --- | --- |
| `index.html` | The whole website: words, prices and design |
| `img/` | All pictures |
| `tests/` | Checks for every page, button, word and price |
| `tools/pictures/` | Scripts that make the 3D pictures of the keys, rank boxes, packs, pets and GearCoins |
| `licenses/` | Licence of the icons |
| `netlify.toml` | Settings for Netlify, the service that puts the website online |

To see the website, download the files and open `index.html` in a browser.

## Online

Netlify makes a new version of the website after every change saved on `main`. It takes about 1 minute, and each new version uses 15 of the 300 free credits per month. To save a change without a new version, write `[skip netlify]` in the commit message.

If the website gets a different address, change it in the first lines of `index.html` too.

## Change a price or the server address

They are at the start of the script in `index.html`:

| Name | What it changes |
| --- | --- |
| `SERVER_IP` | Server address and port |
| `RANK_PRICE` | Price of each rank |
| `KEY_PRICE` | Price of 1 key |
| `PACK` | Starter Pack, Key Set and Key Chest: price and keys inside |
| `PET_PRICE` | Price of each pet |
| `MORE_PRICE` | Pet Pack (all 10 pets), 1 GearCoin and House Name |

Every word is there two times: English in the page or in `EN`, Khmer in `KM`. Some lists have both languages side by side. Always change both.

The name, tier, first level and effects of each pet are in `PETS`, lower in the same script.

## Test a change

```
./tests/all.sh
```

This takes 1 to 2 minutes and must end with `ALL GOOD`. It needs Node with Playwright, and Python with Pillow.

If you change a price on purpose, change it in the tests too.

## Make new pictures

This needs Python with `bpy` (Blender), NumPy and Pillow. The last number is the quality: 4 is fast and rough, 64 is slow and clean.

```
python3 tools/pictures/boxes.py 860,64 heaven arktitep tevada warrior avatar
python3 tools/pictures/keys.py 720,64 star arktitep tevada warrior avatar
python3 tools/pictures/packs.py 640 64 start set chest
python3 tools/pictures/clouds.py 1800,380,64
python3 tools/pictures/altar.py keys 1800,900,64
python3 tools/pictures/coins.py scene 1200,750,64
python3 tools/pictures/coins.py one 560,64
python3 tools/pictures/pets.py one 440,48
python3 tools/pictures/pets.py all 1600,900,60
python3 tools/pictures/pets.py pack 1200,675,60
python3 tools/pictures/to_web.py
```

The new pictures are in `tools/pictures/out/web/`. Copy them to `img/` when they look right.

`node tools/pictures/share.js` makes `img/share.jpg`, the picture under a shared link. It needs Node with Playwright.

## Thanks

Icons: [Lucide](https://lucide.dev) (ISC licence) and [Simple Icons](https://simpleicons.org) (CC0). Fonts: Google Fonts.

NOT AN OFFICIAL MINECRAFT SERVICE. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.
