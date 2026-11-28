# Turn a long stream into ready-to-post clips with Claude Code

This is the exact setup from the reel: one message to Claude Code, and it turns a stream into vertical clips with captions and a title for each one.

## Before you start
- **Only clip streamers who allow it.** Many big streamers run clipping campaigns that pay per view. Join the campaign first and follow its rules (which channels, music, captions).
- You need: Claude Code, `ffmpeg`, and Python. On a Mac with Apple silicon, install `mlx-whisper` (`pip install mlx-whisper`). On other machines use `faster-whisper` and tell Claude Code in the message.
- Download the stream you're allowed to clip into an empty folder (for example with `yt-dlp`).

## Step 1: open Claude Code in that folder and send this

```
This folder has a [N]-hour stream: stream.mp4.

Listen to the whole thing and find every moment where the streamer loses it: screaming, hype, crazy reactions. Rank them, best first.

Cut each one into a vertical 9:16 clip (15 to 40 seconds) that shows the gameplay and their face, with burned-in captions. Then write a short, scroll-stopping title for every clip.

Put the clips in clips/ and the titles in titles.md. For transcription, use mlx-whisper.
```

Change `[N]` and the file name to yours. A 6-hour stream took about 45 minutes on a MacBook, most of it transcription.

## Step 2: check the clips
- Open `titles.md`: every clip, its time in the stream, its title, and what happens.
- Watch each clip before posting. Delete any where the moment doesn't land.

## What Claude Code built in our run (in `scripts/`)
These are the scripts it wrote for a 6-hour IShowSpeed GTA 6 stream, kept so you can see how it works:
- `extract.sh`: pulls the audio out of the stream.
- `transcribe.py`: transcribes it in 20-minute chunks with word timings.
- `loudness.py`: scores every second by how much louder it is than the minutes around it (screams stand out, loud game sections don't).
- `score.py` and `make_list.py`: combine loudness, shouted words and hype phrases into a ranked list of moments.
- `render.py` and `render_all.sh`: cut each moment to 9:16 (face cam on top, gameplay below) with captions.

You don't need to run these by hand: the message above makes Claude Code write its own for your stream.

Want this built for your business? Reply BUILD.
