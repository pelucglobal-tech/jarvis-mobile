#!/usr/bin/env python3
"""Render the owner-review-only Aula Digital long-form pilot."""
from __future__ import annotations
import hashlib, json, shutil, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from regi_espeak_tts import add_spanish_voice

SOURCE=Path("video-production/aula-digital/LONG_PILOT_2026-12-13.json")
OUT=Path("output/aula-digital-long-pilot")
W,H,FPS=1920,1080,24

def run(args):
    subprocess.run(args,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)

def font(size,bold=False):
    candidates=["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for path in candidates:
        if Path(path).exists(): return ImageFont.truetype(path,size)
    return ImageFont.load_default()

def seconds(value):
    hh,mm,rest=value.split(":"); ss,ms=rest.split(",")
    return int(hh)*3600+int(mm)*60+int(ss)+int(ms)/1000

def srt_time(value):
    return value

def render():
    if not shutil.which("ffmpeg"): raise RuntimeError("FFmpeg required")
    batch=json.loads(SOURCE.read_text(encoding="utf-8"))
    if batch.get("policy")!="planning_only_owner_review_required" or batch.get("publish_authorized") is not False or batch.get("external_actions") is not False:
        raise ValueError("Owner review and external-action gates must remain closed")
    scenes=batch.get("scenes",[])
    if len(scenes)!=3 or batch.get("durationSeconds")!=45: raise ValueError("Expected three scenes and 45 seconds")
    OUT.mkdir(parents=True,exist_ok=True)
    cues=[]
    with tempfile.TemporaryDirectory(prefix="regi-long-") as td:
        tmp=Path(td); parts=[]
        for index,scene in enumerate(scenes):
            start,end=seconds(scene["start"]),seconds(scene["end"])
            if end<=start: raise ValueError("Invalid scene timing")
            im=Image.new("RGB",(W,H),(15+index*4,28+index*5,47+index*3))
            draw=ImageDraw.Draw(im)
            draw.rounded_rectangle((110,100,W-110,H-100),radius=42,outline=(75,139,157),width=4)
            draw.text((160,150),"AULA DIGITAL CON REGI",font=font(42,True),fill=(135,218,218))
            draw.text((160,235),f"IDEA {index+1:02d} / 03",font=font(28,True),fill=(170,190,207))
            headline=scene["headline"]
            draw.text((160,390),headline,font=font(76,True),fill=(255,255,255))
            draw.rounded_rectangle((160,540,W-160,550),radius=5,fill=(80,184,184))
            draw.text((160,620),scene["subline"],font=font(44),fill=(205,224,234))
            draw.text((160,H-190),"INFORMACIÓN · TECNOLOGÍA · APRENDIZAJE",font=font(25,True),fill=(150,177,193))
            png=tmp/f"scene-{index:02d}.png"; clip=tmp/f"scene-{index:02d}.mp4"
            im.save(png,format="PNG",optimize=True)
            run(["ffmpeg","-y","-loglevel","error","-loop","1","-framerate",str(FPS),"-i",str(png),"-t",str(end-start),"-vf",f"scale={W}:{H},format=yuv420p","-r",str(FPS),"-an","-c:v","libx264","-preset","veryfast","-crf","23",str(clip)])
            parts.append(clip)
            cues.append({"start":scene["start"],"end":scene["end"],"text":scene["narration"]})
        listing=tmp/"concat.txt"
        listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts),encoding="utf-8")
        silent=OUT/"AULA-DIGITAL-LONG-001-silent.mp4"
        run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",str(listing),"-c","copy",str(silent)])
    video=add_spanish_voice(silent,cues,45)
    srt=[]
    for i,(scene,cue) in enumerate(zip(scenes,cues),1):
        srt.extend([str(i),f'{cue["start"]} --> {cue["end"]}',scene["narration"],""])
    subtitles=OUT/"AULA-DIGITAL-LONG-001.srt"
    subtitles.write_text("\n".join(srt),encoding="utf-8")
    manifest={"pilot_id":batch["pilotId"],"title":batch["title"],"video":video.name,"subtitles":subtitles.name,"duration_seconds":45,"format":"1920x1080_16_9","audio":"espeak-ng_es","published":False,"owner_review_required":True,"publishing_authorized":False,"external_actions":False,"sha256":hashlib.sha256(video.read_bytes()).hexdigest()}
    (OUT/"render-manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Rendered one 45-second owner-review-only long-form pilot.")

if __name__=="__main__": render()
