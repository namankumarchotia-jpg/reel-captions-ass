"""Style tables for reel-captions-ass.

Two levels, kept separate:

- ``STYLES`` / caption styles: how the words themselves look
  (font, size, colours). These are what :func:`build_ass` uses.
- ``EDIT_PRESETS``: whole-edit presets (fonts, colours, caption
  style, transitions, pacing, music mood). These are reference
  presets for an edit, not needed to generate captions.
"""

from .captions import STYLES  # noqa: F401  (re-exported for convenience)

STYLE_DESCRIPTIONS = {
    "pop": "Big white word, yellow highlight on the spoken word. The default.",
    "karaoke": "Classic karaoke: the spoken word fills with colour left-to-right.",
    "hormozi": "Huge bold white, black outline. Maximum punch.",
    "clean": "Small white, no highlight. Calm and unobtrusive.",
    "dead-deeds": "Short phrases, no karaoke highlight. On-screen text only, "
                   "not a transcript — one short phrase per cut.",
}

EDIT_PRESETS = {
    "phonk": {
        "name": "Phonk",
        "fonts": {"heading": "DejaVu Sans Bold", "body": "DejaVu Sans"},
        "colours": {"text": "#FFFFFF", "highlight": "#FFD21F",
                    "background": "#0D0D0D", "accent": "#FFFFFF"},
        "caption_style": "pop", "transitions": ["hard-cut", "zoom-punch"],
        "pacing": "fast, cuts on the beat",
        "music_mood": "dark, driving, night",
        "music_bpm": [130, 150],
        "description": "Dark, driving, night-city energy. Cuts on the "
                       "beat, big punchy captions, bass-heavy track."},
    "cinematic": {
        "name": "Cinematic",
        "fonts": {"heading": "DejaVu Serif", "body": "DejaVu Sans"},
        "colours": {"text": "#FFFFFF", "highlight": "#FFFFFF",
                    "background": "#111111", "accent": "#C9A96A"},
        "caption_style": "clean", "transitions": ["crossfade", "slow-push"],
        "pacing": "slow, let shots breathe",
        "music_mood": "emotional, wide, filmic",
        "music_bpm": [70, 100],
        "description": "Filmic and emotional. Slow pushes, quiet captions, "
                       "orchestral or ambient score."},
    "clean": {
        "name": "Clean",
        "fonts": {"heading": "DejaVu Sans", "body": "DejaVu Sans"},
        "colours": {"text": "#111111", "highlight": "#111111",
                    "background": "#FFFFFF", "accent": "#111111"},
        "caption_style": "clean", "transitions": ["cut"],
        "pacing": "steady, one idea per cut",
        "music_mood": "calm, clear, uncluttered",
        "music_bpm": [90, 120],
        "description": "Plain and clear. Black text on white, small "
                       "captions, nothing decorative."},
    "hype": {
        "name": "Hype",
        "fonts": {"heading": "DejaVu Sans Bold", "body": "DejaVu Sans Bold"},
        "colours": {"text": "#FFFFFF", "highlight": "#FFE600",
                    "background": "#000000", "accent": "#FFFFFF"},
        "caption_style": "hormozi",
        "transitions": ["hard-cut", "flash", "zoom-punch"],
        "pacing": "very fast, every beat is a cut",
        "music_mood": "upbeat, punchy, loud",
        "music_bpm": [120, 140],
        "description": "Maximum energy. Huge captions, cuts on every "
                       "beat, flashes on the hits."},
    "documentary": {
        "name": "Documentary",
        "fonts": {"heading": "DejaVu Serif", "body": "DejaVu Sans"},
        "colours": {"text": "#E8E4DB", "highlight": "#D1C4A8",
                    "background": "#252824", "accent": "#839183"},
        "caption_style": "clean", "transitions": ["cut", "crossfade"],
        "pacing": "slow, hold on the subject",
        "music_mood": "quiet, reflective, understated",
        "music_bpm": [60, 85],
        "description": "Serif headings and muted colours. Give interviews "
                       "and observational shots room to breathe."},
}


def describe_style(style):
    """One-line description of a caption style, or ``None`` if unknown."""
    return STYLE_DESCRIPTIONS.get(style)
