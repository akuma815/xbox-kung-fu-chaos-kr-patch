import ctypes,json,datetime,pathlib
class G(ctypes.Structure):
 _fields_=[('buttons',ctypes.c_ushort),('lt',ctypes.c_ubyte),('rt',ctypes.c_ubyte),('lx',ctypes.c_short),('ly',ctypes.c_short),('rx',ctypes.c_short),('ry',ctypes.c_short)]
class S(ctypes.Structure):
 _fields_=[('packet',ctypes.c_ulong),('gamepad',G)]
d=ctypes.WinDLL('xinput1_4.dll'); d.XInputGetState.argtypes=[ctypes.c_uint,ctypes.POINTER(S)]
a=[]
for i in range(4):
 s=S(); result=d.XInputGetState(i,ctypes.byref(s)); a.append(dict(slot=i,return_code=result,connected=result==0))
o=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),method='XInputGetState read only; no device control or button injection',slots=a)
p=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\local_runtime_iso008_003'); (p/'xinput_readonly.json').write_text(json.dumps(o,indent=2)); print(json.dumps(o))
