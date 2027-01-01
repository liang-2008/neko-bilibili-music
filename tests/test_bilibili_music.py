from pathlib import Path

from plugin.plugins.bilibili_music import (
    AudioStream,
    _clean_text,
    _extract_bvid,
    _format_duration,
    _pick_best_audio,
    _read_cookie_header,
    _submission_rejection,
)


def test_clean_text_strips_search_highlight_tags_and_entities() -> None:
    assert _clean_text("<em>晴天</em> &amp; 周杰伦") == "晴天 & 周杰伦"
    assert _clean_text(None) == ""


def test_extract_bvid_from_value_or_url() -> None:
    assert _extract_bvid("BV1BZbSzZEGT") == "BV1BZbSzZEGT"
    assert _extract_bvid("https://www.bilibili.com/video/BV1BZbSzZEGT?spm=x") == "BV1BZbSzZEGT"
    assert _extract_bvid("not-a-bvid") == ""


def test_format_duration() -> None:
    assert _format_duration(65) == "1:05"
    assert _format_duration(3665) == "1:01:05"
    assert _format_duration("not-a-number") == ""
    assert _format_duration(0) == ""


def test_read_cookie_header_supports_netscape_and_plain_text(tmp_path: Path) -> None:
    netscape = tmp_path / "cookies.txt"
    netscape.write_text(
        "# Netscape HTTP Cookie File\n"
        ".bilibili.com\tTRUE\t/\tFALSE\t0\tSESSDATA\tabc\n",
        encoding="utf-8",
    )
    assert _read_cookie_header(netscape) == "SESSDATA=abc"

    plain = tmp_path / "plain.txt"
    plain.write_text("SESSDATA=abc; bili_jct=def\n", encoding="utf-8")
    assert _read_cookie_header(plain) == "SESSDATA=abc; bili_jct=def"

    assert _read_cookie_header(None) == ""
    assert _read_cookie_header(tmp_path / "missing.txt") == ""


def test_pick_best_audio_prefers_audio_only_and_skips_m3u8() -> None:
    info = {
        "formats": [
            {"url": "https://cdn.example/video.m3u8", "acodec": "mp4a", "vcodec": "avc1", "protocol": "m3u8_native"},
            {"url": "https://cdn.example/video.mp4", "acodec": "mp4a", "vcodec": "avc1", "abr": 300},
            {"url": "https://cdn.example/audio.m4a", "acodec": "mp4a", "vcodec": "none", "ext": "m4a", "abr": 128},
        ],
        "title": "晴天",
        "uploader": "周杰伦",
    }
    stream = _pick_best_audio(info)
    assert stream is not None
    assert stream.url == "https://cdn.example/audio.m4a"
    assert stream.ext == "m4a"


def test_pick_best_audio_accepts_info_url_fallback() -> None:
    stream = _pick_best_audio({
        "url": "https://cdn.example/song.m4a",
        "title": "晴天",
        "uploader": "周杰伦",
    })
    assert isinstance(stream, AudioStream)
    assert stream.url == "https://cdn.example/song.m4a"
    assert stream.title == "晴天"
    assert stream.artist == "周杰伦"
    assert _pick_best_audio({"formats": []}) is None


def test_submission_rejection_only_treats_explicit_false_as_failure() -> None:
    assert _submission_rejection({"submitted": False, "reason": "not allowed"}) == "not allowed"
    assert _submission_rejection({"submitted": False}) == "rejected"
    assert _submission_rejection({"submitted": True}) is None
    assert _submission_rejection({}) is None
    assert _submission_rejection(None) is None
