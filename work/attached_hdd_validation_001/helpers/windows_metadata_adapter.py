import os,sys,runpy
from pathlib import Path
def stream_path(path,name):
    key=os.fsdecode(name)
    if not key.startswith('user.library-') or any(c in key for c in ':\\/'):
        raise ValueError('Unexpected metadata key')
    return str(Path(os.fsdecode(path)).resolve())+':'+key
def setxattr(path,name,value,*args,**kwargs):
    with open(stream_path(path,name),'wb') as f:f.write(value)
def getxattr(path,name,*args,**kwargs):
    with open(stream_path(path,name),'rb') as f:return f.read()
os.setxattr=setxattr
os.getxattr=getxattr
sys.argv=['library_file_transfer.py']+sys.argv[1:]
runpy.run_path(str(Path(__file__).with_name('library_file_transfer.py')),run_name='__main__')
