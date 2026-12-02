# -*- coding: utf-8 -*-
"""READ-ONLY: first 5 s of two of the 12/02 videos at 2 frames/s (the 3-s contact sheets skip the opening hook line):
SC SEP H1# (script hook「交易 Propfirm 其实很容易的！容易到你睡不着啊！」) and SC SEP 06#. Chunked base64 JPEG output."""
from __future__ import annotations

import base64
import shutil
import subprocess
from pathlib import Path

from adbot.clients.drive import DriveClient
from adbot.settings import REPO_ROOT, load_settings

FILES = {"1GrlyuIK2Nxvne0ft1clBlGz7KbpXj8ST": "SC SEP H1#.mp4", "1mJQfWZJztDpmIz0JdMNobA9BorzeBIJN": "SC SEP 06#.mp4"}
if not shutil.which("ffmpeg"):
    subprocess.run(["sudo", "apt-get", "update", "-qq"], check=False)
    subprocess.run(["sudo", "apt-get", "install", "-y", "-qq", "--no-install-recommends", "ffmpeg"], check=True)
s = load_settings(REPO_ROOT / "config" / "config.sg.yaml")
d = DriveClient(s.secrets.google_sa_json)
tmp = Path("/tmp/vh1202")
tmp.mkdir(exist_ok=True)
for fid, name in FILES.items():
    p = d.download_file(fid, tmp / f"{fid}.mp4")
    out = tmp / fid
    out.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-t", "5", "-i", str(p), "-vf", "fps=2,scale=300:-2,tile=5x2:padding=4",
                    "-q:v", "7", str(out / "h%02d.jpg")], check=True)
    for f in sorted(out.glob("h*.jpg")):
        b = base64.b64encode(f.read_bytes()).decode()
        for i in range(0, len(b), 4000):
            print(f"CHUNK {fid} {f.stem} {i // 4000:04d} {b[i:i + 4000]}", flush=True)
        print(f"SHEET {fid} {f.stem} {len(b)}", flush=True)
    p.unlink()
print("HOOK 1202 DONE (read-only)")
