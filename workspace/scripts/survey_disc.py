"""Read-only XDVDFS survey, scoped to the verified local source profile."""
import argparse, collections, hashlib, json, struct
from pathlib import Path, PurePosixPath
ROOT=Path(__file__).resolve().parents[2]

def source_path():
    value=json.loads((ROOT/'workspace/config/paths.local.json').read_text(encoding='utf-8'))['source_image']
    p=Path(value)
    return p if p.is_absolute() else ROOT/p

def survey(path, profile):
    size=path.stat().st_size
    if size != profile['source']['size_bytes']: raise ValueError('Source size mismatch')
    with path.open('rb') as f:
        digest=hashlib.file_digest(f,'sha256').hexdigest()
        if digest != profile['source']['sha256']: raise ValueError('Source SHA-256 mismatch')
        f.seek(0x10000); header=f.read(2048)
        magic=b'MICROSOFT*XBOX*MEDIA'
        if header[:20]!=magic or header[-20:]!=magic: raise ValueError('XDVDFS header signatures do not match')
        root_sector,root_size=struct.unpack_from('<II',header,20)
        entries=[]; directories_seen=set(); names_seen=set()
        def read_dir(sector,length,parent):
            identity=(sector,length)
            if identity in directories_seen: raise ValueError('Directory reuse/cycle')
            directories_seen.add(identity)
            if sector*2048+length>size:raise ValueError('Directory beyond source')
            f.seek(sector*2048); block=f.read(length)
            seen=set()
            def visit(offset):
                if offset in seen:raise ValueError('Tree cycle')
                seen.add(offset)
                if offset+14>length:raise ValueError('Truncated directory node')
                left,right,start,count,attr,n=struct.unpack_from('<HHIIBB',block,offset)
                if not n or offset+14+n>length:raise ValueError('Invalid filename extent')
                raw=block[offset+14:offset+14+n]
                name=raw.decode('ascii')
                if name in ('.','..') or any(x in name for x in '/\\\x00:'):raise ValueError('Unsafe member name')
                rel=str(PurePosixPath(parent)/name)
                if rel.casefold() in names_seen:raise ValueError('Duplicate case-insensitive path')
                names_seen.add(rel.casefold())
                if start*2048+count>size:raise ValueError('Member beyond source')
                if left:visit(left*4)
                entries.append(dict(path=rel,kind='directory' if attr&0x10 else 'file',sector=start,offset=start*2048,size=count,attributes=attr,directory_entry_offset=sector*2048+offset))
                if attr&0x10 and count:read_dir(start,count,rel)
                if right:visit(right*4)
            if length:visit(0)
        read_dir(root_sector,root_size,'')
        files=[e for e in entries if e['kind']=='file']
        ext=collections.Counter(PurePosixPath(e['path']).suffix.lower() for e in files)
        xbes=[]
        for e in files:
            if PurePosixPath(e['path']).suffix.lower()!='.xbe':continue
            f.seek(e['offset']); data=f.read(min(e['size'],0x2000000))
            if data[:4]!=b'XBEH':raise ValueError('Invalid XBE magic '+e['path'])
            base=struct.unpack_from('<I',data,0x104)[0]; cert=struct.unpack_from('<I',data,0x118)[0]-base
            if cert<0 or cert+0xb0>len(data):raise ValueError('Certificate out of bounds')
            title_id=struct.unpack_from('<I',data,cert+8)[0]
            title=data[cert+12:cert+92].decode('utf-16le').split('\0')[0]
            xbes.append(dict(path=e['path'],sha256=hashlib.sha256(data).hexdigest(),image_base=base,certificate_offset=cert,title=title,title_id=f'{title_id:08X}',allowed_media=struct.unpack_from('<I',data,cert+0x9c)[0],region_mask=struct.unpack_from('<I',data,cert+0xa0)[0],disc_number=struct.unpack_from('<I',data,cert+0xa8)[0],version=struct.unpack_from('<I',data,cert+0xac)[0]))
    return dict(schema_version=1,source_profile_id=profile['profile_id'],source_sha256=digest,representation='XDVDFS at base offset 0; ISO9660 header also present',sector_size=2048,root_sector=root_sector,root_size=root_size,file_count=len(files),directory_count=len(entries)-len(files),file_bytes=sum(e['size'] for e in files),extensions=dict(ext),xbe_certificates=xbes,entries=entries,limitations=['Read-only filesystem survey; no rebuild or runtime verification','No claim that filename language suffix establishes full language coverage'])

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',default='work/analysis/disc_inventory.json');args=ap.parse_args()
    profile=json.loads((ROOT/'workspace/config/source_profile.json').read_text(encoding='utf-8'))
    result=survey(source_path(),profile)
    out=ROOT/args.output;out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists():raise FileExistsError(out)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='entries'},ensure_ascii=False,indent=2))
    for e in result['entries']:
        if e['kind']=='file' and any(s in e['path'].lower() for s in ('title','front','menu','font','logo','text','.txt','default')):print(e['size'],e['path'])
if __name__=='__main__':main()