import pathlib,json,hashlib
D=pathlib.Path(__file__).parent;p=D/'draw/REPORT.md';s=p.read_text(encoding='utf-8')
for a,b in {'0x17A 630':'0x17A630','3821C 4':'3821C4','3821C 0':'3821C0','0x 10':'0x10','0x 18':'0x18','0x 800':'0x800','0x 147':'0x147','640x 368':'640x368','0x1D00D 0':'0x1D00D0','0x390E 0':'0x390E0','0x36E 938':'0x36E938','0x13A 131':'0x13A131','use2/640':'use 2/640'}.items():s=s.replace(a,b)
p.write_text(s,encoding='utf-8');dd=D/'draw';(dd/'artifact_hashes.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in dd.iterdir() if p.is_file() and p.name!='artifact_hashes.json'},indent=2),encoding='utf-8')
