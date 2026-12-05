# Sum up 4 December's world news in one image

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/MARUGAMIII/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/MARUGAMIII/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A one-page newspaper for **Friday, 4 December 2026** — drawn entirely by
code. `main.py` (Python 3.13, standard library only) paints a 1024x1024
front page called **THE WORLD TODAY** and writes it to `entry.png`. No
network, no fonts on disk, no third-party packages: the text is set with a
built-in 5x7 bitmap font and the PNG is encoded by hand with `zlib`.

## The day in one page

- **Lead — Gaza:** about 500 international troops are planned to arrive in
  Gaza within 60 days as part of an International Stabilisation Force; a US
  general outlined the deployment plan.
- **Venezuela:** opposition leader Edmundo González Urrutia, 77, lands in
  Venezuela after two years of exile in Spain, greeted by crowds chanting
  "elections now" beside Nobel laureate María Corina Machado, after Maduro
  was removed from power.
- **United States:** Nvidia chief Jensen Huang faces bipartisan Senate
  questions in his first televised hearing since the "Megaspeed affair",
  admitting Nvidia chips were smuggled to China and had helped train
  Chinese satellite AI used by Iran.
- **Ukraine:** Russian strikes kill more civilians; a drone damages
  Germany's embassy in Kyiv, killing National Opera bassist Oleksandr
  Melnyk. Berlin summons Russia's envoy and pledges more IRIS-T air
  defence missiles.
- **The Gulf:** attacks near Oman's Musandam Peninsula climb and maritime
  risk rises, yet Brent falls $2.39 to $92.94 a barrel and WTI $2.63 to
  $84.36 as stocks build and US output hits a record.
- **Washington:** Donald Trump signs a bipartisan permitting overhaul into
  law and uses the event to promote the Keystone XL pipeline.
- **Space:** the Gaia telescope releases the most detailed map of the
  Milky Way yet, with thousands of exoplanet candidates and 23 dormant
  black holes.
- **Markets:** Bitcoin breaks historic support in its steepest daily fall
  in four years, while long-term holders accumulate at levels not seen
  since the collapse of FTX.
- **Europe:** EU states agree a solidarity pool of 30,000 relocations or
  €600 million for 2027, below the Commission's proposal of 35,000 /
  €700 million.
- **Europe / Tech:** Vučić's party will boycott Serbia's 27 December
  presidential vote; DoorDash confirms attackers used automated AI tools
  in a November intrusion that exposed customer contact and delivery data.

Sources are listed in [SOURCES.md](SOURCES.md).

## Run it

```sh
python3 main.py            # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

Two runs produce byte-identical output: fixed palette, fixed layout, fixed
compression, no clock and no randomness.

## Files

- `main.py` — the whole program: canvas, bitmap font, pictograms, page
  layout and PNG encoder.
- `entry.png` — the rendered front page (1024x1024, under 1 MiB).
- `SOURCES.md` — the news sources behind every story.
- `LICENSE` — MIT.

## Competition

make.fun bounty **news-image-20261204** — "Sum up 4 December's world
news in one image". Entries close 6 December 2026, results 20 December
2026.
