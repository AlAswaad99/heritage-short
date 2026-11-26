import json
import re
import subprocess
from pathlib import Path

from . import config

ENCODE = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "20", "-r", str(config.FPS)]


def run(args: list[str], cwd: Path | None = None) -> None:
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args]
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed ({' '.join(cmd[:12])} ...): {proc.stderr[-1200:]}")


def duration(path: Path) -> float:
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(json.loads(proc.stdout)["format"]["duration"])


def fit(w: int, h: int, mode: str = "cover", crop_x: float = 0.5) -> str:
    if mode == "blurfill":
        return (f"split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
                f"boxblur=30:3,eq=brightness=-0.08[bg];[b]scale={w}:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
    return (f"scale={w}:{h}:force_original_aspect_ratio=increase,"
            f"crop={w}:{h}:(iw-{w})*{crop_x}:(ih-{h})/2")


def kenburns(direction: str, w: int, h: int, seconds: float) -> str:
    n = max(int(round(seconds * config.FPS)), 1)
    centre_x, centre_y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    z, x, y = {
        "in": (f"1+0.12*on/{n}", centre_x, centre_y),
        "out": (f"1.12-0.12*on/{n}", centre_x, centre_y),
        "left": ("1.12", f"(iw-iw/zoom)*(1-on/{n})", centre_y),
        "right": ("1.12", f"(iw-iw/zoom)*on/{n}", centre_y),
    }[direction]
    return (f"scale={w * 2}:{h * 2},zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={w}x{h}:fps={config.FPS},"
            f"trim=duration={seconds},setsar=1")


def silences(path: Path, noise_db: int = -35, min_seconds: float = 0.2) -> list[tuple[float, float]]:
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
         f"silencedetect=noise={noise_db}dB:d={min_seconds}", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8",
    )
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", proc.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", proc.stderr)]
    return list(zip(starts, ends, strict=False))


def overlay(font: str, text_file: str, h: int, start: float = 0.0) -> str:
    size = int(h * 0.045)
    return (f",drawtext=fontfile={font}:textfile={text_file}:fontcolor=white:fontsize={size}:"
            f"box=1:boxcolor=black@0.45:boxborderw={size // 2}:x=(w-text_w)/2:y=h*0.42:"
            f"enable='gte(t,{start:.2f})':alpha='min(1,(t-{start:.2f})/0.3)'")


def segment_from_still(image: Path, out: Path, seconds: float, w: int, h: int, mode: str, crop_x: float,
                       direction: str, extra_vf: str = "") -> list[str]:
    vf = f"{fit(w, h, mode, crop_x)},{kenburns(direction, w, h, seconds)}{extra_vf}"
    return ["-i", str(image), "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", *ENCODE, str(out)]


def segment_from_clip(clip: Path, out: Path, seconds: float, w: int, h: int, mode: str, crop_x: float,
                      extra_vf: str = "", clip_seconds: float | None = None) -> list[str]:
    stretch = min(max(seconds / clip_seconds, 1.0), 2.0) if clip_seconds else 1.0
    vf = (f"setpts={stretch:.3f}*PTS,{fit(w, h, mode, crop_x)},fps={config.FPS},"
          f"tpad=stop_mode=clone:stop_duration={seconds},"
          f"trim=duration={seconds},setsar=1{extra_vf}")
    return ["-i", str(clip), "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-an", *ENCODE, str(out)]


def segment_black(out: Path, seconds: float, w: int, h: int) -> list[str]:
    return ["-f", "lavfi", "-i", f"color=c=black:s={w}x{h}:r={config.FPS}:d={seconds}", *ENCODE, str(out)]


def end_card(out: Path, seconds: float, w: int, h: int, font: str, am_file: str, en_file: str) -> list[str]:
    size = int(h * (0.032 if w > h else 0.026))
    text = (f"drawtext=fontfile={font}:textfile={am_file}:fontcolor=white:fontsize={size}:"
            f"x=(w-text_w)/2:y=h/2-{size * 2},"
            f"drawtext=fontfile={font}:textfile={en_file}:fontcolor=white@0.85:fontsize={int(size * 0.8)}:"
            f"text_align=C:line_spacing={size // 6}:x=(w-text_w)/2:y=h/2+{size}")
    vf = f"{text},fade=t=in:st=0:d=0.5"
    return ["-f", "lavfi", "-i", f"color=c=0x141110:s={w}x{h}:r={config.FPS}:d={seconds}",
            "-vf", vf, *ENCODE, str(out)]


def concat(list_file: str, out: str) -> list[str]:
    return ["-f", "concat", "-safe", "0", "-i", list_file, "-c", "copy", out]


def mix(narrations: list[tuple[Path, float]], music: Path, total: float, ducking: dict, out: Path) -> list[str]:
    args, parts = [], []
    for i, (path, start) in enumerate(narrations):
        args += ["-i", str(path)]
        ms = int(start * 1000)
        parts.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms}[n{i}]")
    m = len(narrations)
    args += ["-stream_loop", "-1", "-i", str(music)]
    voice_in = "".join(f"[n{i}]" for i in range(m))
    fade_start = max(total - 2.5, 0)
    graph = parts + [
        f"{voice_in}amix=inputs={m}:normalize=0:duration=longest,apad=whole_dur={total}[voice]",
        "[voice]asplit[v1][v2]",
        f"[{m}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=duration={total},"
        f"volume={ducking['music_gain_db']}dB,afade=t=out:st={fade_start}:d=2.5[mus]",
        f"[mus][v2]sidechaincompress=threshold={ducking['threshold']}:ratio={ducking['ratio']}:"
        f"attack={ducking['attack_ms']}:release={ducking['release_ms']}[ducked]",
        f"[v1][ducked]amix=inputs=2:normalize=0:duration=first,atrim=duration={total},"
        "loudnorm=I=-14:TP=-1:LRA=11,aresample=48000,alimiter=limit=0.84:level=false[out]",
    ]
    return [*args, "-filter_complex", ";".join(graph), "-map", "[out]", "-c:a", "pcm_s16le", str(out)]


def placeholder_music(out: Path, seconds: float) -> list[str]:
    src = (f"sine=frequency=110:duration={seconds}[a];sine=frequency=164.81:duration={seconds}[b];"
           f"anoisesrc=color=brown:amplitude=0.05:duration={seconds}[c];"
           "[a][b][c]amix=inputs=3,volume=0.4,lowpass=f=800")
    return ["-filter_complex", src, "-ar", "48000", "-ac", "2", str(out)]


def finalize(picture: str, audio: str, subs: str, out: str, vertical: bool) -> list[str]:
    margin = 70 if vertical else 20
    size = 10 if vertical else 16
    style = f"FontName=Arial,FontSize={size},Outline=2,Shadow=0,MarginV={margin},Alignment=2"
    vf = f"subtitles={subs}:force_style='{style}'"
    return ["-i", picture, "-i", audio, "-vf", vf, "-map", "0:v", "-map", "1:a", *ENCODE,
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
