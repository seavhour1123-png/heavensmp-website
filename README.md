# heavensmp-website

Website and store for the Heaven SMP Minecraft server, in English and Khmer.
Players choose ranks, keys and more, see the total, and send the order on Telegram.

## What is here

| Name | What it is |
| --- | --- |
| `index.html` | The whole website: words, prices and design |
| `img/` | All pictures |
| `tests/` | Checks for every page, button, word and price |
| `tools/pictures/` | Scripts that make the 3D pictures of the keys, rank boxes and packs |
| `licenses/` | Licence of the icons |
| `.nojekyll` | Tells GitHub to show the files as they are |

To see the website, download the files and open `index.html` in a browser.

## Put it online

The website works on GitHub Pages: open Settings, then Pages, choose the branch `main` and press Save. After that, every change saved on `main` is online in about 10 minutes.

## Change a price or the server address

They are at the start of the script in `index.html`:

| Name | What it changes |
| --- | --- |
| `SERVER_IP` | Server address and port |
| `RANK_PRICE` | Price of each rank |
| `KEY_PRICE` | Price of 1 key |
| `PACK` | Starter Pack, Key Set and Key Chest: price and keys inside |
| `PARTY_KEYS` | How many keys are in a Key Party |
| `MORE_PRICE` | 2× Dungeon Day, Chat Tag and House Name |

Every word is there two times: English in the page or in `EN`, Khmer in `KM`. Some lists have both languages side by side. Always change both.

## Test a change

```
./tests/all.sh
```

This takes about 1 minute and must end with `ALL GOOD`. It needs Node with Playwright, and Python with Pillow.

If you change a price on purpose, change it in the tests too.

## Make new pictures

This needs Python with `bpy` (Blender), NumPy and Pillow. The last number is the quality: 4 is fast and rough, 64 is slow and clean.

```
python3 tools/pictures/boxes.py 860,64 heaven arktitep tevada warrior avatar
python3 tools/pictures/keys.py 720,64 star arktitep tevada warrior avatar
python3 tools/pictures/packs.py 640 64 start set chest
python3 tools/pictures/clouds.py 1800,380,64
python3 tools/pictures/altar.py keys 1800,900,64
python3 tools/pictures/to_web.py
```

The new pictures are in `tools/pictures/out/web/`. Copy them to `img/` when they look right.

## Thanks

Icons: [Lucide](https://lucide.dev) (ISC licence) and [Simple Icons](https://simpleicons.org) (CC0). Fonts: Google Fonts.

NOT AN OFFICIAL MINECRAFT SERVICE. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.
