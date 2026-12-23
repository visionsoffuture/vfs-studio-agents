"""VFS local postproduction. Trusted local manifests only. Times are output frames."""
import json, sys, subprocess, shutil, math, re, os
from pathlib import Path


def ff(*args, log=False):
    exe = shutil.which("ffmpeg")
    if not exe:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
    p = subprocess.run([exe, "-nostdin", "-hide_banner", "-n", *map(str,args)],
                       stderr=subprocess.PIPE, encoding="utf8", errors="replace")
    if p.returncode:
        raise ValueError(p.stderr[-1400:])
    return p.stderr if log else ""


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def lint(p):
    fps, total = p["fps"], p["frames"]
    check(type(fps) is int and 1 <= fps <= 120, "fps")
    check(type(total) is int and total > 0, "duration")
    check(all(type(x) is int and 0 < x <= 8192 and x%2==0 for x in p["size"]) and len(p["size"])==2, "size")
    pos, state = 0, None
    for i,s in enumerate(p["shots"]):
        tag = "shot "+str(i+1)
        check(all(type(s[k]) is int and s[k]>=0 for k in ("in","length")) and s["length"], tag+" timing")
        check(state is None or state==s["start"] or s.get("bridge"), tag+" unmotivated pose change")
        state = s["end"]
        for actor,traits in s["traits"].items():
            check(p["cast"][actor]["traits"]==traits,tag+" identity drift "+actor)
        objects = s["objects"]
        check(sorted(objects)==sorted(s["plate"]+s["refs"]),tag+" duplicate/missing prop or mixed reference")
        for word in s["forbid"]:
            check(word.casefold() not in s["prompt"].casefold(), tag+" stale prompt: "+word)
        if s.get("local_light"):
            check(s["camera"]=="locked" and s["local_light"]=="post", tag+" use locked lighting plate")
        pos+=s["length"]
    check(pos==total,"wrong total frames")
    for a in p["audio"]:
        check(type(a["at"]) is int and 0<=a["at"]<total,"audio offset")
        check(type(a["gain"]) in (float,int) and -90<=a["gain"]<=12,"gain")
        if "actor" in a:
            check(a["voice"]==p["cast"][a["actor"]]["voice"],"voice drift")
            check(type(a["until"]) is int and a["at"]<a["until"]<=total,"voice window")
            if "mouth" in a:
                start,end=a["mouth"]
                check(abs(start-a["at"])<=2 and abs(end-a["until"])<=2,"lip window mismatch")
    last=0
    for a,b,t in p["cues"]:
        check(type(a) is int and type(b) is int and last<=a<b<=total and t.strip() and len(t.splitlines())<=2,"caption overlap/range")
        last=b
    return "Plan OK. Verify actual pixels, pronunciation and rights separately."


def srt(p,out):
    def tc(f):
        sec,ms=divmod(round(f*1000/p["fps"]),1000)
        h,sec=divmod(sec,3600)
        return f"{h:02}:{sec//60:02}:{sec%60:02},{ms:03}"
    with Path(out).open("x",encoding="utf-8-sig") as file:
        for i,(a,b,t) in enumerate(p["cues"],1):
            file.write(f"{i}\n{tc(a)} --> {tc(b)}\n{t}\n\n")


def frames(file,fps):
    log=ff("-i",file,"-map","0:v:0","-vf",f"fps={fps}","-an","-f","null","-",log=True)
    return int(re.findall(r"frame=\s*(\d+)",log)[-1])


def duration(file):
    log=ff("-i",file,"-map","0:a:0","-af","asetpts=N/SR/TB,ashowinfo","-f","null","-",log=True)
    t,hz,n=re.findall(r"pts_time:([\d.e+-]+).*?rate:(\d+) nb_samples:(\d+)",log)[-1]
    return float(t)+int(n)/int(hz)


def render(p,root,out):
    fps,n=p["fps"],p["frames"]
    w,h=p["size"]
    args,filters,labels=[],[],[]
    for i,s in enumerate(p["shots"]):
        src=root/s["file"]
        check(src.is_file() and frames(src,fps)>=s["in"]+s["length"],"short or missing source "+str(src))
        args+=["-i",src]
        filters.append(f"[{i}:v]fps={fps},trim=start_frame={s['in']}:end_frame={s['in']+s['length']},setpts=PTS-STARTPTS,scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p[v{i}]")
        labels.append(f"[v{i}]")
    filters.append("".join(labels)+f"concat=n={len(labels)}:v=1:a=0[v]")
    filters.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={n/fps}[bed]")
    tracks=["[bed]"]
    for i,a in enumerate(p["audio"]):
        src=root/a["file"]
        check(src.is_file(),"missing audio")
        if "actor" in a:
            check(duration(src)*fps<=a["until"]-a["at"]+0.01,"voice exceeds slot; retake or extend")
        idx=len(labels)+i
        args+=["-i",src]
        delay=round(a["at"]*48000/fps)
        filters.append(f"[{idx}:a]aresample=48000,asetpts=PTS-STARTPTS,volume={a['gain']}dB,adelay={delay}S:all=1[a{i}]")
        tracks.append(f"[a{i}]")
    filters.append("".join(tracks)+f"amix=inputs={len(tracks)}:duration=first:normalize=0,alimiter=limit=0.89:latency=1[a]")
    ff(*args,"-filter_complex",";".join(filters),"-map","[v]","-map","[a]","-c:v","libx264","-crf","17","-c:a","aac","-b:a","192k","-movflags","+faststart",out)
    check(frames(out,fps)==n and abs(duration(out)-n/fps)<max(0.05,1/fps),"output duration mismatch")
    return f"{n} frames at {fps} fps | {duration(out):.3f}s decoded audio"

def scan(file):
    raw=ff("-i",file,"-vf","blackdetect=d=0.16,freezedetect=d=0.6:n=-50dB","-an","-f","null","-",log=True)
    if "Audio:" in raw:
        raw+=ff("-i",file,"-vn","-af","silencedetect=n=-45dB:d=0.4,ebur128=peak=true","-f","null","-",log=True)
    else:
        print("NO AUDIO")
    print("\n".join(l for l in raw.splitlines() if any(t in l for t in ["black_start:", "freeze_", "silence_", "    I:", "Peak:", "Duration:", "LRA: "]) and " t:" not in l))


def main(cmd,*args):
    if cmd=="scan":
        return scan(*args)
    if cmd=="speak":
        locale,voice,script,target=args
        check(not Path(target).exists() and target.lower().endswith(".wav"),"new WAV required")
        env=dict(os.environ,VFS_LANG=locale,VFS_NAME=voice,VFS_TEXT=str(Path(script).resolve()),VFS_OUT=str(Path(target).resolve()))
        subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-Command",r"""
$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.Speech
$s=New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
 $v=$s.GetInstalledVoices().VoiceInfo | Where-Object { $_.Culture.Name -eq $env:VFS_LANG -and $_.Name -eq $env:VFS_NAME }
 if (!$v) {throw "Voice unavailable for requested locale"}
 $s.SelectVoice($v.Name)
 $s.SetOutputToWaveFile($env:VFS_OUT)
 $s.Speak([IO.File]::ReadAllText($env:VFS_TEXT))
} finally {$s.Dispose()}
"""],env=env,check=True,timeout=30)
        return f"{duration(target):.3f} seconds"
    path=Path(args[0])
    p=json.loads(path.read_text("utf-8-sig"))
    result=lint(p)
    if cmd=="lint": return result
    if cmd=="render": return render(p,path.parent,args[1])
    if cmd=="srt": return srt(p,args[1])
    raise ValueError("lint | render | srt | scan | speak")


if __name__=="__main__":
    try:
        result=main(*sys.argv[1:])
        if result: print(result)
    except (ValueError,TypeError,KeyError,IndexError,OSError,subprocess.SubprocessError) as e:
        sys.exit(f"STOP: {e}")

