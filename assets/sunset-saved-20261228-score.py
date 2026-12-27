import ctypes as C
import numpy as np
import wave, subprocess

# New original miniature: Sunset, Saved for You. Db major, 4/4, 58 bpm.
# All note sequences below are newly composed; no external music recording is used.
lib=C.CDLL('libfluidsynth.so.3')
def fn(name,args,ret):
 f=getattr(lib,name);f.argtypes=args;f.restype=ret;return f
p=C.c_void_p; i=C.c_int
settings=fn('new_fluid_settings',[],p)()
fn('fluid_settings_setnum',[p,C.c_char_p,C.c_double],i)(settings,b'synth.sample-rate',32000.)
s=fn('new_fluid_synth',[p],p)(settings)
assert fn('fluid_synth_sfload',[p,C.c_char_p,i],i)(s,b'/usr/share/sounds/sf2/TimGM6mb.sf2',1)>=0
fn('fluid_synth_program_change',[p,i,i],i)(s,0,0)
on=fn('fluid_synth_noteon',[p,i,i,i],i); off=fn('fluid_synth_noteoff',[p,i,i],i)
write=fn('fluid_synth_write_float',[p,i,p,i,i,p,i,i],i)
beat=60/58; sr=32000
melody=[[(.5,68,1),(1.75,65,.75),(2.75,70,1)],
[(0,73,1.5),(2,72,.6),(3,68,.8)],
[(.5,66,.8),(1.5,70,1),(3,65,.7)],
[(0,63,1.25),(1.75,68,.75),(3,66,.75)],
[(.25,65,1),(1.75,61,.75),(2.75,68,1)],
[(0,70,.8),(1.25,73,1.3),(3,75,.8)],
[(.25,72,1),(1.75,68,.75),(3,63,.8)],
[(0,65,1.5),(2,61,1.7)]]
chords=[[37,53,56],[46,53,58],[42,54,58],[44,55,60],[37,53,56],[42,54,58],[44,55,60],[37,53,56]]
events=[]
def note(t,k,d,v):
 events.extend([(t*beat,1,k,v),((t+d)*beat,0,k,0)])
for bar,phrase in enumerate(melody):
 for n,(t,k,d) in enumerate(phrase): note(bar*4+t,k,d,54+(bar+n)%7)
 low,a,b=chords[bar]
 note(bar*4,low,2.8,36)
 note(bar*4+1,a,1.2,34)
 note(bar*4+2.5,b,1.2,33)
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
render(total)
out*=.56/max(float(np.max(np.abs(out))),.001)
out[:int(sr*.15)]*=np.linspace(0,1,int(sr*.15))[:,None]
out[-sr*3:]*=np.linspace(1,0,sr*3)[:,None]
with wave.open('sunset-saved-20261228.wav','wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((out*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-v','error','-n','-i','sunset-saved-20261228.wav','-codec:a','libmp3lame','-b:a','80k','sunset-saved-20261228.mp3'],check=True)
print({'seconds':round(total/sr,3),'peak':float(np.max(np.abs(out))),'rms':float(np.sqrt(np.mean(out**2)))})
