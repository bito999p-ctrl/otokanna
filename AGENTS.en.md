# otokanna: steps for AI agents

[日本語](AGENTS.md)

This tool lowers only the thin, shrill tones that ring constantly in songs made with Suno. It affects the timbre as little as possible.
When your user asks you to run otokanna on a song, follow these steps in order. Reply in the user's language.

## 1. Set up (first time only)

1. If you do not have this folder, get it:
   `git clone https://github.com/bito999p-ctrl/otokanna.git`
   Without git, unzip https://github.com/bito999p-ctrl/otokanna/archive/refs/heads/main.zip
2. Check that Python 3 is installed. If it is not, ask the user before installing it.
3. Make a virtual environment inside this folder.
   - Windows: `python -m venv .venv`, then `.venv\Scripts\python -m pip install -r requirements.txt`
   - Mac / Linux: `python3 -m venv .venv`, then `.venv/bin/python -m pip install -r requirements.txt`

Below, `PY` means the python in that `.venv`.

## 2. Run it

```
PY otokanna.py "song.wav" "song_clean.wav" --lang en
```

- Start with this normal mode. It lowers only the tones on multiples of 50 Hz that are common in Suno songs and leaves the stereo width untouched, so the timbre changes least. `--more` lowers every narrow tone above the line.
- Input: WAV, FLAC or MP3. Output: 32-bit float WAV. The original file is not changed.
- **An existing output file with the same name is overwritten.** Check first, and use another name such as `song_clean2.wav` if there is one.
- A 4-minute song takes about 2 minutes. Do not stop it halfway.
- `--lang` takes `en` or `ja`. Without it, the messages follow the system language.
- If non-English file names look garbled on Windows, set the environment variable `PYTHONUTF8=1`.
- If you do not know which song to process, ask. It is meant for the stereo mix of a song made with Suno (v6.1 songs included). Run it before stem separation or mastering.

## 3. Report

- Briefly say where the new file is, and give the line `Suno-type tones sticking out: N -> N / others: N -> N`. In normal mode the "others" stay, and may even rise a little. That is not a failure.
- It is measured on left and right added together, so thin tones left only in the stereo width (left minus right) are not counted.
- That is a count, not a score for how good it sounds. You have not heard the song, so do not say it sounds better.
- Ask the user to compare it with the original and tell you what they hear.

## 4. Run it again to match what they hear

Always start again from the **original file**. Never process a `_clean.wav` a second time.

| The user says | Add |
|---|---|
| Still shrill or hissy | `--more` (write to a separate file such as `song_clean_more.wav`) |
| Still bothers them with `--more` | `--more --line-db -2` |
| Too dull or flat, it took too much | Drop `--more` if you used it; otherwise `--line-db 2` |
| A bit weaker, more natural | `--amount 0.6` |

With `--line-db 2` the count may hardly go down. That is not a failure: the count uses the same +2 dB threshold. Go by the "overall 8-16 kHz change" and the user's ears.

This tool cannot fix cymbals or "s" sounds that sting for a moment, or anything below 8 kHz or above 16.4 kHz.
Say so, and do not try to hide it by running the tool harder. Live recordings and programmed music normally do not need it.

It has only been tested on Windows 11. If it does not work on Mac or Linux, tell the user so.
