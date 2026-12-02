# -*- coding: utf-8 -*-
"""READ-ONLY: owner 2026-12-02「我这里有了新的视频剪好了」→「全部 9 支」. Download the 9 SA-readable copies
(「DEC build · …」, folder 1j4jWK5qVxL3mGM5WrU6TloHP-tV4kzmy) and print, per video, the duration and contact sheets
(one frame every STEP s, 3×3 per sheet, base64 JPEG) so each Drive file ↔ script pairing and the burned-in
subtitles can be read before any copy is written or anything is built. Nothing is written to Meta / Notion / Drive."""
from __future__ import annotations

import base64
import json
import shutil
import subprocess
from pathlib import Path

from adbot.clients.drive import DriveClient
from adbot.settings import REPO_ROOT, load_settings

FILES = {  # copy id -> original editor file name
    "1seB81miBQtuvnVecyt_DuDfTXV-fByTx": "SC 09.mp4",
    "1BdxkSuPB08BRTA3bOwSfcfTVVDV4cRoy": "SC 10.mp4",
    "106-iy3QvHHc1QyTU9OY7eJysjY0xMS69": "SC 11.mp4",
    "1mTc4gOYjpFQoTmmSX7gVbz-Wofdv0QHn": "SC 12.mp4",
    "133v2TDOoPEyrJBPeVh7OFspHDKg6uXNB": "SC V3(II)#.mp4",
    "1mJQfWZJztDpmIz0JdMNobA9BorzeBIJN": "SC SEP 06#.mp4",
    "1fg9odmlGNrzh6mKBu0udaAea88tMczCP": "SC SEP 07#.mp4",
    "1GrlyuIK2Nxvne0ft1clBlGz7KbpXj8ST": "SC SEP H1#.mp4",
    "1nHSUJAopY6VeI-4bBspPhDrPgdK8Ygku": "SC SEP Freestyle#.mp4",
}
STEP = 3
if not shutil.which("ffmpeg"):  # runner's apt index can be stale (404 on 12/02) → refresh, minimal install
    subprocess.run(["sudo", "apt-get", "update", "-qq"], check=False)
    subprocess.run(["sudo", "apt-get", "install", "-y", "-qq", "--no-install-recommends", "ffmpeg"], check=True)
s = load_settings(REPO_ROOT / "config" / "config.sg.yaml")
d = DriveClient(s.secrets.google_sa_json)
tmp = Path("/tmp/vf1202")
tmp.mkdir(exist_ok=True)
for fid, name in FILES.items():
    p = d.download_file(fid, tmp / f"{fid}.mp4")
    meta = json.loads(subprocess.run(["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(p)],
                                     capture_output=True, text=True).stdout)
    dur = float(meta["format"]["duration"])
    v = next(x for x in meta["streams"] if x["codec_type"] == "video")
    print(f"FILE {fid} · {name} · {dur:.1f}s · {v['width']}x{v['height']} · {p.stat().st_size} bytes")
    out = tmp / fid
    out.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vf", f"fps=1/{STEP},scale=360:-2,tile=3x2:padding=4",
                    "-q:v", "7", str(out / "s%02d.jpg")], check=True)
    for f in sorted(out.glob("s*.jpg")):  # GitHub drops very long log lines → print base64 in 4,000-char chunks
        b = base64.b64encode(f.read_bytes()).decode()
        for i in range(0, len(b), 4000):
            print(f"CHUNK {fid} {f.stem} {i // 4000:04d} {b[i:i + 4000]}", flush=True)
        print(f"SHEET {fid} {f.stem} {len(b)}", flush=True)
    p.unlink()
print("FRAMES 1202 DONE (read-only)")
