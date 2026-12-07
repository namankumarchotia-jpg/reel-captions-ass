# reel-captions-ass

Word-level karaoke captions for short-form video, from Whisper word
timestamps. Give it a list of `{"word", "start", "end"}` dicts — the
format faster-whisper produces — and it writes a `.ass` file (karaoke
`\k` timing) and a `.srt` file. Pure Python, no dependencies, no
network, no API keys. ffmpeg is only needed if you burn the captions
into a video.

## What it does

If you make Instagram Reels, TikToks, or YouTube Shorts and you want
word-by-word karaoke captions — the kind where each word lights up as
it is spoken — this is the tool that turns Whisper word timestamps
into `.ass` subtitles. It takes the word timings that faster-whisper
or WhisperX gives you and produces ready-to-use caption files: a
karaoke `.ass` file with per-word timing, and a plain `.srt` file for
platforms and editors that only take SRT. You can also burn captions
into a video with ffmpeg, using the `--burn` flag on the command line.

It is a subtitle generator for short-form video, not a transcriber:
you bring the transcription, it does the caption formatting.

## Who it is for

- Creators posting Reels, TikToks, and Shorts who want auto captions
  that look like the big finance and motivation pages, without paying
  for a caption app.
- Editors who already transcribe with Whisper or faster-whisper and
  need a simple way to turn those word timestamps into `.ass` or
  `.srt` subtitles for CapCut, Premiere, or ffmpeg.
- Anyone building a reel pipeline in Python who wants a small,
  dependency-free caption step they can call from code or the CLI.

## Why this exists

Most caption tools either charge a subscription, need an account, or
only export plain subtitles with no word timing. This package does one
job: word-level karaoke captions for short-form video, in five styles
— `pop`, `karaoke`, `hormozi`, `clean`, and `dead-deeds` — with
nothing to install beyond Python itself and nothing phoning home.

## Install

Not on PyPI yet — install from GitHub:

```bash
pip install git+https://github.com/namankumarchotia-jpg/reel-captions-ass.git
```

## Example (10 lines)

```python
from reel_captions_ass import build_ass, build_srt, write_captions

words = [
    {"word": "Hello", "start": 0.0, "end": 0.4},
    {"word": "world", "start": 0.4, "end": 0.8},
    {"word": "this", "start": 0.8, "end": 1.0},
    {"word": "is", "start": 1.0, "end": 1.2},
    {"word": "a", "start": 1.2, "end": 1.3},
    {"word": "reel.", "start": 1.3, "end": 1.7},
]

ass = build_ass(words, style="pop")   # karaoke .ass text
srt = build_srt(words)                # plain .srt text
write_captions(words, "out/", style="pop")  # writes out/captions.ass + .srt
```

Or from the command line, with a JSON file of word timestamps:

```bash
reel-captions-ass words.json --style pop --out out/
reel-captions-ass words.json --out out/ --quiet  # write files without success messages
reel-captions-ass words.json --style hormozi --out out/ --burn video.mp4
```

### Set the number of words per caption

Use `--words-per-line 5` to group up to five words in each ASS or SRT caption
event. Punctuation can end an event sooner. The default is three words.

```bash
reel-captions-ass words.json --style pop --out out/ --words-per-line 5
```

## Styles

| Style | Look |
|---|---|
| `pop` (default) | Big white word, yellow highlight on the spoken word |
| `karaoke` | Classic karaoke: the spoken word fills with colour left-to-right |
| `hormozi` | Huge bold white, black outline. Maximum punch |
| `clean` | Small white, no highlight. Calm and unobtrusive |
| `dead-deeds` | Short phrases, no karaoke highlight. On-screen text only, not a transcript |

Words are grouped 3 per caption event by default (`words_per_line=3`);
a word ending in `. , ! ? ;` closes the line early, at a natural breath.

## What it does not do

- No transcription. Bring your own word timestamps (faster-whisper,
  WhisperX, or anything that produces `{"word", "start", "end"}`).
- No video rendering. It writes subtitle files; ffmpeg burns them in
  (`burn_captions`, or `--burn` on the CLI).
- No network, no keys, no accounts.

## Optional caption checker

```python
from reel_captions_ass import check_caption

check_caption("1. do this\n2. do that")  # ["caption has a numbered list"]
check_caption("just a plain line")       # []
```

This is a style opinion (no numbered lists, no colon headings, at
most one hashtag, no AI-sounding phrases). Pass your own `banned`
list, or `[]` to skip the phrase check.

## Edit presets

`EDIT_PRESETS` in `reel_captions_ass.styles` holds four whole-edit
presets — phonk, cinematic, clean, hype — each with fonts, colours,
caption style, transitions, pacing and music mood. They are reference
presets for an edit, not needed to generate captions.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Good first issues are
labelled `good first issue`.

## Licence

MIT. See [LICENSE](LICENSE).
