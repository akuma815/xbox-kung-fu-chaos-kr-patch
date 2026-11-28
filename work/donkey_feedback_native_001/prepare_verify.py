from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parents[1]
c=(R/'work/feedback_hud_native_001/verify.py').read_text('utf8').replace("len(siblings)==69","len(siblings)==72").replace('All 69 non-target','All 72 non-target').replace('siblings_69_native_sha256','siblings_72_native_sha256')
(O/'verify.py').write_text(c,'utf8')
