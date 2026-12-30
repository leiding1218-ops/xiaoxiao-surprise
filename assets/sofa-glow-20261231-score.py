# SPDX-License-Identifier: GPL-2.0-only
import ctypes as C
import numpy as np
import wave,subprocess

# New original piano miniature: "沙发旁的微光", E-flat major, 6/8, eighth-note pulse 104 bpm.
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
beat=60/104;sr=32000
phrases=[[(0,70,1.8),(2.5,67,.8),(4,65,1.5)],
[(.5,63,1.2),(2,67,1.1),(4,72,1.6)],
[(0,74,1.7),(2,70,1.3),(4.5,67,1)],
[(0,68,1),(1.5,67,1),(3,65,2.5)],
[(.5,67,1.3),(2.5,70,1),(4,75,1.5)],
[(0,72,1.6),(2,70,1.2),(4,68,1.6)],
[(0,67,1.2),(2,65,1.4),(4,62,1.6)],
[(0,63,2.3),(3,67,1),(4.5,63,1.2)]]
chords=[[39,55,58],[48,55,60],[44,56,63],[46,53,62],
        [39,55,58],[44,56,60],[46,53,62],[39,55,58]]
events=[]
def note(t,k,d,v):events.extend([(t*beat,1,k,v),((t+d)*beat,0,k,0)])
for bar,phrase in enumerate(phrases):
 for n,(t,k,d) in enumerate(phrase):note(bar*6+t,k,d,52+(bar+n)%7)
 low,a,b=chords[bar]
 note(bar*6,low,4.8,34);note(bar*6+1.5,a,2,31);note(bar*6+3.5,b,2,32)
events.sort();total=int((48*beat+4)*sr);out=np.zeros((total,2),np.float32);pos=0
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
with wave.open('sofa-glow-20261231.wav','wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((out*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-v','error','-n','-i','sofa-glow-20261231.wav','-codec:a','libmp3lame','-b:a','80k','sofa-glow-20261231.mp3'],check=True)
print({'seconds':round(total/sr,3),'peak':float(np.max(np.abs(out))),'rms':float(np.sqrt(np.mean(out**2)))})
