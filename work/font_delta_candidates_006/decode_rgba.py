"""Full RGBA BC3 decoder, separate from Pillow. Not independent authorship review."""
import struct
def need(ok,msg):
    if not ok:raise ValueError(msg)

def decode_bc3(data,width,height):
    """Pure Python BC3 full RGBA decoder: alpha endpoints plus opaque BC1 colors."""
    need(width>0 and height>0 and width%4==height%4==0 and len(data)==width*height,'BC3 dimensions')
    result=bytearray(width*height*4)
    for by in range(height//4):
        for bx in range(width//4):
            block=data[(by*(width//4)+bx)*16:(by*(width//4)+bx+1)*16]
            a,z=block[0],block[1]
            at=[a,z]+([((7-k)*a+k*z)//7 for k in range(1,7)] if a>z else [((5-k)*a+k*z)//5 for k in range(1,5)]+[0,255])
            ab=int.from_bytes(block[2:8],'little');c0,c1,cb=struct.unpack_from('<HHI',block,8)
            def rgb565(c):
                r=(c>>11)&31;g=(c>>5)&63;b=c&31
                return ((r<<3)|(r>>2),(g<<2)|(g>>4),(b<<3)|(b>>2))
            c,d=rgb565(c0),rgb565(c1)
            colors=[c,d,tuple((2*x+y)//3 for x,y in zip(c,d)),tuple((x+2*y)//3 for x,y in zip(c,d))]
            for j in range(16):
                offset=((by*4+j//4)*width+bx*4+j%4)*4
                result[offset:offset+4]=bytes((*colors[(cb>>(2*j))&3],at[(ab>>(3*j))&7]))
    return bytes(result)

