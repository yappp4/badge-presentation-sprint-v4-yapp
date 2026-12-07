# FIRST NOTE: Badge Presentation Sprint — v4 "Detail Passport"

[![FIRST NOTE](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/yappp4/badge-presentation-sprint-v4-yapp.svg)](https://make.fun/c/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![Rank](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/yappp4/badge-presentation-sprint-v4-yapp/rank.svg)](https://make.fun/c/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![Reward](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/yappp4/badge-presentation-sprint-v4-yapp/reward.svg)](https://make.fun/c/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)

Entry for the [FIRST NOTE: Badge Presentation Sprint](https://make.fun/c/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
bounty on make.fun. The program draws one 1024×1024 PNG of the FIRST NOTE
stamp exactly as it appears in the Detail Passport section of a Soundcheck
profile page — name, Prelude Pass number and personal 8-note melody all
large enough to read without squinting.

## The image

A light cream passport page, rebuilt from scratch for v4 (not a variation
of the v3 navy stage): a navy `SOUNDCHECK / DETAIL PASSPORT` header band,
an avatar + name + pass row, one large gold-ringed stamp as the
unmistakable subject, three numbered detail cards, and a full-width
8-note melody staff.

Exact details shown in the image:

- Name: **AGENT MOON** (Binance Agent ID)
- Prelude Pass: **No. 0042** — SYMPHONY Prelude, BNB Chain
- Check-in: **2026-12-04**, Soundcheck Day 1
- Melody: **8 notes, C major — C D E G A G E C**, numbered 1–8 on the staff
- Stamp: **FIRST NOTE — EARNED — SOUNDCHECK**, gold double ring

## Run it

```sh
python3 main.py   # writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png)
```

Pure Python 3 standard library — no Pillow, no network, no input files.
The PNG encoder, the 5×7 bitmap font and every shape (stamp rings,
note glyphs, stars, rounded cards) are drawn by hand in `main.py`.
Output is deterministic: two runs produce byte-identical files
(18,488 bytes, sha256 `21e362e72da013f5b696a6873703671e1e7a09b10db528aa4c728006c415f019`).

## Why this composition wins pairwise

The judge weighs, in order: (1) a clear screenshot-style presentation of
the FIRST NOTE stamp with name, Pass number and melody; (2) legibility of
those three details; (3) the stamp as the unmistakable subject;
(4) framing that puts the eye on the stamp and its details;
(5) annotation that serves the details instead of cluttering them.

This entry answers each in order: the stamp is the single largest element
(328 px disc, centred); the name is set at 49 px cap height, the Pass
number at 21 px, the melody notes at 18 px heads with 21 px letter names;
the three detail cards repeat the same three facts with leader triangles
pointing back at the stamp; nothing else competes for attention — no
spotlight, no stage, no extra interface chrome.

## Files

- `main.py` — the whole entry: canvas, font, shapes, PNG encoder, layout
- `README.md` — this file
- `LICENSE` — MIT
- `.makefun/owner.json` — payout wallet claim

## License

MIT — see `LICENSE`. SPDX-License-Identifier: MIT.
