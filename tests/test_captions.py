"""Tests for reel-captions-ass.

Golden .ass files live in tests/golden/<style>.ass and are the exact
output of build_ass() for the SAMPLE words below. If you change the
ASS output on purpose, regenerate them with:
    python tests/make_golden.py
and review the diff before committing.
"""

from pathlib import Path

import pytest

from reel_captions_ass import (
    build_ass,
    build_srt,
    check_caption,
    describe_style,
    group_words,
    list_styles,
    write_captions,
)
from reel_captions_ass.captions import _esc, _fmt, _fmt_srt

SAMPLE = [
    {"word": "Hello", "start": 0.0, "end": 0.4},
    {"word": "world", "start": 0.4, "end": 0.8},
    {"word": "this", "start": 0.8, "end": 1.0},
    {"word": "is", "start": 1.0, "end": 1.2},
    {"word": "a", "start": 1.2, "end": 1.3},
    {"word": "reel.", "start": 1.3, "end": 1.7},
    {"word": "Watch", "start": 1.7, "end": 2.0},
    {"word": "it.", "start": 2.0, "end": 2.3},
]

GOLDEN = Path(__file__).parent / "golden"


def test_list_styles():
    assert list_styles() == ["pop", "karaoke", "hormozi", "clean", "dead-deeds"]
    assert describe_style("pop").startswith("Big white")
    assert describe_style("nope") is None


def test_fmt():
    assert _fmt(0) == "0:00:00.00"
    assert _fmt(61.5) == "0:01:01.50"
    assert _fmt(3661.25) == "1:01:01.25"
    assert _fmt(-1) == "0:00:00.00"
    assert _fmt_srt(61.5) == "00:01:01,500"
    assert _fmt_srt(0) == "00:00:00,000"


@pytest.mark.parametrize("time, ass, srt", [
    (-0.1, "0:00:00.00", "00:00:00,000"),
    (0.9999, "0:00:01.00", "00:00:01,000"),
    (59.9944, "0:00:59.99", "00:00:59,994"),
    (59.9994, "0:01:00.00", "00:00:59,999"),
    (59.9999, "0:01:00.00", "00:01:00,000"),
    (3599.9999, "1:00:00.00", "01:00:00,000"),
])
def test_timestamp_rounding_carries(time, ass, srt):
    assert _fmt(time) == ass
    assert _fmt_srt(time) == srt


def test_caption_events_carry_rounded_start_and_end():
    words = [{"word": "Hi", "start": 59.9999, "end": 60.9999}]
    assert "Dialogue: 0,0:01:00.00,0:01:01.00,Default" in build_ass(words)
    assert "00:01:00,000 --> 00:01:01,000" in build_srt(words)


def test_esc_strips_ass_control_chars():
    assert _esc("a{b}c\\d") == "abcd"
    assert _esc("plain") == "plain"


def test_group_words_default_three_per_line():
    groups = group_words(SAMPLE)
    assert [len(g["words"]) for g in groups] == [3, 3, 2]
    assert groups[0]["start"] == 0.0 and groups[0]["end"] == 1.0


def test_group_words_punctuation_closes_line_early():
    # "Hi," ends with a comma, so it closes the first group after 1 word;
    # "friend." then closes the second group after 2 words.
    words = [
        {"word": "Hi,", "start": 0.0, "end": 0.3},
        {"word": "there", "start": 0.3, "end": 0.6},
        {"word": "friend.", "start": 0.6, "end": 1.0},
        {"word": "More", "start": 1.0, "end": 1.2},
    ]
    groups = group_words(words, words_per_line=5)
    assert [len(g["words"]) for g in groups] == [1, 2, 1]


@pytest.mark.parametrize("words_per_line", [0, -1])
def test_group_words_rejects_non_positive_words_per_line(words_per_line):
    with pytest.raises(ValueError, match="words_per_line must be at least 1"):
        group_words(SAMPLE, words_per_line=words_per_line)


def test_group_words_empty():
    assert group_words([]) == []


def test_build_ass_has_karaoke_tags():
    ass = build_ass(SAMPLE, style="pop")
    assert "[Script Info]" in ass and "[Events]" in ass
    assert "{\\k40}Hello" in ass
    assert "Dialogue: 0,0:00:00.00,0:00:01.00,Default" in ass


def test_build_ass_unknown_style_falls_back_to_pop():
    assert build_ass(SAMPLE, style="nope") == build_ass(SAMPLE, style="pop")


def test_build_ass_dead_deeds_has_no_karaoke_tags():
    ass = build_ass(SAMPLE, style="dead-deeds")
    assert "{\\k" not in ass
    assert "Hello world this" in ass


def test_build_srt():
    srt = build_srt(SAMPLE)
    assert srt.startswith("1\n00:00:00,000 --> 00:00:01,000\nHello world this\n")
    assert srt.count("-->") == 3


def test_write_captions(tmp_path):
    result = write_captions(SAMPLE, tmp_path, style="clean", stem="cap")
    assert result["events"] == 3
    assert Path(result["ass_path"]).read_text().startswith("[Script Info]")
    assert Path(result["srt_path"]).read_text().startswith("1\n")


@pytest.mark.parametrize("style", list_styles())
def test_golden_ass(style):
    golden = (GOLDEN / f"{style}.ass").read_text(encoding="utf-8")
    assert build_ass(SAMPLE, style=style) == golden


def test_check_caption():
    assert check_caption("just a plain line") == []
    assert check_caption("1. do this") == ["caption has a numbered list"]
    assert check_caption("My Heading:") == ["caption has a colon heading"]
    assert check_caption("a #one #two") == ["caption has more than 1 hashtag"]
    assert check_caption("unlock your potential") == [
        "caption uses banned AI-sounding phrase: 'unlock'"]
    assert check_caption("unlock your potential", banned=[]) == []


def test_cli_quiet_still_writes_identical_caption_files(tmp_path, capsys):
    import json
    from reel_captions_ass.__main__ import main

    words = tmp_path / "words.json"
    words.write_text(json.dumps(SAMPLE), encoding="utf-8")
    normal = tmp_path / "normal"
    quiet = tmp_path / "quiet"
    assert main([str(words), "--out", str(normal)]) == 0
    assert capsys.readouterr().out.startswith("Wrote ")
    assert main([str(words), "--out", str(quiet), "--quiet"]) == 0
    out, err = capsys.readouterr()
    assert (out, err) == ("", "")
    for filename in ("captions.ass", "captions.srt"):
        assert (quiet / filename).read_bytes() == (normal / filename).read_bytes()
