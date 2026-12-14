#!/usr/bin/env python3
"""Create original, clearly illustrative storyboard boards for four Aula Digital Shorts. No third-party media is used."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json

OUT=Path("output/aula-visual-pilot")
W,H=720,1280
BG=(13,22,38); PANEL=(25,39,59); WHITE=(245,248,252); MUTED=(166,185,204)
CYAN=(87,213,207); ORANGE=(255,174,91); RED=(255,112,112); GREEN=(119,221,157)

PILOTS=[
 {"id":"AULA-018-S","title":"Antes de abrir un QR, comprueba esto","hook":"UN QR NO TE DICE A QUÉ WEB VAS","steps":[("1 · EJEMPLO","QR FICTICIO","Código ilustrativo\nsin enlace activo",ORANGE),("2 · REVISA","MIRA EL DOMINIO","¿Coincide con la web\nque esperabas?",CYAN),("3 · DECIDE","NO INTRODUZCAS DATOS","Si la dirección no cuadra,\ncierra y verifica por otra vía.",GREEN)]},
 {"id":"AULA-021-S","title":"Una falsa alerta de soporte","hook":"¿TE EXIGE LLAMAR AHORA MISMO?","steps":[("1 · ALERTA FICTICIA","TU EQUIPO ESTÁ INFECTADO","Llama al 900 000 000\n(EJEMPLO FICTICIO)",RED),("2 · SEÑALES","URGENCIA + TELÉFONO","No instales programas ni\ncompartas acceso remoto.",ORANGE),("3 · RESPUESTA","CIERRA Y VERIFICA","Busca el canal oficial\npor separado.",GREEN)]},
 {"id":"AULA-023-S","title":"Revisa una extensión antes de instalar","hook":"NO MIRES SOLO LAS ESTRELLAS","steps":[("1 · FICHA SIMULADA","EXTENSIÓN EJEMPLO","Desarrollador: Ejemplo Labs\nPermisos: leer sitios web",ORANGE),("2 · COMPRUEBA","¿QUÉ PERMISOS PIDE?","Revisa desarrollador,\npermisos y actualizaciones.",CYAN),("3 · ELIGE","¿REALMENTE LA NECESITAS?","Instala desde la tienda oficial\ny limita los permisos.",GREEN)]},
 {"id":"AULA-024-S","title":"Cómo comprobar una imagen con IA","hook":"UN DETECTOR NO ES UNA PRUEBA","steps":[("1 · IMAGEN DE EJEMPLO","ORIGEN DESCONOCIDO","La imagen por sí sola\nno confirma su procedencia.",ORANGE),("2 · CONTRASTA","BUSCA EL CONTEXTO","Comprueba autor, fecha,\nfuente y otras publicaciones.",CYAN),("3 · CONCLUSIÓN","SEPARA INDICIOS DE PRUEBAS","Los detectores pueden fallar.\nNo afirmes más de lo que sabes.",GREEN)]}
]

def font(size,bold=False):
 paths=["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"]
 for p in paths:
  if Path(p).exists(): return ImageFont.truetype(p,size)
 return ImageFont.load_default()

def centered(draw,text,y,f,fill=WHITE):
 box=draw.textbbox((0,0),text,font=f); draw.text(((W-(box[2]-box[0]))//2,y),text,font=f,fill=fill)

def draw_board(item):
 im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
 d.rounded_rectangle((30,30,W-30,H-30),radius=34,fill=PANEL,outline=(57,83,111),width=3)
 d.text((62,65),"AULA DIGITAL  /  CON REGI",font=font(24,True),fill=CYAN)
 d.text((62,112),item["id"],font=font(18,True),fill=MUTED)
 centered(d,item["title"],170,font(30,True))
 d.rounded_rectangle((58,245,W-58,410),radius=22,fill=(38,54,76))
 centered(d,"GANCHO · 0–2 s",267,font(17,True),CYAN)
 centered(d,item["hook"],315,font(27,True))
 y=445
 for label,headline,body,accent in item["steps"]:
  d.rounded_rectangle((58,y,W-58,y+210),radius=22,fill=(18,31,49),outline=accent,width=3)
  d.rounded_rectangle((82,y+20,260,y+55),radius=12,fill=accent)
  d.text((96,y+26),label,font=font(15,True),fill=BG)
  centered(d,headline,y+78,font(24,True))
  for j,line in enumerate(body.splitlines()): centered(d,line,y+125+j*34,font(19),MUTED)
  y+=230
 d.rounded_rectangle((58,1160,W-58,1220),radius=16,fill=(35,53,73))
 centered(d,"STORYBOARD ILUSTRATIVO · NO ES UNA CAPTURA REAL",1178,font(14,True),MUTED)
 return im

def main():
 OUT.mkdir(parents=True,exist_ok=True)
 cards=[]
 for item in PILOTS:
  im=draw_board(item); path=OUT/(item["id"]+"_storyboard.png"); im.save(path,optimize=True); cards.append((item["id"],path))
 # Four-up contact sheet, each panel reduced to a clear preview.
 thumb_w,thumb_h=270,480
 sheet=Image.new("RGB",(thumb_w*2+60,thumb_h*2+90),BG)
 sd=ImageDraw.Draw(sheet)
 for i,(ident,path) in enumerate(cards):
  x=20+(i%2)*(thumb_w+20); y=20+(i//2)*(thumb_h+25)
  thumb=Image.open(path).resize((thumb_w,thumb_h))
  sheet.paste(thumb,(x,y))
 sheet.save(OUT/"AULA_DIGITAL_VISUAL_PILOT_CONTACT_SHEET.jpg",quality=90)
 (OUT/"manifest.json").write_text(json.dumps({"pilot":"Aula Digital visual pilot v1","illustrative_only":True,"publishing_authorized":False,"external_actions":False,"items":[{"id":i,"storyboard":p.name} for i,p in cards]},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(f"Generated {len(cards)} illustrative storyboards in {OUT}")

if __name__=="__main__": main()
