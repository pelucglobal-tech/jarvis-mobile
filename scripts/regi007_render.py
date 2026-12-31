#!/usr/bin/env python3
"""Offline, owner-review-only Aula Digital pilot. No API calls or music."""
import argparse
import ctypes
import functools
import hashlib
import json
import math
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H,FPS=720,1280,24
FONT_DIR=Path("/usr/share/fonts/truetype/dejavu")
WHITE="#F2F9FF"; MUTED="#A8B9CC"; BG="#0C1726"; PANEL="#182B41"
CYAN="#51E5D2"; AMBER="#FFD06D"; CORAL="#FF8883"; INK="#102334"

def run(args, **kw):
    return subprocess.run([str(x) for x in args],check=True,**kw)

@functools.lru_cache(maxsize=32)
def font(size,bold=False):
    return ImageFont.truetype(str(FONT_DIR/("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")),size)

def centered(draw,text,xy,fnt,fill):
    if draw.textlength(text,font=fnt)>W-100:
        raise ValueError(f"text too wide: {text}")
    draw.text(xy,text,font=fnt,fill=fill,anchor="mm")

def textfit(draw,text,xy,size,width,fill,bold=False,anchor="lm"):
    while size>14 and draw.textlength(text,font=font(size,bold))>width: size-=1
    if draw.textlength(text,font=font(size,bold))>width: raise ValueError(text)
    draw.text(xy,text,font=font(size,bold),fill=fill,anchor=anchor)

@functools.lru_cache(maxsize=1)
def background():
    im=Image.new("RGB",(W,H),BG)
    d=ImageDraw.Draw(im)
    for y in range(H):
        f=y/H
        d.line((0,y,W,y),fill=tuple(round(a*(1-f)+b*f) for a,b in zip((14,38,53),(10,22,37))))
    for x in range(24,W,48):
        for y in range(110,H,48):
            d.ellipse((x,y,x+2,y+2),fill=(34,58,74))
    return im

def file_card(d,x,y,w,h,label,accent,variant="normal"):
    d.rounded_rectangle((x+5,y+8,x+w+5,y+h+8),radius=25,fill="#0A1927")
    d.rounded_rectangle((x,y,x+w,y+h),radius=25,fill=PANEL,outline=accent,width=3)
    d.rounded_rectangle((x+22,y+22,x+w-22,y+64),radius=18,fill=accent)
    textfit(d,label,(x+w/2,y+43),21,w-54,INK,True,"mm")
    page_x=x+30; page_y=y+89; page_w=w-60; page_h=h-136
    d.rounded_rectangle((page_x,page_y,page_x+page_w,page_y+page_h),radius=9,fill="#F0F6FA")
    d.line((page_x+16,page_y+27,page_x+page_w-16,page_y+27),fill="#8FA5B5",width=5)
    for i in range(3):
        length=page_w-(32 if i!=1 else 48)
        c=accent if variant=="edit" and i==1 else "#BAD0DA"
        d.rounded_rectangle((page_x+16,page_y+51+i*25,page_x+length+12,page_y+58+i*25),radius=3,fill=c)
    if variant in ("edit","ok"):
        ax=x+w-32; ay=y+h-37
        d.ellipse((ax-18,ay-18,ax+18,ay+18),fill=accent)
        if variant=="ok":
            d.line((ax-9,ay,ax-2,ay+7,ax+10,ay-8),fill=INK,width=4,joint="curve")
        else:
            d.line((ax-8,ay+8,ax+8,ay-8),fill=INK,width=5)
    if variant=="locked":
        ax=x+w-32; ay=y+h-37
        d.ellipse((ax-19,ay-19,ax+19,ay+19),fill=accent)
        d.arc((ax-8,ay-12,ax+8,ay+4),start=180,end=360,fill=INK,width=3)
        d.rounded_rectangle((ax-10,ay-1,ax+10,ay+12),radius=3,fill=INK)

def arrow(d,x1,y,x2,color,frac):
    assert x1!=x2
    p=min(1,max(.1,frac))
    xx=x1+(x2-x1)*p
    d.line((x1,y,xx,y),fill=color,width=7)
    sign=1 if x2>x1 else -1
    d.line((xx-sign*14,y-13,xx,y,xx-sign*14,y+13),fill=color,width=7,joint="curve")

def scene_frame(scene,i,n,t):
    im=background().copy(); d=ImageDraw.Draw(im)
    d.rounded_rectangle((42,48,678,112),radius=26,fill="#1D3445")
    d.ellipse((63,67,86,90),fill=CYAN)
    textfit(d,"AULA DIGITAL CON REGI",(101,80),23,510,WHITE,True)
    y=188
    for line in scene["title"]:
        textfit(d,line,(48,y),57,624,WHITE,True,"lt")
        y+=76
    textfit(d,scene["hint"],(50,356),27,620,MUTED,False)
    d.rounded_rectangle((36,410,684,885),radius=38,fill="#142639",outline="#2A455B",width=2)
    progress=1-(1-min(1,t/1.1))**3
    kind=scene["visual"]
    if kind=="save":
        file_card(d,220,470,280,300,"ORIGINAL",CYAN,"locked")
        centered(d,"Conserva este archivo",(360,807),font(28,True),CYAN)
    else:
        left_variant="locked"
        right_variant={"copy":"normal","edit":"edit","verify":"ok","restore":"normal"}[kind]
        left_col=CYAN if kind!="restore" else AMBER
        right_col=CORAL if kind=="restore" else CYAN if kind in ("verify","edit") else AMBER
        file_card(d,63,505,246,280,"ORIGINAL",left_col,left_variant)
        file_card(d,411,505,246,280,"REVISIÓN",right_col,right_variant)
        if kind=="copy": arrow(d,312,643,408,AMBER,progress)
        elif kind=="edit":
            d.line((335,650,385,650),fill="#46586A",width=4)
            centered(d,"CAMBIOS SOLO AQUÍ",(530,820),font(20,True),CYAN)
        elif kind=="verify":
            centered(d,"✓",(360,643),font(46,True),CYAN)
            centered(d,"LISTA PARA REVISAR",(530,820),font(20,True),CYAN)
        else:
            arrow(d,407,643,312,AMBER,progress)
            centered(d,"Recupera la versión base",(360,823),font(24,True),AMBER)
    # Burned-in captions are short, high contrast, and inside a conservative mobile safe area.
    d.rounded_rectangle((43,937,677,1120),radius=29,fill="#090F1D",outline="#395468",width=2)
    lines=scene["caption"]
    cy=1029-(len(lines)-1)*24
    for j,line in enumerate(lines):
        textfit(d,line,(360,cy+j*48),33,598,WHITE,True,"mm")
    # Remaining scene markers show progress, not an external-platform status.
    for j in range(n):
        xx=48+j*126
        d.rounded_rectangle((xx,1159,xx+112,1168),radius=5,fill=CYAN if j<i else "#30475A")
        if j==i:
            d.rounded_rectangle((xx,1159,xx+max(2,round(112*min(1,t/scene["seconds"]))),1168),radius=5,fill=CYAN)
    centered(d,f"{i+1} / {n}",(360,1207),font(22),MUTED)
    return im

def tts_flite_probe(phones,target):
    # This voice is EN-US; supplied Spanish phonemes are approximated deliberately.
    # This track is only for timing and editorial review, not approved narration.
    lib=ctypes.CDLL("libflite.so.1",mode=ctypes.RTLD_GLOBAL)
    vlib=ctypes.CDLL("libflite_cmu_us_slt.so.1",mode=ctypes.RTLD_GLOBAL)
    lib.flite_init()
    vlib.register_cmu_us_slt.argtypes=[ctypes.c_char_p]
    vlib.register_cmu_us_slt.restype=ctypes.c_void_p
    voice=vlib.register_cmu_us_slt(None)
    lib.flite_phones_to_speech.argtypes=[ctypes.c_char_p,ctypes.c_void_p,ctypes.c_char_p]
    lib.flite_phones_to_speech.restype=ctypes.c_float
    duration=lib.flite_phones_to_speech(phones.encode(),voice,str(target).encode())
    if duration<=0 or not target.exists(): raise ValueError("Flite synthesis failed")

def synth(scene,target,voice):
    if voice=="espeak":
        if not shutil.which("espeak-ng"): raise RuntimeError("Install the free espeak-ng package first.")
        run(["espeak-ng","-v","es","-s","144","-w",target," ".join(scene["caption"])])
    else:
        tts_flite_probe(scene["phones"],target)

def stamp_frame(frames):
    ms=round(frames*1000/FPS)
    return f"{ms//3600000:02}:{ms%3600000//60000:02}:{ms%60000//1000:02},{ms%1000:03}"

def load_manifest(path):
    manifest=json.loads(path.read_text())
    if manifest.get("publish_authorized") is not False or manifest.get("external_actions") is not False:
        raise ValueError("External actions prohibited")
    if manifest.get("music") is not None: raise ValueError("Pilot uses no music")
    scenes=manifest["scenes"]
    if len(scenes)!=5: raise ValueError("Five review scenes required")
    for s in scenes:
        if not 3<=s["seconds"]<=8 or not 1<=len(s["caption"])<=2:
            raise ValueError("Caption duration/lines")
        if len(" ".join(s["caption"]))/s["seconds"]>17 or max(map(len,s["caption"]))>34:
            raise ValueError("Unsafe caption density")
    return manifest

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--manifest",type=Path,default=Path("aula-digital/regi007/pilot.json"))
    parser.add_argument("--output",type=Path,default=Path("output/regi007"))
    parser.add_argument("--voice",choices=["espeak","flite-probe"],required=True)
    args=parser.parse_args()
    manifest=load_manifest(args.manifest)
    args.output.mkdir(parents=True,exist_ok=True)
    target=args.output/"REGI007_Piloto_Copia_Original.mp4"
    srt=args.output/"REGI007_Piloto_Copia_Original.srt"
    start=0; cues=[]
    with tempfile.TemporaryDirectory(prefix="regi007-") as tmp:
        tmp=Path(tmp); parts=[]; samples=[]; padded_clips=[]
        for i,s in enumerate(manifest["scenes"]):
            frames=round(s["seconds"]*FPS); duration=frames/FPS
            wav=tmp/f"speech{i}.wav"; synth(s,wav,args.voice)
            actual=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(wav)]).decode().strip())
            if actual>duration-.18: raise ValueError(f"Voice exceeds scene: {i}: {actual}/{duration}")
            samples.append(round(actual,3))
            padded=tmp/f"padded{i}.wav"
            run(["ffmpeg","-v","error","-y","-i",wav,"-af",f"volume=-6dB,adelay=180:all=1,apad,atrim=0:{duration:.7f}","-ar","48000","-ac","1","-c:a","pcm_s16le",padded])
            padded_clips.append(padded)
            part=tmp/f"part{i}.mp4"
            cmd=["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-map","0:v","-an","-frames:v",str(frames),"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",str(part)]
            with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
                for f in range(frames):
                    proc.stdin.write(scene_frame(s,i,len(manifest["scenes"]),f/FPS).tobytes())
                proc.stdin.close()
                if proc.wait()!=0: raise RuntimeError(f"ffmpeg failed scene {i}")
            parts.append(part)
            # Exact caption timing follows scene frame counts; captions do not overlap.
            cues.append(f"{i+1}\n{stamp_frame(start)} --> {stamp_frame(start+frames)}\n"+ "\n".join(s["caption"]))
            start+=frames
        listing=tmp/"list.txt"
        listing.write_text("".join(f"file '{p}'\n" for p in parts))
        srt.write_text("\n\n".join(cues)+"\n",encoding="utf-8")
        full=tmp/"speech.wav"
        with wave.open(str(full),"wb") as out:
            out.setparams((1,2,48000,0,"NONE","not compressed"))
            for clip,scene in zip(padded_clips,manifest["scenes"]):
                with wave.open(str(clip),"rb") as src:
                    payload=src.readframes(src.getnframes())
                desired=round(scene["seconds"]*FPS)*48000//FPS*2
                out.writeframes((payload+b"\x00"*max(0,desired-len(payload)))[:desired])
        # Captions are burned in and provided separately, avoiding a second default overlay.
        run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",listing,"-i",full,"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","96k","-movflags","+faststart",target])
    metadata={"id":manifest["id"],"voice":args.voice,"audio_review_required":True,"speech_durations_seconds":samples,"duration_scene_frames":start,"sha256":hashlib.sha256(target.read_bytes()).hexdigest(),"publish_authorized":False,"external_actions":False}
    (args.output/"manifest-render.json").write_text(json.dumps(metadata,indent=2)+"\n")
    print(json.dumps(metadata,indent=2))

if __name__=="__main__": main()
