# otokanna (音カンナ)

[日本語](README.md)

**Removes the shrill, ringing tones from songs made with Suno, and leaves the timbre as untouched as possible.**

*Otokanna* means "sound plane", after the *kanna*, the Japanese wood plane that shaves off only what sticks out.

## How to use it: let your agent read this

If you have an AI agent that can run programs on your computer, such as Claude Code or Codex, paste this:

```
https://github.com/bito999p-ctrl/otokanna
Read this and run otokanna on this song: (path to your song file)
```

The agent does the setup and the processing. When it is done, compare the result with the original and tell the agent
what you hear, for example "still too shrill" or "it got dull". It will run the tool again with a different strength.

Your original file is never changed. A chat-only AI may not be able to run it.

> **For agents**: the steps are in [AGENTS.en.md](AGENTS.en.md). Read that first.
> Raw text: https://raw.githubusercontent.com/bito999p-ctrl/otokanna/main/AGENTS.en.md

## What does it do?

Songs made with Suno can have thin tones high up that ring all the time and sound shrill or hissy.
Otokanna finds those tones and lowers only them.
**They can remain in v6.1 songs too, so we recommend it for those as well.**

For each song it draws a smooth line over the 8–16 kHz spectrum and pulls what rises above the line down to the line.
By default it takes only the tones lined up on multiples of 50 Hz, which are common in Suno songs, and it leaves the stereo width (the difference between left and right) untouched. If it still hurts, choose `--more`: it lowers every narrow tone above the line.
It is not an EQ that lowers the whole top end, so the tone colour changes little and the song is less likely to get dull.
Where the original is quiet it subtracts nothing, which keeps hiss from smearing into the gaps around drum hits.

## Running it yourself

1. Install [Python 3](https://www.python.org/downloads/) (on Windows, tick "Add python.exe to PATH").
2. **[Download the Zip](https://github.com/bito999p-ctrl/otokanna/archive/refs/heads/main.zip)**, unzip it, and in that folder run
   `python -m pip install -r requirements.txt` (first time only).
3. On Windows, drop your song onto `drop_wav_here.bat` (or `drop_wav_here_more.bat` to take more). Several files at once are fine. If a file name contains `&`, rename it first.
   From the command line: `python otokanna.py song.wav`

It reads WAV, FLAC and MP3, and writes `song_clean.wav` (`song_clean_more.wav` with `--more`, both 32-bit float) next to the original. Running it again overwrites that file.
A 4-minute song takes about 2 minutes, depending on your computer.

On a Mac, type `python3` instead of `python`. It has only been tested on Windows 11, not yet on Mac or Linux.

Messages are in Japanese on a Japanese system and in English everywhere else. Add `--lang en` or `--lang ja` to choose.

### Strength

| When | Command |
|---|---|
| Still shrill or hissy | `python otokanna.py song.wav --more` |
| Even then it still bothers you | `python otokanna.py song.wav --more --line-db -2` |
| Too dull, it took too much | `python otokanna.py song.wav --line-db 2` |
| 60% of the effect | `python otokanna.py song.wav --amount 0.6` |

A line such as `Suno-type tones sticking out: 38 -> 1` is a count, not a score for how good it sounds. It is measured on left and right added together, so thin tones left only in the stereo width are not counted. Compare with the original and decide by ear.

## Where it goes in your chain

At the very start of mastering, on the stereo mix. If you split the song into stems, run it before that.

## What it does not fix

- Sounds that sting only for a moment, such as cymbals or "s" sounds (use a de-esser for those)
- Songs whose speed or pitch was changed later: the normal mode may miss them, so try `--more`
- Anything below 8 kHz or above 16.4 kHz
- Live recordings and music you programmed yourself normally do not need it

## License

[MIT License](LICENSE.txt). It is free. You may use it on songs you sell and on mastering work for others, and you may change and share it.
Include `LICENSE.txt` when you pass it on. There is no warranty. You do not need to credit it on songs you process.
