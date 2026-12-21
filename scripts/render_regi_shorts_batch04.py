#!/usr/bin/env python3
"""Render owner-review-only vertical Shorts with synthetic Spanish voice batch 04 from the approved Aula Digital batch."""
from __future__ import annotations
import hashlib, json, re, shutil, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from regi_espeak_tts import add_spanish_voice
from regi_aula_visuals import make_aula_slide

BATCH = Path("video-production/aula-digital/SHORTS_BATCH_2026-12-14-04.json")
SOURCE = Path("video-production/aula-digital/SHORTS_BATCH_2026-12-14-04.md")
OUT = Path("output/shorts-batch-04")
W, H, FPS = 720, 1280, 24
COLORS = [(17,27,48),(22,46,67),(33,39,68),(18,54,60)]

def read_batch():
    batch=json.loads(BATCH.read_text(encoding="utf-8"))
    if batch.get("policy")!="planning_only_owner_review_required" or batch.get("format")!="vertical_9_16":
        raise ValueError("Owner-review policy and vertical format are required")
    items=batch.get("items")
    if not isinstance(items,list) or not items: raise ValueError("Batch has no items")
    for item in items:
        if item.get("publish_authorized") is not False or item.get("external_actions") is not False:
            raise ValueError("External action gates must remain closed")
        if item.get("stage")!="script" or not 10<=int(item.get("durationSeconds",0))<=30:
            raise ValueError("Only 10–30 second script-stage drafts can be rendered")
    return batch

def section_for(md, ident):
    m=re.search(r"(?ms)^## "+re.escape(ident)+r" — .*?(?=^## AULA-|^---\s*$|\Z)",md)
    if not m: raise ValueError("Missing source section: "+ident)
    return m.group(0)

def extract_cues(md, ident):
    sec=section_for(md,ident)
    m=re.search(r"(?s)\*\*Subtítulos SRT\*\*.*?\x60\x60\x60srt\s*(.*?)\x60\x60\x60",sec)
    if not m: raise ValueError("Missing SRT: "+ident)
    cues=[]
    for block in re.split(r"\n\s*\n",m.group(1).strip()):
        lines=block.splitlines()
        if len(lines)<3 or "-->" not in lines[1]: continue
        def secs(s):
            hh,mm,rest=s.strip().split(":"); ss,ms=rest.split(",")
            return int(hh)*3600+int(mm)*60+int(ss)+int(ms)/1000
        start,end=[x.strip() for x in lines[1].split("-->")]
        duration=secs(end)-secs(start)
        if duration<=0: raise ValueError("Invalid subtitle timing: "+ident)
        cues.append({"start":start,"end":end,"duration":duration,"text":"\n".join(lines[2:]).strip()})
    if not cues: raise ValueError("No subtitle cues: "+ident)
    return cues,m.group(1).strip()+"\n"

def getfont(size,bold=False):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    if not Path(p).exists(): p="/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"
    return ImageFont.truetype(p,size) if Path(p).exists() else ImageFont.load_default()

def wrap(draw,text,fnt,width):
    result=[]
    for para in text.splitlines():
        line=""
        for word in para.split():
            test=(line+" "+word).strip()
            if line and draw.textbbox((0,0),test,font=fnt)[2]>width:
                result.append(line); line=word
            else: line=test
        if line: result.append(line)
    return result

def make_slide(item,cue,index,total,path):
    make_aula_slide(item,cue,index,total,path)

def run(cmd): subprocess.run(cmd,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)

def render(item,cues):
    OUT.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="regi-short-") as td:
        tmp=Path(td); parts=[]
        for i,cue in enumerate(cues):
            png=tmp/f"slide-{i:02d}.png"; mp4=tmp/f"part-{i:02d}.mp4"
            make_slide(item,cue,i,len(cues),png)
            run(["ffmpeg","-y","-loglevel","error","-loop","1","-framerate",str(FPS),"-i",str(png),"-t",f"{cue['duration']:.3f}","-vf",f"scale={W}:{H},format=yuv420p","-r",str(FPS),"-an","-c:v","libx264","-preset","veryfast","-crf","25",str(mp4)])
            parts.append(mp4)
        listing=tmp/"concat.txt"
        listing.write_text("".join("file '"+p.as_posix()+"'\n" for p in parts),encoding="utf-8")
        target=OUT/f"{item['id']}.mp4"
        run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",str(listing),"-c","copy",str(target)])
    return target

def main():
    if not shutil.which("ffmpeg"): raise RuntimeError("ffmpeg is required")
    batch=read_batch(); md=SOURCE.read_text(encoding="utf-8"); results=[]
    for item in batch["items"]:
        cues,srt=extract_cues(md,item["id"])
        video=render(item,cues); video=add_spanish_voice(video,cues,int(item["durationSeconds"])); sub=OUT/f"{item['id']}.srt"; sub.write_text(srt,encoding="utf-8")
        results.append({"id":item["id"],"video":video.name,"subtitles":sub.name,"duration_target_seconds":item["durationSeconds"],"sha256":hashlib.sha256(video.read_bytes()).hexdigest(),"audio":"espeak-ng_es","published":False,"owner_review_required":True})
    manifest={"batch_id":batch["batchId"],"format":"720x1280_vertical_9_16","status":"draft_with_synthetic_spanish_voice_owner_review_required","items":results,"publishing_authorized":False,"external_actions":False}
    (OUT/"render-manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Rendered {len(results)} vertical draft videos with synthetic Spanish voice for owner review")

if __name__=="__main__": main()
