from pathlib import Path

from pipeline import ffmpeg

DUCK = {"threshold": 0.02, "ratio": 6, "attack_ms": 300, "release_ms": 1500, "music_gain_db": -6}


def test_vertical_crop_uses_crop_x():
    assert "crop=1080:1920:(iw-1080)*0.3:" in ffmpeg.fit(1080, 1920, "crop", 0.3)


def test_blurfill_overlays_on_blurred_background():
    f = ffmpeg.fit(1080, 1920, "blurfill")
    assert "boxblur" in f and "overlay" in f


def test_kenburns_frame_count_matches_duration():
    assert ":d=168:" in ffmpeg.kenburns("in", 1920, 1080, 7.0)


def test_mix_ducks_music_under_voice_and_normalises():
    args = ffmpeg.mix([(Path("a.wav"), 0.3), (Path("b.wav"), 7.3)], Path("m.wav"), 75.0, DUCK, Path("o.wav"))
    graph = args[args.index("-filter_complex") + 1]
    assert "adelay=7300|7300" in graph
    assert "sidechaincompress=threshold=0.02:ratio=6:attack=300:release=1500" in graph
    assert "loudnorm=I=-14:TP=-1" in graph


def test_vertical_subtitles_sit_higher():
    h = " ".join(ffmpeg.finalize("p.mp4", "a.wav", "s.srt", "o.mp4", vertical=False))
    v = " ".join(ffmpeg.finalize("p.mp4", "a.wav", "s.srt", "o.mp4", vertical=True))
    assert "MarginV=20" in h and "MarginV=70" in v


def test_sentence_break_skips_short_breaths():
    from pipeline.stages.assemble import sentence_break
    s08 = [(0.0, 0.2), (1.88, 2.37), (3.17, 4.53), (5.65, 6.19)]
    assert sentence_break(s08, 6.19, 1) == 4.53
    assert sentence_break([], 6.0, 1) is None


def test_short_clip_is_slowed_at_most_twice():
    args = ffmpeg.segment_from_clip(Path("c.mp4"), Path("o.mp4"), 9.4, 1920, 1080, "cover", 0.5, "", 3.4)
    assert "setpts=2.000*PTS" in args[args.index("-filter_complex") + 1]
    args = ffmpeg.segment_from_clip(Path("c.mp4"), Path("o.mp4"), 4.0, 1920, 1080, "cover", 0.5, "", 3.4)
    assert "setpts=1.176*PTS" in args[args.index("-filter_complex") + 1]
