import pathlib,json,hashlib,subprocess,sys
O=pathlib.Path(__file__).resolve().parent;P=O.parents[1]
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
for path,h in read(O/"input_pins.json").items():assert sha(P/path)==h,path
D=read(O/"drafts.json");assert len(D["records"])==15
flags=D["flags"]
assert flags and all(v is False for v in flags.values())
S=P/"work/global_midstar_speech_transcription_001"
identity=read(S/"source_identity.json")
for i,r in enumerate(D["records"],1):
 assert r["id"]==f"GLOBAL-3STAR-{i:02}"
 assert r["flags"]==flags
 raw=read(S/f"3star_{i:02}_asr_raw.json")
 assert r["raw_asr_verbatim_object"]==raw
 assert r["source"]["member"]==next(m for m in identity["members"] if m["suffix"]==f"3star_{i:02}")
 for ref in r["source"]["file_pointers"].values():assert sha(P/ref["path"])==ref["sha256"]
 covered=[]
 for c in r["clauses"]:
  s=raw["segments"][c["segment_index"]];a,b=c["word_range_half_open"]
  words=s["words"][a:b];assert words
  assert c["raw_word_objects"]==words
  assert c["raw_english"]=="".join(w["word"] for w in words)
  assert c["source_timing_only"]==[words[0]["start"],words[-1]["end"]]
  assert c["selected_option_id"] is None and c["flags"]==flags
  assert c["condition"] and c["rationale"] and c["review_question"]
  covered.extend((c["segment_index"],w) for w in range(a,b))
 assert covered==[(j,w) for j,s in enumerate(raw["segments"]) for w in range(len(s["words"]))]
for path,h in read(O/"artifact_hashes.json").items():assert sha(O/path)==h,path
subprocess.run([sys.executable,"-B",str(S/"verify_artifacts.py")],check=True)
print("PASS: 15 alternatives; raw ASR and every word/timing preserved; clauses cover each word exactly once; every eligibility flag false; 156 prior files unchanged. No decoding, ASR or media/UI work.")
