#!/usr/bin/env python3
"""Offline silent renderer for Aula Digital pilots 01–03."""
from __future__ import annotations
import argparse, json, re, shutil, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "products/aula-digital/canal-educacion-ia"
OUT = ROOT / "output/aula-digital"
W, H, FPS = 720, 1280, 25
TITLES = {"01": "INTELIGENCIA ARTIFICIAL", "02": "PRIVACIDAD DIGITAL", "03": "VERIFICACIÓN DE IA"}
COLORS = [(18, 38, 59), (27, 47, 70), (33, 45, 68), (24, 55, 61)]
ACCENTS = [(104, 221, 201), (255, 183, 105), (133, 186, 255), (143, 222, 164)]

def timestamp(value):
    h, m, tail = value.split(":"); s, ms = tail.split(",")
    return int(h)*3600 + int(m)*60 + int(s) + int(ms)/1000

def read_srt(path):
    blocks = [b for b in re.split(r"\r?\n\s*\r?\n", path.read_text(encoding="utf-8-sig").strip()) if b.strip()]
    cues=[]
    for i, block in enumerate(blocks,1):
        lines=block.splitlines()
        if len(lines)<3 or lines[0].strip()!=str(i) or "-->" not in lines[1]:
            raise ValueError(f"{path}: invalid SRT cue {i}")
        start,end=[timestamp(x.strip()) for x in lines[1].split("-->")]
        text=" ".join(x.strip() for x in lines[2:] if x.strip())
        if not text or end<=start or (cues and start<cues[-1]["end"]):
            raise ValueError(f"{path}: invalid or overlapping cue {i}")
        cues.append({"start":start,"end":end,"text":text})
    if len(cues)!=10 or cues[0]["start"]!=0 or cues[-1]["end"]!=48:
        raise ValueError(f"{path}: expected ten cues over 48 seconds")
    return cues

def draw_scene(cue, i, total, pilot, path):
    regular="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    bold="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    if not Path(regular).exists() or not Path(bold).exists():
        raise RuntimeError("DejaVu Sans fonts are required")
    im=Image.new("RGB",(W,H),COLORS[i%len(COLORS)]); d=ImageDraw.Draw(im)
    fbrand=ImageFont.truetype(bold,24); fsmall=ImageFont.truetype(regular,18)
    fmain=ImageFont.truetype(bold,39); ffoot=ImageFont.truetype(bold,16)
    accent=ACCENTS[i%len(ACCENTS)]
    d.rounded_rectangle((30,30,W-30,H-30),radius=34,outline=accent,width=3)
    d.text((68,80),"AULA DIGITAL · CON REGI",font=fbrand,fill=accent)
    d.text((68,135),f"PILOTO {pilot} / {TITLES[pilot]}",font=fsmall,fill=(202,215,228))
    d.rounded_rectangle((68,260,W-68,960),radius=30,fill=(13,26,43),outline=accent,width=3)
    cx,cy=W//2,420
    d.ellipse((cx-72,cy-72,cx+72,cy+72),outline=accent,width=7)
    d.ellipse((cx-18,cy-18,cx+18,cy+18),fill=accent)
    for dx,dy in [(-145,0),(145,0),(0,145)]:
        d.line((cx,cy,cx+dx,cy+dy),fill=accent,width=5)
        d.ellipse((cx+dx-18,cy+dy-18,cx+dx+18,cy+dy+18),fill=accent)
    words=cue["text"].split(); lines=[]; current=""
    for word in words:
        test=(current+" "+word).strip()
        if current and d.textbbox((0,0),test,font=fmain)[2]>W-170:
            lines.append(current); current=word
        else: current=test
    if current: lines.append(current)
    if len(lines)>4: raise ValueError(f"cue {i+1} is too long for the slide")
    y=600-(len(lines)-2)*28
    for line in lines:
        box=d.textbbox((0,0),line,font=fmain)
        d.text(((W-(box[2]-box[0]))//2,y),line,font=fmain,fill=(248,250,253)); y+=58
    d.rounded_rectangle((68,1030,W-68,1040),radius=5,fill=(60,79,99))
    d.rounded_rectangle((68,1030,68+int((W-136)*(i+1)/total),1040),radius=5,fill=accent)
    d.text((68,1085),f"ESCENA {i+1:02d} / {total:02d}",font=fsmall,fill=(202,215,228))
    d.text((68,1160),"BORRADOR · REVISIÓN HUMANA PENDIENTE",font=ffoot,fill=accent)
    im.save(path)

def run(cmd):
    subprocess.run(cmd,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)

def render(pilot):
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("FFmpeg and FFprobe are required")
    srt=BASE/"subtitulos"/f"PILOTO_{pilot}_ES.srt"
    cues=read_srt(srt); OUT.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f"aula-{pilot}-") as tmpdir:
        tmp=Path(tmpdir); parts=[]
        for i,cue in enumerate(cues):
            png=tmp/f"scene-{i:02d}.png"; mp4=tmp/f"scene-{i:02d}.mp4"
            draw_scene(cue,i,len(cues),pilot,png)
            run(["ffmpeg","-y","-loglevel","error","-loop","1","-framerate",str(FPS),"-i",str(png),"-t",f"{cue['end']-cue['start']:.3f}","-vf",f"scale={W}:{H},format=yuv420p","-r",str(FPS),"-an","-c:v","libx264","-preset","ultrafast","-crf","24",str(mp4)])
            parts.append(mp4)
        listing=tmp/"concat.txt"
        listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts),encoding="utf-8")
        target=OUT/f"AULA-PILOTO-{pilot}_es-ES.mp4"
        run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",str(listing),"-c","copy","-movflags","+faststart",str(target)])
    probe=json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type,width,height","-show_entries","format=duration","-of","json",str(target)],check=True,capture_output=True,text=True).stdout)
    v=next((x for x in probe.get("streams",[]) if x.get("codec_type")=="video"),None)
    duration=float(probe["format"]["duration"])
    if not v or (v.get("width"),v.get("height"))!=(W,H) or not 47.8<=duration<=48.2:
        raise RuntimeError(f"invalid render output: {probe}")
    manifest={"pilot":pilot,"file":target.name,"duration_seconds":round(duration,3),"resolution":f"{W}x{H}","voice":"none","publishing_authorized":False,"external_actions":False,"spending_eur":0,"status":"silent_local_draft_owner_review_required"}
    (OUT/f"render-manifest-{pilot}.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"PASS {target.name}: {duration:.3f}s {W}x{H} silent")
    return manifest

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot",choices=("01","02","03"),required=True)
    args=parser.parse_args()
    render(args.pilot)
