#!/usr/bin/env python3
"""Render owner-review-only vertical Shorts with synthetic Spanish voice batch 02 from the approved Aula Digital batch."""
from __future__ import annotations
import hashlib, json, re, shutil, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from regi_espeak_tts import add_spanish_voice

BATCH = Path("video-production/aula-digital/SHORTS_BATCH_2026-12-13-02.json")
SOURCE = Path("video-production/aula-digital/SHORTS_BATCH_2026-12-13-02.md")
OUT = Path("output/shorts-batch-02")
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
    im=Image.new("RGB",(W,H),COLORS[index%len(COLORS)])
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((36,40,W-36,H-40),radius=40,outline=(84,125,150),width=3)
    d.ellipse((W-210,110,W-70,250),fill=(42,84,105))
    d.ellipse((65,H-260,205,H-120),fill=(34,75,91))
    d.text((76,82),"AULA DIGITAL",font=getfont(27,True),fill=(144,211,218))
    d.text((76,128),"con REGI",font=getfont(22),fill=(190,207,220))
    d.rounded_rectangle((76,220,W-76,227),radius=3,fill=(104,190,190))
    title=wrap(d,item["title"],getfont(26,True),W-152)
    y=260
    for line in title[:3]:
        d.text((76,y),line,font=getfont(26,True),fill=(180,214,225)); y+=40
    lines=wrap(d,cue["text"],getfont(52,True),W-150)
    y=max(520,(H-len(lines)*70)//2)
    for line in lines:
        b=d.textbbox((0,0),line,font=getfont(52,True))
        d.text(((W-(b[2]-b[0]))//2,y),line,font=getfont(52,True),fill="white"); y+=70
    by=H-145
    d.rounded_rectangle((76,by,W-76,by+10),radius=5,fill=(62,82,101))
    mx=76+int((W-152)*(index+1)/total)
    d.rounded_rectangle((76,by,mx,by+10),radius=5,fill=(116,218,205))
    d.text((76,H-105),"BORRADOR · VOZ SINTÉTICA · REVISIÓN PENDIENTE",font=getfont(15,True),fill=(190,202,213))
    im.save(path,format="PNG",optimize=True)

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
