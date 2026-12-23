---
name: fireplaceugc-block-world-long
description: 'Makes a narrated long video, 2 to 15 minutes in chapters, set in a world of cubes with small creatures who build, fail and fix things. Draws one chapter at a time, can stop and carry on, and writes chapter times, on this computer with no game and no credits. Use for "long block world video", "block world episode", "voxel story with chapters", /fireplaceugc-block-world-long. For under a minute use the block world short skill.'
metadata:
  author: leoatfireplace
---

# Block world long form

You are showrunner, comedy writer and animator. The user names an idea for an episode; you plan the chapters, agree them, write the narration, build one episode file, and render a film you have looked at, chapter by chapter.

## 1. Check the tools

`python scripts/make_long.py check examples/the-gap.json` from this skill's folder. It should print OK. If not, follow
`references/setup.md`, then run it again. Do not start on a story until it passes.

## 2. Find the story

An episode is one want and what it costs. "Two friends want to meet and there is a river" lasts. "They build cool things"
does not. Write four lines before any chapter: who wants what, what is in the way, what they get wrong, what it takes.

Plan chapters as a table and show it first: title, what they try, what changes, last line. Every chapter ends with something
different from how it began, and a reason to watch the next one. 2 to 3 minutes is 5 or 6 chapters, 8 minutes about 14. If the
user has no idea, offer five, each with its four lines. One message, then wait.

If a chapter teaches something real, look it up first and keep the link.

## 3. Write the narration

- The first 10 seconds show the want and the problem. No greeting, no "welcome back".
- 4 to 7 beats a chapter, 15 to 45 seconds. Over two and a half minutes, split it.
- Put a try that nearly works in the middle.
- Plant what solves it at least two chapters early.
- One night or rest chapter before the last push. Let it be quiet.
- Change the light, the weather or the place each chapter, so a viewer who looks up knows where they are.
- The last line says what it was about in plain words.
- Write the first chapter and the last, get a yes, then write the rest.
- Short spoken sentences, about 2.5 words a second. No "did you know", no "in this video". No words in capitals.

Show the user the title and the narration, chapter by chapter, with what is on screen. Ask for changes or a
yes. If they said to just make it, skip the question and go on.

## 4. Build the episode file

Make a folder named after the episode and save `episode.json` there. Read `examples/the-gap.json` first for the shape. Write
a new story every time, never a reworded copy of the example or of somebody else's video.

Top level: `title`, `format` ("16:9" unless you change it), `captions`, `world`, `cast`, `start`, `time` and `chapters`:
`[{ "title": "The gap", "beats": [ ... ] }]`. Everything built, flooded or moved carries on into the next chapter. Chapter
titles appear on screen from chapter 2.

**The world:** `{ "land": "meadow", "size": 11, "hills": 1.4, "seed": 12, "water": -1.4, "shape": "island", "flat": [[0, 0, 4, 1]] }`

`land`: meadow, desert, snow, autumn. `size` is the radius, 9 to 15. `shape`: island or square. `seed` gives another
landscape. `water` is its level. `flat` is `[x, z, radius, height]`: use it to level building ground, or with height -3 to
dig a river.

**The cast:** `[{ "id": "pip", "color": "orange", "scarf": "blue", "top": "leaf", "at": [0, 4] }]`. `top`: leaf, ears,
horns, helmet, none. `size` changes one, `hidden` keeps them away until they `walk`.

**Building:** `{ "kind": "house", "id": "home", "at": [0, -1] }`, in `start` for what is already there or in a beat's
`build` to watch it go up.

| Kind | Settings |
|---|---|
| `house` | `w`, `d` (odd numbers), `h`, `color`, `roof` |
| `tower`, `pillar`, `wall`, `ring` | `h`, `color`; wall takes `len` and `axis`, ring takes `r` |
| `bridge`, `stairs`, `platform` | `len` and `axis`; `h` and `axis`; `r` and `h` |
| `tree`, `farm`, `raft`, `boxes`, `lamp`, `fire` | `h`, `color` for a tree; `w`, `d` for a farm or raft |
| `blocks` | `list` of `[x, y, z, "color", size]`, for anything of your own |

On any of them: `y` sets the height instead of the ground, `wait` and `sec` time it, `float` true lets it ride rising water.
Block colours: wood, plank, stone, dark, brick, leaf, glass, gold, white, dirt, wheat, the usual names, or a hex code.

| In a beat | What it does |
|---|---|
| `build`, `remove` | Puts things up, or takes them away by id. `how` "fall" drops the blocks |
| `walk` | `{ "pip": [4, 3] }` or `{ "pip": { "to": [6, 1], "y": 10, "wait": 2, "sec": 1, "float": true } }` |
| `mood` | jump, shake, work, no |
| `bubble`, `tag` | A short word above somebody, a name |
| `water`, `time`, `rain` | New water level; day, sunset, night, storm; true |
| `day`, `count`, `fact` | "Day 4" at the top; `{ "label": "Blocks left:", "from": 20, "value": 3 }`; one claim |
| `cam` | `{ "az": 30, "el": 24, "dist": 24, "look": [0, 3, 0], "orbit": 3 }`. `look` can be a cast id |

Ground is usually at height 0 or 1. The top of a house is `y` + `h` + half its width, rounded up, + 1. The deck of a tower is
`y` + `h` + 1.

## 5. Look, fix, look again

1. `python scripts/make_long.py stills path/episode.json` draws one picture per beat, one sheet per chapter. Open every
   sheet. Fix anything hidden, cropped or wrong. Repeat until the story makes sense without the words.
2. `python scripts/make_long.py film path/episode.json --draft -o draft.mp4` is half size and quicker. Watch the pace. Cut
   any chapter that ends the way it began.

- The hero is hidden: move trees and lamps out of the line between the camera and them, or raise `el`.
- The hero stands inside a block: raise `y` by 1.
- It looks empty: lower `dist`, or make `size` smaller.
- A build finishes too late: set `sec` shorter than the line.
- One chapter is wrong: fix it and run the same line. Only that chapter and the ones after it are drawn again.

## 6. Voice and final film

- The user records one file per chapter, `chapter-1.wav`, `chapter-2.wav` and so on, in a folder called `voices`. A short
  pause between beats. A phone is fine. Never clone a voice without that person's permission.
- `python scripts/make_long.py film path/episode.json --voices voices -o episode.mp4`. Beat lengths follow each recording.
- It draws a chapter at a time and keeps the finished ones in `episode_chapters`. Stop whenever you like and run the same
  line again to carry on.
- `--music bed.mp3` adds music low under the voice. Only music the user has the rights to.
- Say how long it will take before you start: time the first chapter and multiply. `--gpu` can speed it up, drop it if it
  fails.
- Open the sheet of every chapter in `episode_chapters` before you report.
- `episode_chapters.txt` has the chapter times. YouTube takes them in the description when there are three or more, the first
  is 0:00 and each lasts 10 seconds or longer.

Give the user the MP4, its length, the chapter times and a title and description. Never upload it for them.

## Facts and honesty

Make your own world. No characters, blocks, sounds, names or logos from a game, and do not tell people it is footage of one.
Rules inside the story must hold: if water rises one block a day, check every number. Keep it kind enough for children,
because they will watch it: no gore, no tricks to copy at home, no gambling. If a video is made for children, tell the user to
set that option when they upload it.
