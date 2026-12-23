# Block World Long Form

Give Claude an idea for an episode. It plans the chapters & draws a full widescreen film, one chapter at a time.

A Claude Code skill from [The Build Room](https://www.skool.com/the-build-room-3564).

![Four frames from the example film: Two friends, one gap](preview.jpg)

**[Download the zip](https://github.com/leoatfireplace/block-world-long-form/raw/main/download/fireplaceugc-block-world-long.zip)** or **[open the PDF guide](GUIDE.pdf)**

## Install

You need Claude Code & a paid Claude plan, Python 3.9+ and [FFmpeg](https://ffmpeg.org/download.html).

Mac or Linux

```
git clone https://github.com/leoatfireplace/block-world-long-form.git ~/.claude/skills/fireplaceugc-block-world-long
```

Windows (PowerShell)

```
git clone https://github.com/leoatfireplace/block-world-long-form.git "$HOME\.claude\skills\fireplaceugc-block-world-long"
```

No git? Download the zip, unzip it & move the `fireplaceugc-block-world-long` folder into `.claude/skills`.

Then run these one at a time:

```
pip install playwright
```

```
playwright install chromium
```

Restart Claude Code.

## Try it

```
Make a 3 minute episode about two friends & a river
```

```
Plan 6 chapters about a town that runs out of wood
```

## Good to know

- Everything is drawn on your computer. No video credits.
- It's our own world, not footage of a game.
- A long film can take an hour or more. Stop any time & run it again to carry on.
- You record the voice, one file per chapter. Leave a short pause between scenes & the cuts follow it.
- Tested on Linux, without a real voice recording. If something breaks on Windows or Mac, open an issue with the error.
- The fonts & libraries have their own licenses, listed in `LICENSES.txt`.
- Read `SKILL.md` before you install. Do that with any skill, including this one.

## More

- Lessons & help: [The Build Room on Skool](https://www.skool.com/the-build-room-3564)
- Videos: [Leo Gabriel on YouTube](https://www.youtube.com/@leogabrielnow)
