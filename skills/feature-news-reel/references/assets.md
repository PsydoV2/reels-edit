# Getting the real material

The explainer recreates the product's UI and shows a few real receipts. Collect both before writing scenes. Say what you will
download before you download it, use only what the user has the right to use, and log every URL and capture date in the
project's `LICENSES.txt`. Working copies go in `assets/real/` and `assets/plates/`.

## 1. The announcement, product and help pages

Open the official announcement and product page in a browser tool (a plain fetch is often refused by large sites). Read them for
facts, then run `scripts/find_media.js` in the page. It lists embedded videos, press images, the share image, and headings with
their offsets (for cropping sections out of a tall screenshot).

The help or docs article on the feature has the exact setup steps and the honest limits. Its sections make good receipt cards.

If a company publishes a launch film or demo, short clips can be used only where its terms or press kit allow it. Ask the user
before downloading any video.

## 2. Screenshots of pages

`scripts/shoot.sh out.png <url> [css-height]` takes a phone-width (1080 px) screenshot with headless Chrome. For a long article use
a tall height (9000), then crop each section:

```bash
ffmpeg -i tall.png -vf "crop=1080:1520:0:4040" assets/real/help-verify.png
```

Heading offsets from `find_media.js` are CSS px at 540 wide. In the 2x shot use `offset × 2`, and expect the page to sit 200 to
250 px lower. Crop generously, look, then tighten.

## 3. News headlines

Search for coverage, shoot a few articles and keep the 2 or 3 that come back clean. Some fail (bot checks, cookie walls, empty
pages): skip those, don't try to get round them. Crop each to the outlet name and headline. Record publication and date for the
source line.

## 4. Measuring images for zooms

```bash
ffmpeg -i press.png -vf "scale=800:-1,drawgrid=w=100:h=100:t=1:c=red@0.5" grid.png    # multiply by natW/800
```

Note where each detail sits in the image's own pixels. Those numbers go into `imgCard` regions and `hilite`. If a press image is
cut off at the edge, pick another for that beat instead of zooming into the cut.

## 5. Logos

Use the real logo for a brand you name, from its press kit or simple-icons
(`https://cdn.jsdelivr.net/npm/simple-icons@13.21.0/icons/<slug>.svg`, add `fill="#..."` for colour). Logos stay their owners'
trademarks: use them to identify the product, not to suggest a partnership.

## 6. Signed-in product screens

If the feature is behind a login, ask the user to sign in themselves in the browser, then capture each screen of the new flow.
Never type their password. Without a login, use the company's own demo and help screenshots, and say so in the report. Keep
private data (names, emails, account ids) out of the picture.

## 7. What to write down for the rebuild

Per screen: labels and button wording (exact), field order, colours (sample the pixels), corner radii, spacing, type sizes and
icons. Rebuild only what the script names. Leave the rest of the UI quiet, so the eye goes to the step being said.
