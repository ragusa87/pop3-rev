"""Live, read-only log of the message slots (icons) and the message-dialog state, one line per change.

Usage (inside the docker rig, as root): python3 scripts/watch_message_slots.py SECONDS OUT.log
Columns per slot: kind, y / height / velocity (16.16 fractions of the screen height), flags, timeout, text, age.
"""
import os,struct,sys,time
def pid():
    for p in os.listdir('/proc'):
        if not p.isdigit(): continue
        try: c=open(f'/proc/{p}/cmdline','rb').read()
        except OSError: continue
        if c.lower().startswith(b'c:\\') and b'd3dpoptb' in c.lower(): return int(p)
dur=float(sys.argv[1]); out=open(sys.argv[2],'w')
p=pid(); f=open(f'/proc/{p}/mem','rb')
t0=time.time(); last=None
while time.time()-t0<dur:
    f.seek(0x683b92); b=f.read(32*45)
    f.seek(0x89bb81); st=f.read(1)[0]
    f.seek(0x89D188); turn=struct.unpack('<I',f.read(4))[0]
    rows=[]
    for i in range(32):
        s=b[i*45:(i+1)*45]
        if s[0x20]==0: continue
        age,y,h,v=struct.unpack_from('<iiii',s,0)
        to,txt=struct.unpack_from('<Hh',s,0x10)
        fl=struct.unpack_from('<I',s,0x21)[0]
        rows.append((i,s[0x20],y,h,v,fl,to,txt,age))
    key=(st,tuple(rows))
    if key!=last:
        out.write('%.3f turn=%d dlg=%d %s\n'%(time.time()-t0,turn,st,' | '.join('s%d k%d y=%d h=%d v=%d f=%x to=%d txt=%d age=%d'%r for r in rows)))
        last=key
    time.sleep(0.002)
