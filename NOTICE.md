# Notices

The skills in this repo are MIT (see `LICENSE`). These parts come from other people and keep their own licences.

## Fonts

| Font | Licence | Copyright | Files |
|---|---|---|---|
| Anton | OFL-1.1 | Copyright 2020 The Anton Project Authors (https://github.com/googlefonts/AntonFont.git) | Anton-Regular.ttf |
| Archivo | OFL-1.1 | Copyright 2020 The Archivo Project Authors (https://github.com/Omnibus-Type/Archivo) | Archivo-Variable.ttf, EchoHeavy.ttf, EchoLead.ttf, EchoText.ttf |
| Bebas Neue | OFL-1.1 | Copyright 2019 The Bebas Neue Project Authors (https://github.com/dharmatype/Bebas-Neue) | BebasNeue-Regular.ttf |
| Caveat | OFL-1.1 | Copyright 2014 The Caveat Project Authors (https://github.com/googlefonts/caveat) | Caveat-400-latin.woff2, Caveat-700-latin.woff2 |
| Cormorant Garamond | OFL-1.1 | Copyright 2015 The Cormorant Project Authors (github.com/CatharsisFonts/Cormorant) | CormorantGaramond-Var.ttf |
| DM Mono | OFL-1.1 | Copyright 2020 The DM Mono Project Authors (https://www.github.com/googlefonts/dm-mono) | DMMono-Medium.ttf |
| Dekko | OFL-1.1 | Copyright (c) 2000, Modular Infotech, Pune, INDIA. Latin Portions added 2014 by Eben Sorkin Sorkin Type Co, Boston MA, USA | Dekko-Regular.ttf |
| Fraunces | OFL-1.1 | Copyright 2020 The Fraunces Project Authors (github.com/undercasetype/Fraunces) | Fraunces-Italic.woff2 |
| Geist | OFL-1.1 | Copyright 2024 The Geist Project Authors (https://github.com/vercel/geist-font) | Geist-var.woff2 |
| Geist Mono | OFL-1.1 | Copyright 2024 The Geist Project Authors (https://github.com/vercel/geist-font.git) | GeistMono-Regular.ttf, geist-mono-latin.woff2 |
| Inter | OFL-1.1 | Copyright 2016 The Inter Project Authors (https://github.com/rsms/inter) | Inter-Variable.ttf |
| Inter Tight | OFL-1.1 | Copyright 2022 The Inter Project Authors (https://github.com/rsms/inter-tight) | InterTight-Italic-Var.ttf, InterTight-Variable.ttf |
| JetBrains Mono | OFL-1.1 | Copyright 2020 The JetBrains Mono Project Authors (https://github.com/JetBrains/JetBrainsMono) | JetBrainsMono-Bold.ttf, JetBrainsMono-Regular.ttf |
| Kaushan Script | OFL-1.1 | Copyright (c) 2011, Pablo Impallari (www.impallari.com),
Copyright (c) 2011, Igino Marini. (www.ikern.com),
w | KaushanScript-Regular.ttf |
| League Gothic | OFL-1.1 | Copyright 2020 The League Gothic Project Authors (https://github.com/theleagueof/league-gothic) | LeagueGothic-Var.ttf, LeagueGothic.ttf |
| Lora | OFL-1.1 | Copyright 2011 The Lora Project Authors (https://github.com/cyrealtype/Lora-Cyrillic), with Reserved Font Name "Lora". | Lora-Italic.ttf |
| Nothing You Could Do | OFL-1.1 | Copyright (c) 2010, Kimberly Geswein (kimberlygeswein.com). | NothingYouCouldDo.ttf |
| Permanent Marker | Apache-2.0 | Copyright (c) 2010 by Font Diner, Inc. All rights reserved. | PermanentMarker-Regular.ttf |
| Playfair Display | OFL-1.1 | Copyright 2017 The Playfair Display Project Authors (https://github.com/clauseggers/Playfair-Display), with Reserved Font Name "Playfair Display". | PlayfairDisplay-Italic.woff2 |
| Poppins | OFL-1.1 | Copyright 2020 The Poppins Project Authors (https://github.com/itfoundry/Poppins) | Poppins-Black.ttf, Poppins-Bold.ttf |
| Rock Salt | Apache-2.0 | Copyright (c) 2010 by Font Diner, Inc DBA Sideshow. All rights reserved. | RockSalt-Regular.ttf |
| Six Caps | OFL-1.1 | Copyright (c) 2010 by vernon adams. All rights reserved. | SixCaps.ttf |
| Syne | OFL-1.1 | Copyright 2019 The Syne Project Authors (https://gitlab.com/bonjour-monde/fonderie/syne-typeface) | Syne-Var.ttf |
| Tinos | OFL-1.1 | Copyright 2026 The Tinos Project Authors (https://github.com/googlefonts/tinos) | Tinos-Bold.ttf, Tinos-BoldItalic.ttf, Tinos-Italic.ttf |

`EchoLead`, `EchoText` and `EchoHeavy` are modified cuts of Archivo, made for `giant-text-behind-head`.
Full texts: [`licenses/OFL-1.1.txt`](licenses/OFL-1.1.txt) and [`licenses/Apache-2.0.txt`](licenses/Apache-2.0.txt).

## Code

- `motion-toolkit/ae-motion.js` (and the copies inside a few skills) includes parts adapted from [motion-kit](https://github.com/hughminhphan/motion-kit) by Hugh Phan, a shader menu from [OpenMotion](https://github.com/Yuan-ManX/open-motion) by Yuan-ManX, and Dave Hoskins' "Hash without Sine". All MIT, texts in `skills/motion-toolkit/licenses/`.
- `long-video-to-reels/scripts/fetch_logo.py` borrows a pattern from [open-edits](https://github.com/kevinbadi/open-edits) (MIT). The short-form grammar of that skill also builds on ideas from it.
- `saas-product-demo` uses icons from [Lucide](https://lucide.dev) (ISC, with parts from Feather, MIT). The text sits beside the icons.
- [GSAP](https://gsap.com) is loaded from a CDN or installed by HyperFrames when you build. It has its own [standard licence](https://gsap.com/community/standard-license/).
- Rendering is done by [HyperFrames](https://hyperframes.heygen.com), installed separately.

## Models for Linux, WSL and Windows

Not in this repo: `install.sh` downloads them to `~/.cache/reels-edit/models` on Linux and Windows. Macs use Apple's own.

- [Robust Video Matting](https://github.com/PeterL1n/RobustVideoMatting) by Peter Lin and others, GPL-3.0: cuts out the person.
- [IS-Net](https://github.com/xuebinqin/DIS) (Apache-2.0), as converted by [rembg](https://github.com/danielgatis/rembg) (MIT): cuts out objects.
- [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet), MIT or Apache-2.0: cleans the voice.

## Sound, music and film burns

Made in code for this repo (`skills/reels-shared/tools/make_sounds.py` and `make_burns.py`, and the small sound scripts in a few skills). MIT, like the rest.

## Pictures

The sailing ship engraving in `podcast-clip-styles` (Pearson Scott Foresman) and the one dollar bill in `museum-poster-reel` are public domain, from Wikimedia Commons. The landscapes, paper, grain and flowers were made in code or Blender. The other pictures were made with AI image tools, and the people in them are not anyone.

## Logos

Product names and logos belong to their owners. They are included so a tool can be named on screen, and do not mean the owner has anything to do with this repo. Most logo files are from [Simple Icons](https://simpleicons.org).
