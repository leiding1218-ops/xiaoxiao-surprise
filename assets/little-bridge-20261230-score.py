import ctypes as C
import numpy as np
import wave,subprocess

# New original piano miniature: "陪你走过小桥", G major, 4/4, 62 bpm.
# All notes newly composed; no borrowed song, recording or reference score.
f=C.CDLL('libfluidsynth.so.3')
def fn(name,args,ret):
 v=getattr(f,name);v.argtypes=args;v.restype=ret;return v
p=C.c_void_p;i=C.c_int
settings=fn('new_fluid_settings',[],p)()
fn('fluid_settings_setnum',[p,C.c_char_p,C.c_double],i)(settings,b'synth.sample-rate',32000.)
s=fn('new_fluid_synth',[p],p)(settings)
assert fn('fluid_synth_sfload',[p,C.c_char_p,i],i)(s,b'/usr/share/sounds/sf2/TimGM6mb.sf2',1)>=0
fn('fluid_synth_program_change',[p,i,i],i)(s,0,0)
on=fn('fluid_synth_noteon',[p,i,i,i],i);off=fn('fluid_synth_noteoff',[p,i,i],i)
write=fn('fluid_synth_write_float',[p,i,p,i,i,p,i,i],i)
beat=60/62;sr=32000
phrases=[[(.5,67,1.2),(2,71,.65),(3,69,.8)],
[(0,74,1.2),(1.75,71,.8),(3,66,.75)],
[(.25,64,1),(1.5,67,1.1),(3,71,.8)],
[(0,69,.75),(1,66,.7),(2.25,62,1.4)],
[(.5,67,.8),(1.75,72,1),(3,71,.8)],
[(0,69,1.1),(1.75,64,.8),(3,67,.8)],
[(.25,66,1),(1.75,69,.8),(3,62,.75)],
[(0,71,1.5),(2,67,1.8)]]
chords=[[43,55,59],[38,54,57],[40,55,59],[38,54,57],
        [48,55,60],[45,52,57],[38,54,57],[43,55,59]]
events=[]
def note(t,k,d,v):events.extend([(t*beat,1,k,v),((t+d)*beat,0,k,0)])
for bar,phrase in enumerate(phrases):
 for n,(t,k,d) in enumerate(phrase):note(bar*4+t,k,d,52+(bar+n)%7)
 low,a,b=chords[bar]
 note(bar*4,low,2.8,34);note(bar*4+1,a,1.4,31);note(bar*4+2.5,b,1.25,32)
events.sort();total=int((32*beat+4)*sr);out=np.zeros((total,2),np.float32);pos=0
def render(end):
 global pos
 n=end-pos
 if n>0:
  l=np.zeros(n,np.float32);r=np.zeros(n,np.float32)
  write(s,n,l.ctypes.data,0,1,r.ctypes.data,0,1)
  out[pos:end,0]=l;out[pos:end,1]=r;pos=end
for t,state,k,v in events:
 render(int(t*sr))
 if state:on(s,0,k,v)
 else:off(s,0,k)
render(total);out*=.55/max(float(np.max(np.abs(out))),.001)
out[:int(sr*.12)]*=np.linspace(0,1,int(sr*.12))[:,None]
out[-3*sr:]*=np.linspace(1,0,3*sr)[:,None]
with wave.open('little-bridge-20261230.wav','wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((out*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-v','error','-n','-i','little-bridge-20261230.wav','-codec:a','libmp3lame','-b:a','80k','little-bridge-20261230.mp3'],check=True)
print({'seconds':round(total/sr,3),'peak':float(np.max(np.abs(out))),'rms':float(np.sqrt(np.mean(out**2)))})
