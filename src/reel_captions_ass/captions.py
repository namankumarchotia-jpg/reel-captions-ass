"""Word-level karaoke captions from word timestamps.

Input is a list of word dicts in faster-whisper format::

    [{"word": "Hello", "start": 0.0, "end": 0.4}, ...]

Output is an ``.ass`` file (karaoke ``\\k`` timing, one Dialogue line
per group of words) and an ``.srt`` file. No ffmpeg is needed to
generate the files; ffmpeg is only needed to burn them into a video
(see :func:`burn_captions`).

Styles (see :mod:`reel_captions_ass.styles` for descriptions):

- ``pop`` — big white word, yellow highlight on the spoken word
- ``karaoke`` — classic karaoke: the spoken word fills left-to-right
- ``hormozi`` — huge bold white, black outline
- ``clean`` — small white, no highlight, calm
- ``dead-deeds`` — short phrases, no karaoke highlight, on-screen
  text only (not a transcript)
- ``neon`` — bold white captions with a bright green karaoke highlight
"""

import subprocess
from pathlib import Path

STYLES = {
    "pop": {"font": "DejaVu Sans", "size": 72, "primary": "&H00FFFFFF",
            "highlight": "&H0000CCFF", "outline": "&H00000000",
            "back": "&H80000000", "bold": -1},
    "karaoke": {"font": "DejaVu Sans", "size": 64, "primary": "&H00FFFFFF",
                "highlight": "&H0000FFFF", "outline": "&H00000000",
                "back": "&H80000000", "bold": -1},
    "hormozi": {"font": "DejaVu Sans", "size": 96, "primary": "&H00FFFFFF",
                "highlight": "&H0000CCFF", "outline": "&H00000000",
                "back": "&H00000000", "bold": -1},
    "clean": {"font": "DejaVu Sans", "size": 48, "primary": "&H00FFFFFF",
              "highlight": "&H00FFFFFF", "outline": "&H00000000",
              "back": "&H00000000", "bold": 0},
    "dead-deeds": {"font": "DejaVu Sans", "size": 72, "primary": "&H00FFFFFF",
                   "highlight": "&H00FFFFFF", "outline": "&H00000000",
                   "back": "&H80000000", "bold": -1},
    "neon": {"font": "DejaVu Sans", "size": 72, "primary": "&H00FFFFFF",
             "highlight": "&H0014FF39", "outline": "&H00000000",
             "back": "&H80000000", "bold": -1},
}


def list_styles():
    """Return the available style names, in definition order."""
    return list(STYLES)


def _fmt(t):
    t = max(0.0, t)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    cs = int(round((t - int(t)) * 100))
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _fmt_srt(t):
    t = max(0.0, t)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    ms = int(round((t - int(t)) * 1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _esc(text):
    return text.replace("{", "").replace("}", "").replace("\\", "")


def group_words(words, words_per_line=3):
    """Group word dicts into lines of N words.

    Returns a list of ``{"start", "end", "words"}`` groups. Punctuation
    at a word end closes a line early (a natural breath).
    """
    if words_per_line < 1:
        raise ValueError("words_per_line must be at least 1")

    groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= words_per_line or (w["word"] or "").rstrip().endswith(
                (".", ",", "!", "?", ";")):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    return [{"start": g[0]["start"], "end": g[-1]["end"], "words": g}
            for g in groups]


def build_ass(words, style="pop", words_per_line=3):
    """Build an ASS karaoke document. Each word gets a ``\\k`` tag
    (centiseconds). Unknown styles fall back to ``pop``."""
    if style not in STYLES:
        style = "pop"
    s = STYLES[style]
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\n"
            "PlayResY: 1920\nWrapStyle: 0\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, "
            "SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
            "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
            "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, "
            "MarginV, Encoding\n"
            f"Style: Default,{s['font']},{s['size']},{s['primary']},"
            f"{s['highlight']},{s['outline']},{s['back']},{s['bold']},0,0,0,"
            f"100,100,0,0,1,4,0,2,60,60,300,1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, "
            "MarginR, MarginV, Effect, Text\n")
    lines = [head]
    for g in group_words(words, words_per_line):
        if style == "dead-deeds":
            # No karaoke highlight: plain short phrase.
            text = " ".join(_esc(w["word"]) for w in g["words"])
        else:
            parts = []
            for w in g["words"]:
                dur_cs = max(1, int(round((w["end"] - w["start"]) * 100)))
                parts.append("{\\k%d}%s" % (dur_cs, _esc(w["word"])))
            text = " ".join(parts)
        lines.append(
            f"Dialogue: 0,{_fmt(g['start'])},{_fmt(g['end'])},Default,,0,0,0,,{text}\n")
    return "".join(lines)


def build_srt(words, words_per_line=3):
    """Build an SRT document, one caption event per word group."""
    out = []
    for i, g in enumerate(group_words(words, words_per_line), 1):
        text = " ".join(w["word"] for w in g["words"])
        out.append(f"{i}\n{_fmt_srt(g['start'])} --> {_fmt_srt(g['end'])}\n{text}\n")
    return "\n".join(out)


def write_captions(words, out_dir, style="pop", words_per_line=3,
                   stem="captions"):
    """Write ``.ass`` + ``.srt`` files. Returns
    ``{"ass_path", "srt_path", "events"}``."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ass_path = out_dir / f"{stem}.ass"
    srt_path = out_dir / f"{stem}.srt"
    ass_path.write_text(build_ass(words, style, words_per_line), encoding="utf-8")
    srt_path.write_text(build_srt(words, words_per_line), encoding="utf-8")
    return {"ass_path": str(ass_path), "srt_path": str(srt_path),
            "events": len(group_words(words, words_per_line))}


def burn_captions(video_path, ass_path, out_path):
    """Burn an ``.ass`` file into a video with ffmpeg.

    Requires ffmpeg on PATH. Returns ``out_path``. Raises
    RuntimeError if ffmpeg fails.
    """
    ass = str(Path(ass_path).resolve()).replace(":", "\\:").replace("'", "")
    cmd = ["ffmpeg", "-y", "-i", str(video_path), "-vf",
           f"ass='{ass}'", "-c:v", "libx264", "-preset", "veryfast",
           "-pix_fmt", "yuv420p", "-c:a", "copy", str(out_path)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if r.returncode != 0 or not Path(out_path).exists():
        raise RuntimeError("caption burn-in failed: " + (r.stderr or "")[-600:])
    return str(out_path)
