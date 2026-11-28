"""File-only pin check. Never reads disks, saves, firmware or activation markers."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def verify():
    freeze=json.loads((ROOT/'PACKAGE_FREEZE.json').read_text())
    for name,expected in freeze['files'].items():
        path=ROOT/name
        if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:raise ValueError('Package mismatch: '+name)
    pins=json.loads((ROOT/'input_pins.json').read_text())
    for relative,expected in pins['files'].items():
        if hashlib.sha256((ROOT.parent.parent/relative).read_bytes()).hexdigest()!=expected:
            raise ValueError('Input mismatch: '+relative)
    return {'status':'FILE_ONLY_PINS_VERIFIED','runtime_authorized':False}
if __name__=='__main__':print(json.dumps(verify()))
