# -*- coding: utf-8 -*-
"""完成動画（final.mp4 / final.srt）が仕様どおりか検証する。

- 解像度・FPSが config/render_settings.json と一致するか
- 尺がマニフェストの合計尺と一致するか（許容誤差1秒）
- 音声ストリームがあるか
- final.srt の最後の字幕が動画の尺以内に収まるか

使い方: python scripts/verify_final.py
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def probe(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format",
         "-of", "json", str(path)],
        capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError("ffprobeに失敗しました: " + result.stderr.strip())
    return json.loads(result.stdout)


def parse_fps(rate):
    num, _, den = rate.partition("/")
    return float(num) / float(den or 1)


def srt_last_end(path):
    text = Path(path).read_text(encoding="utf-8")
    ends = re.findall(
        r"-->\s*(\d+):(\d+):(\d+),(\d+)", text)
    if not ends:
        return None
    h, m, s, ms = [int(x) for x in ends[-1]]
    return h * 3600 + m * 60 + s + ms / 1000.0


def verify(video=None, srt=None):
    settings = json.loads(
        (ROOT / "config" / "render_settings.json").read_text(encoding="utf-8"))
    manifest = json.loads(
        (ROOT / "output" / "final" / "manifest.json").read_text(encoding="utf-8"))
    video = Path(video) if video else ROOT / "output" / "final" / "final.mp4"
    srt = Path(srt) if srt else ROOT / "output" / "final" / "final.srt"
    problems = []
    if not video.is_file():
        return ["完成動画がありません: {}".format(video)]
    info = probe(video)
    streams = info.get("streams", [])
    video_streams = [s for s in streams if s.get("codec_type") == "video"]
    audio_streams = [s for s in streams if s.get("codec_type") == "audio"]
    if not video_streams:
        problems.append("映像ストリームがありません")
    else:
        stream = video_streams[0]
        expected = (settings["resolution_x"], settings["resolution_y"])
        actual = (stream.get("width"), stream.get("height"))
        if actual != expected:
            problems.append("解像度が違います: {}（期待 {}）".format(actual, expected))
        fps = parse_fps(stream.get("avg_frame_rate", "0/1"))
        if abs(fps - settings["fps"]) > 0.1:
            problems.append("FPSが違います: {:.2f}（期待 {}）".format(
                fps, settings["fps"]))
    if not audio_streams:
        problems.append("音声ストリームがありません")
    duration = float(info.get("format", {}).get("duration", 0))
    expected_duration = sum(c["duration_seconds"] for c in manifest["clips"])
    if abs(duration - expected_duration) > 1.0:
        problems.append("尺が違います: {:.1f}秒（期待 {:.1f}秒）".format(
            duration, expected_duration))
    if not srt.is_file():
        problems.append("字幕ファイルがありません: {}".format(srt))
    else:
        last_end = srt_last_end(srt)
        if last_end is None:
            problems.append("字幕ファイルに時刻がありません")
        elif last_end > duration + 0.5:
            problems.append(
                "字幕の終了時刻（{:.1f}秒）が動画の尺（{:.1f}秒）を超えています"
                .format(last_end, duration))
    return problems


def main():
    problems = verify()
    if problems:
        print("検証: 不合格")
        for problem in problems:
            print("  " + problem)
        return 1
    print("検証: 合格（解像度・FPS・尺・音声・字幕時刻）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
