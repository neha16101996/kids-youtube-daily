"""Check a rendered video and prepare it for the browser upload (10 MB limit).
Run: python finish.py output/13_Name.mp4
Writes build/<name>_sheet.png (12 frames) and, if needed, output/<name>_upload.mp4."""
import re
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg

LIMIT = 9_500_000
FF = imageio_ffmpeg.get_ffmpeg_exe()


def run(*args):
    subprocess.run([FF, "-y", "-loglevel", "error", *map(str, args)], check=True)


def main(path):
    src = Path(path)
    info = subprocess.run([FF, "-i", str(src)], capture_output=True, text=True, errors="replace").stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info)
    if not m:
        sys.exit(f"cannot read {src}")
    dur = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
    w, h = map(int, re.search(r"Video:.*?(\d{3,5})x(\d{3,5})", info).groups())
    audio = "Audio:" in info

    sheet = Path("build") / f"{src.stem}_sheet.png"
    cols, width = (4, 480) if w > h else (6, 300)
    run("-i", src, "-vf", f"fps={12 / dur},scale={width}:-2,tile={cols}x{12 // cols}", "-frames:v", 1, sheet)

    out = src
    if src.stat().st_size > LIMIT:
        out = src.with_name(src.stem + "_upload.mp4")
        for crf in (23, 26, 29, 32):
            run("-i", src, "-c:v", "libx264", "-crf", crf, "-preset", "medium", "-tune", "animation",
                "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out)
            if out.stat().st_size <= LIMIT:
                break
        else:
            sys.exit(f"{out} is still over the limit; shorten the video")
    print(f"{w}x{h}, {dur:.1f}s, audio: {'yes' if audio else 'NO AUDIO'}")
    print(f"contact sheet: {sheet}")
    print(f"upload this:   {out} ({out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main(sys.argv[1])
