"""Probe source title-video timelines without creating a modified game asset."""
from pathlib import Path
import hashlib,json,re,subprocess
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parents[2]
def main():
    src=ROOT/'extracted/disc/video/kfc_logo_en.wmv';exe=imageio_ffmpeg.get_ffmpeg_exe()
    result={"source_path":str(src.relative_to(ROOT)),"source_sha256":hashlib.sha256(src.read_bytes()).hexdigest(),"ffmpeg_path_is_local_only":True,"ffmpeg_version":subprocess.run([exe,'-version'],capture_output=True,text=True,check=True).stdout.splitlines()[0],"mode":"full decode to null; no altered asset or image output"}
    for kind,mapping in [('video','0:v:0'),('audio','0:a:0')]:
        cmd=[exe,'-hide_banner','-nostdin','-i',str(src),'-map',mapping,'-progress','pipe:1','-nostats','-f','null','-']
        proc=subprocess.run(cmd,capture_output=True,text=True,errors='replace')
        values={}
        for line in proc.stdout.splitlines():
            if '=' in line:
                k,v=line.split('=',1);values[k]=v
        result[kind]=dict(returncode=proc.returncode,final_progress=values,stderr_tail=proc.stderr[-1800:])
        if proc.returncode:raise RuntimeError(proc.stderr)
    out=ROOT/'work/analysis/title_video_decode.json'
    if out.exists():raise FileExistsError(out)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v['final_progress'] for k,v in result.items() if k in ('audio','video')},indent=2))
if __name__=='__main__':main()