#!/usr/bin/env python3
"""Render four original animated Aula Digital pilot drafts with Spanish synthetic narration."""
from pathlib import Path
import json, shutil, subprocess, tempfile, wave
from PIL import Image, ImageDraw, ImageFont

OUT=Path("output/aula-visual-video-pilot")
W,H=720,1280
BG=(13,22,38); PANEL=(25,39,59); WHITE=(245,248,252); MUTED=(166,185,204)
CYAN=(87,213,207); ORANGE=(255,174,91); RED=(255,112,112); GREEN=(119,221,157)
RATE=22050
PILOTS=[
 {"id":"AULA-018-S","title":"Antes de abrir un QR, comprueba esto","scenes":[
  ("UN QR NO TE DICE A QUÉ WEB VAS","Un código QR puede ocultar una dirección que no esperas.",CYAN),
  ("EJEMPLO FICTICIO","Imagina que escaneas un código y aparece una dirección desconocida.",ORANGE),
  ("REVISA EL DOMINIO","Comprueba que la dirección coincide con la web que querías visitar.",CYAN),
  ("NO INTRODUZCAS DATOS","Si algo no cuadra, cierra y verifica por otra vía.",GREEN)]},
 {"id":"AULA-021-S","title":"Una falsa alerta de soporte","scenes":[
  ("¿TE EXIGE LLAMAR AHORA?","Una ventana inesperada dice que tu equipo está infectado.",RED),
  ("ALERTA FICTICIA","Los mensajes que meten prisa y muestran teléfonos inesperados son una señal de alarma.",ORANGE),
  ("NO DES ACCESO","No instales programas ni permitas control remoto por una ventana inesperada.",CYAN),
  ("CIERRA Y VERIFICA","Busca el canal oficial por separado. No uses el teléfono del aviso.",GREEN)]},
 {"id":"AULA-023-S","title":"Revisa una extensión antes de instalar","scenes":[
  ("NO MIRES SOLO LAS ESTRELLAS","Antes de instalar una extensión, dedica unos segundos a revisar su ficha.",CYAN),
  ("QUIÉN LA PUBLICA","Comprueba quién es el desarrollador y si la fuente es la tienda oficial.",ORANGE),
  ("REVISA LOS PERMISOS","Pregunta si necesita acceder a todos los sitios web para hacer su función.",RED),
  ("ELIGE CON CRITERIO","Instala solo lo necesario y revisa sus permisos y actualizaciones.",GREEN)]},
 {"id":"AULA-024-S","title":"Cómo comprobar una imagen con IA","scenes":[
  ("UN DETECTOR NO ES UNA PRUEBA","Una herramienta automática no puede confirmar por sí sola el origen de una imagen.",CYAN),
  ("BUSCA EL CONTEXTO","Comprueba quién la publicó, cuándo apareció y dónde se compartió primero.",ORANGE),
  ("CONTRASTA FUENTES","Busca otras fuentes independientes y comprueba si cuentan la misma historia.",CYAN),
  ("SEPARA INDICIOS DE PRUEBAS","Los detectores pueden equivocarse. Explica qué has podido verificar.",GREEN)]}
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

def slide(item,idx,headline,voice,accent,path):
 im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
 # Original graphic elements; no third-party imagery or logos.
 d.rounded_rectangle((28,28,W-28,H-28),radius=34,fill=PANEL,outline=(57,83,111),width=3)
 d.text((62,65),"AULA DIGITAL  /  CON REGI",font=font(23,True),fill=CYAN)
 d.text((62,112),item["id"],font=font(18,True),fill=MUTED)
 d.rounded_rectangle((58,225,W-58,940),radius=30,fill=(18,31,49),outline=accent,width=4)
 d.ellipse((W//2-82,295,W//2+82,459),outline=accent,width=10)
 d.text((W//2-35,333),str(idx+1),font=font(86,True),fill=accent)
 lines=wrap(d,headline,font(34,True),W-160)
 y=510
 for line in lines:
  box=d.textbbox((0,0),line,font=font(34,True)); d.text(((W-(box[2]-box[0]))//2,y),line,font=font(34,True),fill=WHITE); y+=48
 body=wrap(d,voice,font(23),W-170)
 y=max(y+30,680)
 for line in body:
  box=d.textbbox((0,0),line,font=font(23)); d.text(((W-(box[2]-box[0]))//2,y),line,font=font(23),fill=MUTED); y+=38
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
   scene_files=[]; wav_files=[]; durations=[]
   for i,(headline,voice,accent) in enumerate(item["scenes"]):
    png=tmp/f"{item['id']}-{i}.png"; slide(item,i,headline,voice,accent,png)
    wav0=tmp/f"{item['id']}-{i}-raw.wav"; wav=tmp/f"{item['id']}-{i}.wav"
    run(["espeak-ng","-v","es","-s","150","-a","155","-w",str(wav0),voice])
    run(["ffmpeg","-y","-loglevel","error","-i",str(wav0),"-ar",str(RATE),"-ac","1",str(wav)])
    with wave.open(str(wav),"rb") as f: speech=f.getnframes()/f.getframerate()
    duration=max(4.5,speech+0.65)
    scene_files.append(png); wav_files.append(wav); durations.append(duration)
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
   dest=OUT/f"{item['id']}_visual_pilot.mp4"
   run(["ffmpeg","-y","-loglevel","error","-i",str(silent),"-i",str(voiceout),"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-af","alimiter=limit=0.80:level=false","-b:a","128k","-shortest","-movflags","+faststart",str(dest)])
   probe=json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type,width,height","-show_entries","format=duration","-of","json",str(dest)],check=True,capture_output=True,text=True).stdout)
   vs=[s for s in probe["streams"] if s["codec_type"]=="video"]; aus=[s for s in probe["streams"] if s["codec_type"]=="audio"]
   if not vs or not aus or (vs[0]["width"],vs[0]["height"])!=(720,1280): raise RuntimeError(f"Invalid output streams or dimensions: {dest}")
   records.append({"id":item["id"],"file":dest.name,"duration_seconds":round(float(probe["format"]["duration"]),2),"resolution":"720x1280","video":True,"audio":True,"owner_review_required":True})
 manifest={"pilot":"Aula Digital animated visual pilot v1","publishing_authorized":False,"external_actions":False,"synthetic_voice":"eSpeak NG Spanish; subjective listening review still required","items":records}
 (OUT/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(f"PASS: rendered {len(records)} animated vertical drafts with synthetic Spanish narration; publication gates closed.")

if __name__=="__main__": main()
