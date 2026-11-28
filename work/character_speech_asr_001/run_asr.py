"""Character / monk speech (every EN member that is NOT ang_* and not a grunt/effort/ending file): extract every EN member from the original ISO, decode, and run
two local faster-whisper models (large-v3 and medium.en) once each. Read-only on the ISO.
Outputs stay in this folder. All text is machine_only_unreviewed."""
import os,sys,json,pathlib,hashlib,struct,wave,time,traceback
sys.stdout.reconfigure(encoding='utf-8',errors='backslashreplace')
O=pathlib.Path(__file__).resolve().parent; P=O.parents[1]; T=P/'work/local_asr_tooling_001'
os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',DO_NOT_TRACK='1',TOKENIZERS_PARALLELISM='false')
ISO=P/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
META=P/'work/remaining_text_population_001/stream_metadata.json'
AUD=O/'audio'; RAW=O/'asr'
sha=lambda b:hashlib.sha256(b).hexdigest()
def hp(p):
    with open(p,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def poly(s):
    h=0
    for c in s.encode(): h=(h*129+c)&0xffffffff
    return h
def save(p,v): pathlib.Path(p).write_text(json.dumps(v,indent=1,ensure_ascii=False),encoding='utf-8')

SKIP=('grunt','_death_','_vo_')
def keep(bare):
    if not bare.endswith('.wav') or bare.startswith('ang_') or bare.startswith('end_'): return False
    return not any(k in bare for k in SKIP)

def prepare():
    import av
    AUD.mkdir(exist_ok=True)
    meta=json.loads(META.read_text(encoding='utf-8'))
    archives=[a for a in meta if not any(a['path'].endswith(s) for s in ('_de.streams','_fr.streams','_ja.streams'))]
    assert len(archives)==24,len(archives)
    items=[];seen={}
    with ISO.open('rb') as iso:
        assert ISO.stat().st_size==3478323200
        for a in archives:
            iso.seek(a['iso_offset']); head=iso.read(a['bytes']); assert len(head)==a['bytes'], a['path']
            for m in a['members']:
                name=m['name']; bare=name.rsplit('\\',1)[-1]
                if not keep(bare): continue
                r=m['record_offset']; w=struct.unpack_from('<7I',head,r); n=r+w[1]
                assert head[n:head.index(0,n)].decode()==name and w[0]==poly(name) and w[5]==8, name
                assert w[2]*2048==m['offset'] and w[3]==m['size'] and a['iso_offset']+m['offset']==m['iso_offset'], name
                raw=head[m['offset']:m['offset']+m['size']]
                assert raw[:4]==b'RIFF' and raw[8:12]==b'WAVE' and struct.unpack_from('<I',raw,4)[0]+8==len(raw), name
                h=sha(raw); key=bare[:-4]
                if key in seen:
                    seen[key]['also_in'].append(a['path'])
                    if seen[key]['source_sha256']!=h: seen[key]['variants'].append(dict(archive=a['path'],sha256=h))
                    continue
                stem=key if key not in {i['id'] for i in items} else key+'_'+h[:8]
                src=AUD/(stem+'_source.wav'); src.write_bytes(raw)
                pcm=[]; native=0
                res=av.AudioResampler(format='s16',layout='mono',rate=16000)
                with av.open(str(src)) as c:
                    s=c.streams.audio[0]; assert s.codec_context.name=='adpcm_ima_xbox', name
                    for p in c.demux(s):
                        for f in p.decode():
                            native+=f.samples
                            for q in res.resample(f): pcm.append(q.to_ndarray().tobytes())
                    for q in res.resample(None): pcm.append(q.to_ndarray().tobytes())
                wav=AUD/(stem+'_16k.wav')
                with wave.open(str(wav),'wb') as wv: wv.setnchannels(1);wv.setsampwidth(2);wv.setframerate(16000);wv.writeframes(b''.join(pcm))
                it=dict(id=stem,name=key,archive=a['path'],member=name,iso_offset=m['iso_offset'],size=m['size'],
                        source_sha256=h,seconds=round(native/22050,3),pcm_sha256=hp(wav),also_in=[],variants=[])
                items.append(it); seen[key]=it
                print('extracted',stem,it['seconds'],flush=True)
    save(O/'items.json',dict(iso=str(ISO),iso_size=ISO.stat().st_size,stream_metadata_sha256=hp(META),count=len(items),items=items))
    print('PREPARED',len(items),flush=True)

def infer(label):
    import numpy as np
    from faster_whisper import WhisperModel
    sub={'large-v3':('large-v3_comparison_004','edaa852ec7e145841d8ffdb056a99866b5f0a478'),
         'medium.en':('medium.en','a29b04bd15381511a9af671baec01072039215e3')}[label]
    M=T/'models'/sub[0]/sub[1]; assert (M/'model.bin').exists(), M
    out=RAW/label; out.mkdir(parents=True,exist_ok=True)
    items=json.loads((O/'items.json').read_text(encoding='utf-8'))['items']
    threads=max(2,min(8,(os.cpu_count() or 4)//2))
    model=WhisperModel(str(M),device='cpu',compute_type='int8',cpu_threads=threads,num_workers=1,local_files_only=True)
    settings=dict(language='en',task='transcribe',beam_size=5,temperature=0.0,condition_on_previous_text=False,word_timestamps=True,vad_filter=False)
    t0=time.time()
    for i,it in enumerate(items):
        dst=out/(it['id']+'.json')
        if dst.exists(): continue
        try:
            with wave.open(str(AUD/(it['id']+'_16k.wav'))) as w:
                audio=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768.0
            segs,info=model.transcribe(audio,**settings); rows=[]
            for s in segs:
                d=s._asdict(); d['words']=[z._asdict() for z in (s.words or [])]; d.pop('tokens',None); rows.append(d)
            save(dst,dict(status='machine_only_unreviewed',model=label,settings=settings,segments=rows,
                          text=''.join(r['text'] for r in rows).strip()))
        except Exception:
            save(out/(it['id']+'.error.json'),dict(error=traceback.format_exc()))
        if i%25==0: print(label,i,'/',len(items),'%.0fs'%(time.time()-t0),flush=True)
    print('INFER_DONE',label,'%.0fs'%(time.time()-t0),flush=True)

def summarize():
    import csv,difflib,re
    items=json.loads((O/'items.json').read_text(encoding='utf-8'))['items']
    norm=lambda s:re.sub(r'[^a-z0-9 ]','',s.lower()).split()
    rows=[]
    for it in items:
        r={}
        for label in ('large-v3','medium.en'):
            p=RAW/label/(it['id']+'.json')
            r[label]=json.loads(p.read_text(encoding='utf-8')) if p.exists() else None
        a=r['large-v3']['text'] if r['large-v3'] else ''; b=r['medium.en']['text'] if r['medium.en'] else ''
        ratio=difflib.SequenceMatcher(None,norm(a),norm(b)).ratio() if (a or b) else 1.0
        lp=min([s['avg_logprob'] for s in (r['large-v3'] or {}).get('segments',[])] or [0])
        ns=max([s['no_speech_prob'] for s in (r['large-v3'] or {}).get('segments',[])] or [1])
        flag=[]
        if ratio<0.9: flag.append('models_disagree')
        if lp<-0.6: flag.append('low_confidence')
        if not a: flag.append('no_text')
        rows.append(dict(id=it['id'],category='_'.join(it['name'].split('_')[:2]),seconds=it['seconds'],archive=it['archive'],
                         large_v3=a,medium_en=b,agreement=round(ratio,3),min_avg_logprob=round(lp,3),
                         max_no_speech=round(ns,3),review_flags=';'.join(flag),status='machine_only_unreviewed'))
    with open(O/'transcripts.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    save(O/'transcripts.json',rows)
    print('SUMMARY',len(rows),'flagged',sum(1 for r in rows if r['review_flags']),flush=True)

if __name__=='__main__':
    step=sys.argv[1]
    if step=='prepare': prepare()
    elif step=='infer': infer(sys.argv[2])
    elif step=='summarize': summarize()
