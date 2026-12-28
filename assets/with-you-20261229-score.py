import ctypes as C
import numpy as np
import wave, subprocess

# New original piano miniature, "有我陪你", A major, 3/4, 66 bpm.
# No borrowed song, recording, recognizable melody or reference score.
lib=C.CDLL('libfluidsynth.so.3')
def fn(name,args,ret):
 f=getattr(lib,name);f.argtypes=args;f.restype=ret;return f
p=C.c_void_p;i=C.c_int
settings=fn('new_fluid_settings',[],p)()
fn('fluid_settings_setnum',[p,C.c_char_p,C.c_double],i)(settings,b'synth.sample-rate',32000.)
s=fn('new_fluid_synth',[p],p)(settings)
assert fn('fluid_synth_sfload',[p,C.c_char_p,i],i)(s,b'/usr/share/sounds/sf2/TimGM6mb.sf2',1)>=0
fn('fluid_synth_program_change',[p,i,i],i)(s,0,0)
on=fn('fluid_synth_noteon',[p,i,i,i],i);off=fn('fluid_synth_noteoff',[p,i,i],i)
write=fn('fluid_synth_write_float',[p,i,p,i,i,p,i,i],i)
beat=60/66;sr=32000
melody=[[(.25,69,1.2),(1.75,73,.9)],[(0,71,.65),(.9,68,.65),(2,64,.8)],
[(.25,66,.8),(1.35,69,1.25)],[(0,68,1.4),(2,71,.75)],
[(.5,73,1.25),(2,76,.75)],[(0,74,.8),(1.2,73,.65),(2.1,69,.7)],
[(.2,71,1.1),(1.7,68,1)],[(0,64,1.4),(2,66,.8)],
[(.25,69,.85),(1.45,73,1.3)],[(0,71,.7),(1,66,.7),(2,69,.8)],
[(.25,68,1.15),(1.75,64,1)],[(0,69,2.4)]]
chords=[[45,57,61],[40,56,59],[42,54,57],[40,56,59],
        [45,57,61],[50,57,62],[47,54,59],[40,56,59],
        [45,57,61],[50,57,62],[40,56,59],[45,57,61]]
events=[]
def note(t,k,d,v):events.extend([(t*beat,1,k,v),((t+d)*beat,0,k,0)])
for bar,phrase in enumerate(melody):
 for n,(t,k,d) in enumerate(phrase):note(bar*3+t,k,d,50+(bar+n)%7)
 low,a,b=chords[bar]
 note(bar*3,low,2.3,33);note(bar*3+1,a,1.3,30);note(bar*3+2,b,.9,29)
events.sort();total=int((36*beat+4)*sr);out=np.zeros((total,2),np.float32);pos=0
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
render(total)
out*=.53/max(float(np.max(np.abs(out))),.001)
out[:int(sr*.12)]*=np.linspace(0,1,int(sr*.12))[:,None]
out[-sr*3:]*=np.linspace(1,0,sr*3)[:,None]
with wave.open('with-you-20261229.wav','wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((out*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-v','error','-n','-i','with-you-20261229.wav','-codec:a','libmp3lame','-b:a','80k','with-you-20261229.mp3'],check=True)
print({'seconds':round(total/sr,3),'peak':float(np.max(np.abs(out))),'rms':float(np.sqrt(np.mean(out**2)))})
