# heavensmp-website

Website and store for the Heaven SMP Minecraft server, in English and Khmer.
Players choose ranks, keys, pets and more, see the total, and send the order on Telegram.

**Website: https://heavensmpwebsite.netlify.app**

## What is here

| Name | What it is |
| --- | --- |
| `index.html` | The whole website: words, prices and design |
| `img/` | All pictures, the photos and the film on the first screen |
| `tests/` | Checks for every page, button, word and price |
| `tools/pictures/` | Scripts that make the 3D pictures and the moving 3D figures of the keys, rank boxes, packs, pets and GearCoins |
| `licenses/` | Licence of the icons |
| `netlify.toml` | Settings for Netlify, the service that puts the website online |

To see the website, download the files and open `index.html` in a browser.

## Online

Netlify makes a new version of the website after every change saved on `main`. It takes about 1 minute, and each new version uses 15 of the 300 free credits per month. To save a change without a new version, write `[skip netlify]` in the commit message.

Visitors use credits, too: 20 credits for 1 GB. When the free credits are used up, Netlify pauses the website until the next month ([Netlify's price page](https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/credit-based-pricing-plans/)).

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

## Add your own photos

The page "Photos" shows the city, the houses and the dungeon. To add a screenshot from the game:

1. Give it a short name with small letters, like `my-house.png`. It must be 1600 × 900 or bigger. Put it in an empty folder.
2. Run `python3 tools/pictures/photos.py <folder>`. It makes the big and the small picture in `img/` and writes the colours of the photo in `index.html`.
3. Write one line in `VIEWS` in `index.html`: picture name, kind (`c` city, `t` temples and gardens, `n` nature), English name, Khmer name.

## Motion

The film, the rows of photos, the 3D figures and the small effects all stop with the button "Stop the motion" on the first screen and at the end of the page. They also stay still when a phone or computer asks for less motion; one press on the button starts them there, too. The film is not loaded on a very slow connection or when the phone saves data.

## Test a change

```
./tests/all.sh
```

This takes about 2 minutes and must end with `ALL GOOD`. It needs Node with Playwright, and Python with Pillow.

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
python3 tools/pictures/pets.py pack 1200,675,60
python3 tools/pictures/to_web.py
```

The new pictures are in `tools/pictures/out/web/`. Copy them to `img/` when they look right.

`python3 tools/pictures/figures.py` writes the same pets, keys, rank boxes and the GearCoin into `index.html` as small texts. The page builds the moving 3D figures from them. Run it after a change in one of the scripts above.

`tools/pictures/film.py` joins camera flights (single pictures) to the film on the first screen. The photos and the flights are made from the city of the server. The city files and their scripts are not in this repository.

`node tools/pictures/share.js` makes `img/share.jpg`, the picture under a shared link. It needs Node with Playwright.

## Thanks

Icons: [Lucide](https://lucide.dev) (ISC licence) and [Simple Icons](https://simpleicons.org) (CC0). Fonts: Google Fonts.

NOT AN OFFICIAL MINECRAFT SERVICE. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.
