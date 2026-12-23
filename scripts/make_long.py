"""Turn an episode file into a long video, one chapter at a time. Everything runs on this computer.

    python make_long.py check  episode.json
    python make_long.py stills episode.json                     one picture per beat, one sheet per chapter
    python make_long.py film   episode.json --draft -o draft.mp4    half size, quick look
    python make_long.py film   episode.json --voices voices -o episode.mp4

"voices" is a folder with chapter-1.wav, chapter-2.wav and so on. Finished chapters are kept in a folder next to the
film. Stop at any time and run the same line again: only new or changed chapters are drawn. Delete the folder at the end.
"""
import argparse
import hashlib
import math
import pathlib
import shutil
import subprocess
import sys

import json
import make_short as ms


def clock(seconds):
    seconds = int(seconds)
    hours, rest = divmod(seconds, 3600)
    return (f"{hours}:{rest // 60:02d}" if hours else f"{rest // 60}") + f":{rest % 60:02d}"


def load(path):
    try:
        episode = json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))
    except OSError as problem:
        sys.exit(f"cannot read the episode: {problem}")
    except json.JSONDecodeError as problem:
        sys.exit(f"{path} is not valid JSON, line {problem.lineno}: {problem.msg}")
    chapters = episode.get("chapters") if isinstance(episode, dict) else None
    if not isinstance(chapters, list) or not chapters:
        sys.exit('the episode needs a "chapters" list')
    beats, spans = [], []
    for n, chapter in enumerate(chapters, 1):
        if not isinstance(chapter, dict) or not chapter.get("title") or not chapter.get("beats"):
            sys.exit(f'chapter {n} needs a "title" and "beats"')
        start = len(beats)
        for i, beat in enumerate(chapter["beats"], 1):
            if not isinstance(beat, dict) or not (beat.get("say") or beat.get("sec")):
                sys.exit(f'chapter {n}, beat {i} needs "say" or "sec"')
            beats.append(dict(beat))
        if n > 1:
            beats[start].setdefault("chapter", chapter["title"])
        spans.append((start, len(beats)))
    story = {k: v for k, v in episode.items() if k != "chapters"}
    story["beats"] = beats
    story.setdefault("format", "16:9")
    if story["format"] not in ms.SIZES:
        sys.exit('"format" is one of ' + ", ".join(ms.SIZES))
    return story, chapters, spans


def main():
    ask = argparse.ArgumentParser(description="Episode file to long video.")
    ask.add_argument("job", choices=["check", "stills", "film"])
    ask.add_argument("episode")
    ask.add_argument("--voices", help="folder with chapter-1.wav, chapter-2.wav ...")
    ask.add_argument("--music")
    ask.add_argument("-o", "--out")
    ask.add_argument("--draft", action="store_true")
    ask.add_argument("--gpu", action="store_true")
    got = ask.parse_args()
    ms.GPU = got.gpu
    if got.draft:
        ms.FPS, ms.DRAFT = 15, True
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"{tool} is not installed or not on the PATH")
    if got.music and not pathlib.Path(got.music).is_file():
        sys.exit(f"file not found: {got.music}")
    story, chapters, spans = load(got.episode)
    base = pathlib.Path(got.out) if got.out else pathlib.Path(got.episode).with_suffix(".mp4")
    voices, secs = [], []
    for n, (a, b) in enumerate(spans, 1):
        voice = None
        if got.voices:
            found = [p for e in ("wav", "mp3", "m4a") if (p := pathlib.Path(got.voices) / f"chapter-{n}.{e}").is_file()]
            if not found:
                sys.exit(f"no chapter-{n}.wav, .mp3 or .m4a in {got.voices}")
            voice = str(found[0])
        voices.append(voice)
        # chapters are cut on whole frames, so sound and picture stay together in a long film
        part = ms.lengths({"beats": story["beats"][a:b]}, voice)
        part[-1] += math.ceil(sum(part) * ms.FPS) / ms.FPS - sum(part)
        secs += part
    starts = [sum(secs[:a]) for a, _ in spans]
    total = sum(secs)
    print("Chapters for the description:")
    lines = [f"{clock(s)} {c['title']}" for s, c in zip(starts, chapters)]
    print("\n".join(lines))
    print(f"{len(chapters)} chapters, {len(secs)} beats, {clock(total)} long")
    for n, (a, b) in enumerate(spans, 1):
        for note in ms.warn({"beats": story["beats"][a:b]}):
            if not note.startswith("the first line"):
                print(f"NOTE chapter {n}, {note}")
        if sum(secs[a:b]) > 150:
            print(f"NOTE chapter {n} runs {clock(sum(secs[a:b]))}, split it or cut it")
    stage = ms.Stage(story, secs)
    marks = [sum(secs[:i]) + secs[i] * 0.8 for i in range(len(secs))]
    if got.job != "film":
        for n, (a, b) in enumerate(spans, 1):
            pictures = [stage.shot(m) for m in marks[a:b]]
            if got.job == "stills":
                ms.sheet(pictures, base.with_name(f"{base.stem}_chapter{n}_stills.jpg"), 3)
        stage.close()
        print("OK")
        return

    folder = base.with_name(base.stem + "_chapters")
    folder.mkdir(parents=True, exist_ok=True)
    engine = b"".join(p.read_bytes() for p in sorted(ms.ENGINE.glob("*.js")))
    parts = []
    for n, (a, b) in enumerate(spans, 1):
        first, last = round(starts[n - 1] * ms.FPS), round((starts[n - 1] + sum(secs[a:b])) * ms.FPS)
        # a chapter depends on everything built before it, never on what comes after
        stamp = hashlib.sha256(engine + json.dumps([{k: v for k, v in story.items() if k != "beats"}, story["beats"][:b],
                                                    secs[:b], n == len(spans), ms.FPS, ms.DRAFT]).encode())
        if voices[n - 1]:
            stamp.update(pathlib.Path(voices[n - 1]).read_bytes())
        part, note = folder / f"chapter-{n}.mp4", folder / f"chapter-{n}.txt"
        parts.append(part)
        if part.is_file() and note.is_file() and note.read_text() == stamp.hexdigest():
            print(f"chapter {n} is already drawn")
            continue
        note.unlink(missing_ok=True)
        sound = ["-i", voices[n - 1]] if voices[n - 1] else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        pipe = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(ms.FPS),
                                 "-i", "-", *sound, "-af", "aresample=48000,aformat=channel_layouts=stereo,apad",
                                 "-map", "0:v", "-map", "1:a", "-t", f"{(last - first) / ms.FPS:.5f}", "-c:v", "libx264",
                                 "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a",
                                 "192k", str(part)], stdin=subprocess.PIPE)
        keep, look = [], max(1, (last - first) // 12)
        try:
            for frame in range(first, last):
                data = stage.shot(frame / ms.FPS)
                pipe.stdin.write(data)
                if (frame - first) % look == look // 2:
                    keep.append(data)
            pipe.stdin.close()
        except (BrokenPipeError, OSError):
            stage.stop(f"ffmpeg stopped in chapter {n}")
        if pipe.wait():
            stage.stop(f"ffmpeg could not write chapter {n}")
        ms.sheet(keep, folder / f"chapter-{n}_sheet.jpg", 3)
        note.write_text(stamp.hexdigest())
        print(f"chapter {n} of {len(spans)} drawn, {clock(starts[n - 1] + sum(secs[a:b]))} of {clock(total)}", flush=True)
    stage.close()
    listing = folder / "list.txt"
    listing.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
    command = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing)]
    if got.music:
        command += ["-stream_loop", "-1", "-i", got.music, "-filter_complex",
                    "[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.1[m];"
                    "[0:a][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]", "-map", "0:v", "-map", "[a]"]
    command += ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(base)]
    ms.run(command)
    base.with_name(base.stem + "_chapters.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{base}  {clock(total)}\nLook at every sheet in {folder} before you share it")


if __name__ == "__main__":
    main()
