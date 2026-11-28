"""Isolated SIMPLE003 helper adapted from pinned SIMPLE002 helper.
Sampling uses WIDTH*U and HEIGHT*V, never endpoint-size scaling.
"""
import hashlib, io, json, math, struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
WIDTH, HEIGHT, ORIGINAL_HEIGHT = 512, 2048, 256
CELL_W, CELL_H, SAMPLE_H = 20, 28, 25
FONT_SIZE, METRIC_H = 16, 23
COLS, CAPACITY = 25, 1600

def need(ok, why):
    if not ok:
        raise ValueError(why)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def js(value):
    return (json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode('utf-8')

def checked(path, digest):
    data = path.read_bytes()
    need(sha(data) == digest, 'Input identity mismatch: '+str(path))
    return data

def f32(n):
    return struct.unpack('<f', struct.pack('<f', n))[0]

def cp(record):
    need(len(record) == 24, 'Record size')
    return struct.unpack_from('<H', record, 22)[0]

def records(abc):
    need(len(abc) >= 28, 'Truncated ABC header')
    count = struct.unpack_from('<I', abc, 24)[0]
    need(1 <= count <= 65536 and len(abc) == 28+count*24, 'ABC count/size')
    result = [abc[28+i*24:52+i*24] for i in range(count)]
    codes = [cp(r) for r in result[1:]]
    need(codes == sorted(set(codes)), 'Unsorted/duplicate ABC code')
    return result

def chunks(data, start, end):
    need(0 <= start <= end <= len(data), 'Unsafe chunk range')
    result = []
    while start < end:
        need(end-start >= 12, 'Truncated chunk header')
        typ, size, version = struct.unpack_from('<3I', data, start)
        stop = start+12+size
        need(stop <= end, 'Chunk payload exceeds container')
        result.append((typ, start, stop, version))
        start = stop
    need(start == end, 'Chunk endpoint')
    return result

def parse_native(data):
    top = chunks(data, 0, len(data))
    need(len(top) == 1 and top[0][0] == 21, 'Expected one native texture')
    child = chunks(data, 12, len(data))
    need([x[0] for x in child] == [1, 3] and child[0][1] == 12,
         'Native struct/extension layout')
    need(len(data) >= 128 and child[0][2] == len(data)-12,
         'Native payload/extension overlap')
    need(struct.unpack_from('<I', data, 24)[0] == 5, 'Not Xbox native')
    need(data[32:64].split(b'\0')[0] == b'fe_font_simple', 'Texture identity')
    fmt, one, zero, width, height, depth, levels, kind, compression, length = struct.unpack_from('<IHHHHBBBBI', data, 96)
    need((fmt, one, zero, depth, levels, kind, compression) == (1280,1,0,32,1,4,15), 'Native format')
    need(width == WIDTH and height in (ORIGINAL_HEIGHT, 1024, HEIGHT), 'Unsupported native dimensions')
    need(width % 4 == height % 4 == 0 and length == width*height,
         'Unsafe BC3 dimensions/payload size')
    need(len(data) == 128+length and child[1][2]-child[1][1] == 12,
         'Unsafe native length')
    return width, height, data[116:-12]

def find_source_native(txd):
    top = chunks(txd, 0, len(txd))
    need(len(top) == 1 and top[0][0] == 22, 'TXD dictionary header')
    child = chunks(txd, 12, len(txd))
    need(child[0][0] == 1 and child[0][2]-child[0][1] == 16,
         'TXD count struct')
    n = struct.unpack_from('<H', txd, 24)[0]
    need(n == sum(c[0] == 21 for c in child) and child[-1][0] == 3,
         'TXD texture count')
    native = [txd[a:z] for typ,a,z,_ in child
              if typ == 21 and txd[a+32:a+64].split(b'\0')[0] == b'fe_font_simple']
    need(len(native) == 1, 'Missing/duplicate SIMPLE texture')
    parse_native(native[0])
    return native[0], txd[12:28], txd[child[-1][1]:child[-1][2]], top[0][3]

def linear_support(record, height=HEIGHT):
    u0,v0,u1,v1 = struct.unpack_from('<4f', record)
    return (max(0,math.floor(min(u0,u1)*WIDTH-.5)),
            max(0,math.floor(min(v0,v1)*height-.5)),
            min(WIDTH,math.floor(max(u0,u1)*WIDTH-.5)+2),
            min(height,math.floor(max(v0,v1)*height-.5)+2))

def encode_bc3(image):
    need(image.width % 4 == image.height % 4 == 0, 'BC3 cell alignment')
    stream = io.BytesIO()
    image.save(stream, format='DDS', pixel_format='DXT5')
    data = stream.getvalue()
    need(data[:4] == b'DDS ' and data[84:88] == b'DXT5', 'Encoder format')
    need(len(data) == 128+image.width*image.height, 'Encoder payload size')
    return data[128:]

def slot_xy(slot):
    need(isinstance(slot,int) and 0 <= slot < CAPACITY, 'Cell capacity overflow')
    return (slot % COLS)*CELL_W, ORIGINAL_HEIGHT+(slot//COLS)*CELL_H

def raster(font, codepoint, cmap):
    need(codepoint in cmap and cmap[codepoint] != '.notdef', 'Missing CMAP U+%04X' % codepoint)
    canvas = Image.new('RGBA', (CELL_W*3, CELL_H*3), (255,255,255,0))
    ImageDraw.Draw(canvas).text((CELL_W+2,CELL_H+5), chr(codepoint), font=font, fill='white')
    full = canvas.getchannel('A').getbbox()
    need(full is not None, 'Empty raster U+%04X' % codepoint)
    box = [full[0]-CELL_W, full[1]-CELL_H, full[2]-CELL_W, full[3]-CELL_H]
    need(0 < box[0] < box[2] < CELL_W and 0 < box[1] < box[3] < SAMPLE_H,
         'Clipped raster U+%04X' % codepoint)
    return canvas.crop((CELL_W,CELL_H,2*CELL_W,2*CELL_H)), box

def planned_cell_writes(source, slot, payload, codepoint):
    x,y = slot_xy(slot)
    need(len(source) == WIDTH*HEIGHT and len(payload) == CELL_W*CELL_H,
         'Cell writer payload size')
    need(x % 4 == y % 4 == 0 and x+CELL_W <= WIDTH and y+CELL_H <= HEIGHT,
         'Unsafe cell bounds')
    result = []
    stride, span = (WIDTH//4)*16, (CELL_W//4)*16
    for row in range(CELL_H//4):
        offset = ((y//4)+row)*stride+(x//4)*16
        result.append({'offset':offset, 'length':span, 'codepoint':codepoint,
                       'expected_sha256':sha(source[offset:offset+span]),
                       'data':payload[row*span:(row+1)*span]})
    return result

def apply_writes(source, writes):
    ordered = sorted(writes, key=lambda w:w['offset'])
    end = 0
    for w in ordered:
        o,n = w['offset'],w['length']
        need(isinstance(o,int) and isinstance(n,int) and n > 0 and o >= end,
             'Overlapping or invalid payload writers')
        need(o >= WIDTH*ORIGINAL_HEIGHT and o+n <= len(source), 'Protected/out-of-range payload write')
        need(len(w['data']) == n and sha(source[o:o+n]) == w['expected_sha256'],
             'Expected source bytes mismatch')
        end = o+n
    out = bytearray(source)
    for w in ordered:
        out[w['offset']:w['offset']+w['length']] = w['data']
    return bytes(out)

def strict_lookup(rs, codepoint):
    lo,hi = 1,len(rs)-1
    while lo <= hi:
        mid = (lo+hi)//2
        c = cp(rs[mid])
        if c == codepoint:
            return rs[mid]
        if c < codepoint:
            lo = mid+1
        else:
            hi = mid-1
    raise ValueError('Missing required glyph U+%04X; fallback forbidden' % codepoint)

def png(image):
    stream = io.BytesIO()
    image.save(stream, format='PNG')
    return stream.getvalue()
