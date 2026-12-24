#!/usr/bin/env python3
"""Render four original animated Aula Digital pilot drafts with Spanish synthetic narration."""
from pathlib import Path
import json, shutil, subprocess, tempfile, wave, textwrap
from PIL import Image, ImageDraw, ImageFont

OUT=Path("output/aula-visual-video-pilot")
W,H=720,1280
BG=(13,22,38); PANEL=(25,39,59); WHITE=(245,248,252); MUTED=(166,185,204)
CYAN=(87,213,207); ORANGE=(255,174,91); RED=(255,112,112); GREEN=(119,221,157)
RATE=22050
PILOTS=[
 {"id":"AULA-025-S","title":"Pide una comparación útil a la IA","scenes":[
  ("DEFINE QUÉ BUSCAS","Explica qué quieres conseguir y qué límites tienes.",CYAN),
  ("COMPARA CON CRITERIOS","Pide ventajas, inconvenientes y criterios claros.",ORANGE),
  ("SEPARA HECHOS Y DUDAS","Distingue datos, estimaciones y preguntas pendientes.",CYAN),
  ("VERIFICA ANTES DE DECIDIR","Comprueba precios y condiciones en fuentes oficiales.",GREEN)]},
 {"id":"AULA-026-S","title":"Convierte una tarea repetida en una lista","scenes":[
  ("ELIGE UNA TAREA REPETIDA","Piensa en algo que haces a menudo, como preparar un pedido.",CYAN),
  ("EXPLICA LOS PASOS","Describe el resultado, los pasos y los errores que quieres evitar.",ORANGE),
  ("PIDE UNA LISTA ORDENADA","Solicita pasos claros y una comprobación al final.",CYAN),
  ("PRUEBA Y CORRIGE","Ensaya con un caso ficticio y corrige lo que falte.",GREEN)]},
 {"id":"AULA-027-S","title":"Revisa un texto creado con IA","scenes":[
  ("SONAR BIEN NO ES BASTANTE","Un texto bien escrito no siempre es correcto.",CYAN),
  ("SEPARA DATOS Y OPINIONES","Identifica afirmaciones, datos y opiniones.",ORANGE),
  ("COMPRUEBA LO IMPORTANTE","Revisa nombres, cifras y enlaces con fuentes fiables.",CYAN),
  ("NO DES POR CIERTO LO DUDOSO","Si no puedes verificarlo, no lo presentes como un hecho.",GREEN)]},
 {"id":"AULA-028-S","title":"Diseña un vídeo educativo en cuatro pasos","scenes":[
  ("UNA IDEA POR VÍDEO","Un vídeo corto no necesita diez ideas.",CYAN),
  ("PREGUNTA Y EXPLICA","Empieza con una pregunta y explica una sola idea.",ORANGE),
  ("MUESTRA UN EJEMPLO","Prepara la locución y los subtítulos con un ejemplo claro.",CYAN),
  ("REVISA ANTES DE PUBLICAR","Comprueba accesibilidad y derechos antes de publicar.",GREEN)]}
]

def font(sz,bold=False):
 p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
 return ImageFont.truetype(p,sz)

def wrap(draw,text,f,maxw):
 words=text.split(); lines=[]; cur=""
 for word in words:
  test=(cur+" "+word).strip()
  if draw.textbbox((0,0),test,font=f)[2] <= maxw: cur=test
  else:
   if cur: lines.append(cur)
   cur=word
 if cur: lines.append(cur)
 return lines

def draw_topic_art(d,item,idx,accent):
 cx,cy=W//2,377
 if item["id"]=="AULA-025-S":
  d.rounded_rectangle((cx-155,cy-95,cx-12,cy+95),radius=18,outline=accent,width=7)
  d.rounded_rectangle((cx+12,cy-95,cx+155,cy+95),radius=18,outline=ORANGE,width=7)
  d.text((cx-118,cy-48),"A",font=font(54,True),fill=accent)
  d.text((cx+48,cy-48),"B",font=font(54,True),fill=ORANGE)
  d.line((cx-110,cy+35,cx-55,cy+35),fill=WHITE,width=7)
  d.line((cx+48,cy+35,cx+110,cy+35),fill=WHITE,width=7)
 elif item["id"]=="AULA-026-S":
  d.rounded_rectangle((cx-120,cy-105,cx+120,cy+105),radius=20,outline=accent,width=7)
  for yy in (cy-55,cy,cy+55):
   d.rounded_rectangle((cx-85,yy-13,cx-59,yy+13),radius=5,outline=GREEN,width=5)
   d.line((cx-35,yy,cx+75,yy),fill=WHITE,width=7)
 elif item["id"]=="AULA-027-S":
  d.rounded_rectangle((cx-100,cy-115,cx+70,cy+115),radius=14,outline=accent,width=7)
  for yy in (cy-55,cy-10,cy+35):
   d.line((cx-65,yy,cx+35,yy),fill=WHITE,width=7)
  d.ellipse((cx+35,cy+20,cx+145,cy+130),outline=ORANGE,width=12)
  d.line((cx+122,cy+108,cx+170,cy+156),fill=ORANGE,width=12)
 elif item["id"]=="AULA-028-S":
  d.rounded_rectangle((cx-145,cy-100,cx+145,cy+100),radius=22,outline=accent,width=8)
  d.polygon([(cx-35,cy-55),(cx+65,cy),(cx-35,cy+55)],fill=accent)
 elif item["id"]=="AULA-018-S":
  # Synthetic QR-like matrix; intentionally not a scannable code.
  d.rounded_rectangle((cx-72,cy-72,cx+72,cy+72),radius=10,outline=accent,width=7)
  for ox,oy in [(-48,-48),(20,-48),(-48,20)]:
   d.rectangle((cx+ox,cy+oy,cx+ox+40,cy+oy+40),outline=accent,width=7)
   d.rectangle((cx+ox+12,cy+oy+12,cx+ox+28,cy+oy+28),fill=accent)
  for x,y in [(-2,-30),(25,4),(-4,35),(38,40),(5,5)]:
   d.rectangle((cx+x,cy+y,cx+x+10,cy+y+10),fill=accent)
 elif item["id"]=="AULA-021-S":
  d.polygon([(cx,cy-86),(cx-90,cy+72),(cx+90,cy+72)],outline=accent,fill=(48,35,46))
  d.text((cx-16,cy-43),"!",font=font(100,True),fill=accent)
 elif item["id"]=="AULA-023-S":
  d.rounded_rectangle((cx-78,cy-72,cx+78,cy+72),radius=25,outline=accent,width=8)
  d.ellipse((cx-20,cy-20,cx+20,cy+20),fill=accent)
  d.rectangle((cx-10,cy-82,cx+10,cy-60),fill=accent)
  d.rectangle((cx-10,cy+60,cx+10,cy+82),fill=accent)
  d.rectangle((cx-88,cy-10,cx-66,cy+10),fill=accent)
  d.rectangle((cx+66,cy-10,cx+88,cy+10),fill=accent)
 else:
  d.rounded_rectangle((cx-100,cy-70,cx+100,cy+70),radius=18,outline=accent,width=8)
  d.ellipse((cx+42,cy-45,cx+68,cy-19),fill=accent)
  d.polygon([(cx-78,cy+48),(cx-25,cy-5),(cx+10,cy+30),(cx+42,cy-2),(cx+80,cy+48)],fill=accent)

def slide(item,idx,headline,voice,accent,path):
 im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
 # Original graphic elements; no third-party imagery or logos.
 d.rounded_rectangle((28,28,W-28,H-28),radius=34,fill=PANEL,outline=(57,83,111),width=3)
 d.text((62,65),"AULA DIGITAL  /  CON REGI",font=font(23,True),fill=CYAN)
 d.text((62,112),item["id"],font=font(18,True),fill=MUTED)
 d.rounded_rectangle((58,225,W-58,940),radius=30,fill=(18,31,49),outline=accent,width=4)
 draw_topic_art(d,item,idx,accent)
 lines=wrap(d,headline,font(34,True),W-160)
 y=510
 for line in lines:
  box=d.textbbox((0,0),line,font=font(34,True)); d.text(((W-(box[2]-box[0]))//2,y),line,font=font(34,True),fill=WHITE); y+=48
 d.rounded_rectangle((58,1000,W-58,1120),radius=22,fill=(38,54,76))
 footer="EJEMPLO ILUSTRATIVO" if idx==1 and item["id"] in ("AULA-018-S","AULA-021-S","AULA-023-S","AULA-024-S") else "APRENDE · COMPRUEBA · DECIDE"
 box=d.textbbox((0,0),footer,font=font(20,True)); d.text(((W-(box[2]-box[0]))//2,1045),footer,font=font(20,True),fill=accent)
 d.text((62,1170),"BORRADOR PARA REVISIÓN · NO PUBLICADO",font=font(15,True),fill=MUTED)
 im.save(path)

def run(cmd): subprocess.run(cmd,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)

def main():
 for exe in ("ffmpeg","ffprobe","espeak-ng"):
  if not shutil.which(exe): raise RuntimeError(f"Missing required tool: {exe}")
 OUT.mkdir(parents=True,exist_ok=True)
 records=[]
 with tempfile.TemporaryDirectory(prefix="regi-visual-") as td:
  tmp=Path(td)
  for item in PILOTS:
   scene_files=[]; wav_files=[]; durations=[]; speech_durations=[]; srt_cues=[]; elapsed=0.0
   for i,(headline,voice,accent) in enumerate(item["scenes"]):
    png=tmp/f"{item['id']}-{i}.png"; slide(item,i,headline,voice,accent,png)
    wav0=tmp/f"{item['id']}-{i}-raw.wav"; wav=tmp/f"{item['id']}-{i}.wav"
    run(["espeak-ng","-v","es","-s","150","-a","155","-w",str(wav0),voice])
    run(["ffmpeg","-y","-loglevel","error","-i",str(wav0),"-ar",str(RATE),"-ac","1",str(wav)])
    with wave.open(str(wav),"rb") as f: speech=f.getnframes()/f.getframerate()
    duration=max(4.5,speech+0.65)
    scene_files.append(png); wav_files.append(wav); durations.append(duration); speech_durations.append(speech)
    srt_cues.append((elapsed,elapsed+speech,voice))
    elapsed+=duration
   # Create one gently animated scene per card, then concatenate the scenes.
   clips=[]
   for i,(png,dur) in enumerate(zip(scene_files,durations)):
    clip=tmp/f"{item['id']}-{i}.mp4"; frames=max(1,round(dur*25))
    vf=f"zoompan=z='min(zoom+0.0007,1.035)':d={frames}:s=720x1280:fps=25,format=yuv420p"
    run(["ffmpeg","-y","-loglevel","error","-loop","1","-i",str(png),"-vf",vf,"-t",f"{dur:.3f}","-an","-c:v","libx264","-preset","ultrafast","-pix_fmt","yuv420p",str(clip)])
    clips.append(clip)
   concat=tmp/f"{item['id']}-list.txt"
   concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips),encoding="utf-8")
   silent=tmp/f"{item['id']}-silent.mp4"
   run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(silent)])
   # Assemble narration with a short silence at each scene boundary.
   voiceout=tmp/f"{item['id']}-voice.wav"
   with wave.open(str(wav_files[0]),"rb") as first: params=first.getparams()
   with wave.open(str(voiceout),"wb") as out:
    out.setparams(params)
    for wav,dur in zip(wav_files,durations):
     with wave.open(str(wav),"rb") as f: frames=f.readframes(f.getnframes())
     out.writeframes(frames)
     silence=max(0,int((dur-len(frames)/(RATE*2))*RATE))
     out.writeframes(b"\x00\x00"*silence)
   srt_path=OUT/f"{item['id']}_visual_pilot.srt"
   def stamp(seconds):
    ms=round(seconds*1000); hh,ms=divmod(ms,3600000); mm,ms=divmod(ms,60000); ss,ms=divmod(ms,1000)
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"
   with srt_path.open("w",encoding="utf-8") as sf:
    for n,(start,end,caption) in enumerate(srt_cues,1):
      sf.write(f"{n}\n{stamp(start)} --> {stamp(end)}\n{caption}\n\n")
   # ASS subtitles use a fixed lower safe area above the footer; SRT remains as a separate file.
   ass_path=tmp/f"{item['id']}.ass"
   def ass_time(seconds):
    total=round(seconds*100); hh,rem=divmod(total,360000); mm,rem=divmod(rem,6000); ss,cs=divmod(rem,100)
    return f"{hh}:{mm:02d}:{ss:02d}.{cs:02d}"
   ass_lines=["[Script Info]","ScriptType: v4.00+","PlayResX: 720","PlayResY: 1280","WrapStyle: 0","ScaledBorderAndShadow: yes","",
    "[V4+ Styles]","Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    "Style: Default,DejaVu Sans,28,&H00FFFFFF,&H000000FF,&H00000000,&H99000000,0,0,0,0,100,100,0,0,3,1.5,0,2,42,42,350,1","",
    "[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
   for start,end,caption in srt_cues:
    caption_lines=textwrap.wrap(caption,width=38,break_long_words=False,break_on_hyphens=False)
    caption_text=r"\N".join(caption_lines)
    ass_lines.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Default,,0,0,0,,{{\\an2\\pos(360,930)}}{caption_text}")
   ass_path.write_text("\n".join(ass_lines)+"\n",encoding="utf-8")
   captioned=tmp/f"{item['id']}-captioned.mp4"
   subtitle_filter=f"ass={ass_path.as_posix()}"
   run(["ffmpeg","-y","-loglevel","error","-i",str(silent),"-vf",subtitle_filter,"-c:v","libx264","-preset","ultrafast","-crf","23","-pix_fmt","yuv420p","-an",str(captioned)])
   dest=OUT/f"{item['id']}_visual_pilot.mp4"
   run(["ffmpeg","-y","-loglevel","error","-i",str(captioned),"-i",str(voiceout),"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-af","alimiter=limit=0.80:level=false","-b:a","128k","-shortest","-movflags","+faststart",str(dest)])
   probe=json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type,width,height","-show_entries","format=duration","-of","json",str(dest)],check=True,capture_output=True,text=True).stdout)
   vs=[s for s in probe["streams"] if s["codec_type"]=="video"]; aus=[s for s in probe["streams"] if s["codec_type"]=="audio"]
   if not vs or not aus or (vs[0]["width"],vs[0]["height"])!=(720,1280): raise RuntimeError(f"Invalid output streams or dimensions: {dest}")
   records.append({"id":item["id"],"file":dest.name,"subtitle_file":srt_path.name,"subtitle_cues":len(srt_cues),"duration_seconds":round(float(probe["format"]["duration"]),2),"resolution":"720x1280","video":True,"audio":True,"owner_review_required":True})
 manifest={"pilot":"Aula Digital animated visual pilot v4","publishing_authorized":False,"external_actions":False,"sales_enabled":False,"spending_eur":0,"editorial_approved":False,"commercially_validated":False,"owner_review_required":True,"synthetic_voice":"eSpeak NG Spanish; subjective listening review still required","limitations":["Synthetic narration requires human listening review for pronunciation, pacing and naturalness.","Educational claims require source verification and editorial review.","No rights clearance, commercial validation or publication approval is implied."],"items":records}
 (OUT/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(f"PASS: rendered {len(records)} animated vertical drafts with synthetic Spanish narration; publication gates closed.")

if __name__=="__main__": main()
