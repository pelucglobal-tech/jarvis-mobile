"""Shared varied visual layouts for REGI Aula Digital Shorts."""
from __future__ import annotations
import hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H=720,1280
PALETTES=[
 ((12,27,48),(38,89,105),(112,220,204),(246,249,250)),
 ((34,24,57),(92,58,119),(244,184,96),(255,249,239)),
 ((17,48,44),(40,105,82),(188,225,129),(248,250,242)),
 ((54,31,29),(126,65,52),(247,174,120),(255,247,239)),
 ((24,37,75),(54,82,145),(132,190,255),(247,250,255)),
 ((48,39,20),(112,91,42),(242,210,111),(255,251,235)),
]
def _font(size,bold=False):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    if not Path(p).exists():
        p="/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"
    return ImageFont.truetype(p,size) if Path(p).exists() else ImageFont.load_default()
def _wrap(draw,text,font,width):
    lines=[]
    for para in text.splitlines():
        line=""
        for word in para.split():
            test=(line+" "+word).strip()
            if line and draw.textbbox((0,0),test,font=font)[2]>width:
                lines.append(line); line=word
            else: line=test
        if line: lines.append(line)
    return lines
def make_aula_slide(item,cue,index,total,path):
    key=str(item.get("id",""))+"|"+str(item.get("title",""))
    variant=int(hashlib.sha256(key.encode()).hexdigest()[:8],16)%len(PALETTES)
    bg,accent,highlight,fg=PALETTES[variant]
    im=Image.new("RGB",(W,H),bg); d=ImageDraw.Draw(im)
    # Distinct editorial compositions: split panel, top band, or offset frame.
    if variant%3==0:
        d.rectangle((0,0,22,H),fill=highlight); d.ellipse((W-240,-110,W+80,210),fill=accent)
        title_y=190; text_box=(52,480,W-52,1030)
    elif variant%3==1:
        d.rectangle((0,0,W,330),fill=accent); d.ellipse((-130,H-390,250,H+10),fill=accent)
        title_y=90; text_box=(58,420,W-58,1040)
    else:
        d.rounded_rectangle((28,28,W-28,H-28),radius=52,outline=highlight,width=5)
        d.polygon([(W-210,0),(W,0),(W,310)],fill=accent)
        title_y=170; text_box=(62,455,W-62,1050)
    d.text((58,62),"AULA DIGITAL",font=_font(25,True),fill=highlight)
    d.text((58,101),"APRENDE · APLICA · AVANZA",font=_font(15,True),fill=fg)
    d.rounded_rectangle((58,145,250,153),radius=4,fill=highlight)
    title_lines=_wrap(d,item.get("title",""),_font(25,True),W-116)[:3]
    y=title_y
    for line in title_lines:
        d.text((58,y),line,font=_font(25,True),fill=fg); y+=36
    left,top,right,bottom=text_box
    d.rounded_rectangle((left,top,right,bottom),radius=34,fill=accent,outline=highlight,width=3)
    lines=_wrap(d,cue.get("text",""),_font(45,True),right-left-72)
    line_h=62
    y=max(top+36,top+(bottom-top-len(lines)*line_h)//2)
    for line in lines[:8]:
        box=d.textbbox((0,0),line,font=_font(45,True))
        d.text(((W-(box[2]-box[0]))//2,y),line,font=_font(45,True),fill=fg); y+=line_h
    d.text((58,H-112),"BORRADOR · VOZ SINTÉTICA · REVISIÓN PENDIENTE",font=_font(14,True),fill=fg)
    d.rounded_rectangle((58,H-78,W-58,H-66),radius=6,fill=accent)
    progress=58+int((W-116)*(index+1)/max(total,1))
    d.rounded_rectangle((58,H-78,progress,H-66),radius=6,fill=highlight)
    im.save(path,format="PNG",optimize=True)
