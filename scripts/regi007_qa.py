#!/usr/bin/env python3
"""Read-only local audio/video/subtitle QA. Pass proves format, not voice intelligibility."""
import argparse
import array
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path
from regi007_render import FPS, load_manifest

def inspect(video, srt, manifest):
    expected=load_manifest(manifest)
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)]))
    streams={s["codec_type"]:s for s in probe["streams"]}
    v,a=streams["video"],streams["audio"]
    checks={}
    checks["video_720x1280_h264_yuv420p"]=v["width"]==720 and v["height"]==1280 and v["codec_name"]=="h264" and v["pix_fmt"]=="yuv420p"
    checks["audio_aac_mono_48k"]=a["codec_name"]=="aac" and a["channels"]==1 and int(a["sample_rate"])==48000
    checks["no_duplicate_subtitle_overlay"]="subtitle" not in streams
    target_frames=sum(round(scene["seconds"]*FPS) for scene in expected["scenes"])
    target_dur=target_frames/FPS
    checks["video_frame_count"]=int(v["nb_frames"])==target_frames
    checks["duration_within_1_frame"]=abs(float(probe["format"]["duration"])-target_dur)<=1/FPS+.005
    blocks=re.split(r"\n\s*\n",srt.read_text().strip())
    def sec(stamp): 
        h,m,s=stamp.replace(",",".").split(":")
        return int(h)*3600+int(m)*60+float(s)
    times=[]
    checks["five_captions_exact_script"]=len(blocks)==len(expected["scenes"]) and all(block.splitlines()[2:]==scene["caption"] for block,scene in zip(blocks,expected["scenes"]))
    for b in blocks:
        start,end=b.splitlines()[1].split(" --> ")
        times.append((sec(start),sec(end)))
    checks["monotonic_nonoverlapping_cues"]=len(times)==5 and times[0][0]==0 and all(end>start for start,end in times) and all(0<=times[i][0]-times[i-1][1]<=.002 for i in range(1,len(times)))
    checks["caption_duration_aligned"]=abs(times[-1][1]-target_dur)<.002
    checks["caption_reading_density"]=all(len(" ".join(b.splitlines()[2:]))/(end-start)<=17 for b,(start,end) in zip(blocks,times))
    pcm=array.array("h")
    pcm.frombytes(subprocess.check_output(["ffmpeg","-v","error","-i",str(video),"-map","0:a","-ar","48000","-ac","1","-f","s16le","-"]))
    samples=[pcm[round(start*48000):round(end*48000)] for start,end in times]
    rms=[round(20*math.log10(max(1,math.sqrt(sum(i*i for i in part)/len(part)))/32768),2) for part in samples]
    peak=round(20*math.log10(max(1,max(map(abs,pcm)))/32768),2)
    checks["all_scenes_audio_present"]=all(level>-40 for level in rms)
    checks["peak_under_minus_1dBFS"]=peak<=-1
    # Decoding entire video must complete without FFmpeg errors.
    checks["full_video_decode"]=subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(video),"-map","0:v","-f","null","-"],capture_output=True).returncode==0
    return {"passed":sum(checks.values()),"total":len(checks),"checks":checks,"video_frames":int(v["nb_frames"]),"duration_seconds":float(probe["format"]["duration"]),"scene_audio_rms_dbfs":rms,"audio_peak_dbfs":peak,"sha256":hashlib.sha256(video.read_bytes()).hexdigest(),"human_review_required":["intelligibility/accent of synthetic voice","editorial release and rights"],"publish_authorized":False}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--video",type=Path,required=True)
    p.add_argument("--srt",type=Path,required=True)
    p.add_argument("--manifest",type=Path,default=Path("aula-digital/regi007/pilot.json"))
    p.add_argument("--report",type=Path,required=True)
    args=p.parse_args()
    res=inspect(args.video,args.srt,args.manifest)
    args.report.write_text(json.dumps(res,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(res,ensure_ascii=False,indent=2))
    raise SystemExit(0 if res["passed"]==res["total"] else 1)
