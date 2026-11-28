import sys
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]/'full_team_label_route_001'))
from probe import *
D=R/'work/full_team_label_route_002'
inv=json.loads((R/'work/analysis/disc_inventory.json').read_text(encoding='utf8'))
e=next(x for x in inv['entries'] if x['path']=='front_end_en.streams')
with (R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:f.seek(e['offset']);sb=f.read(e['size'])
print('header',struct.unpack_from('<3I',sb,0x220))
n=struct.unpack_from('<I',sb,0x220)[0]
for i in range(n):
 o=0x22c+28*i;v=struct.unpack_from('<7I',sb,o);ns=o+v[1];name=sb[ns:sb.index(0,ns)].decode();
 if any(t in name.lower() for t in ['status\\red','status\\green','status\\blue','status\\yellow','bat_result\\team','champ_result\\team']):print(i,v,name, sb[v[2]*2048:v[2]*2048+64].hex())
