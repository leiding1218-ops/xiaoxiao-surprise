# SPDX-License-Identifier: GPL-2.0-only
import ctypes as C
import numpy as np
import wave,subprocess

# New original piano miniature: "写给明天的小纸签", F major, 3/4, 76 bpm.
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
beat=60/76;sr=32000
phrases=[[(.25,69,.8),(1.5,72,1.2)],
[(0,74,.9),(1.25,69,1.4)],
[(.5,70,.8),(1.75,65,1.05)],
[(0,67,.9),(1.5,72,1.3)],
[(.25,76,1),(1.5,72,.65),(2.25,69,.6)],
[(0,74,1.3),(1.75,77,1)],
[(.5,79,1),(1.75,77,1)],
[(0,76,.8),(1.25,72,1.5)],
[(.25,69,1),(1.75,72,1)],
[(0,74,.8),(1.25,70,1.5)],
[(.25,67,.8),(1.5,64,1.2)],
[(0,65,1.5),(1.75,69,.5),(2.5,65,.5)]]
chords=[[41,57,60],[38,53,57],[46,53,58],[48,55,60],
        [45,52,57],[38,53,57],[43,58,62],[48,55,60],
        [41,57,60],[46,53,58],[48,55,60],[41,57,60]]
events=[]
def note(t,k,d,v):events.extend([(t*beat,1,k,v),((t+d)*beat,0,k,0)])
for bar,phrase in enumerate(phrases):
 for n,(t,k,d) in enumerate(phrase):note(bar*3+t,k,d,52+(bar+n)%7)
 low,a,b=chords[bar]
 note(bar*3,low,2.5,34);note(bar*3+1,a,1.3,31);note(bar*3+2,b,.9,32)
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
render(total);out*=.55/max(float(np.max(np.abs(out))),.001)
out[:int(sr*.12)]*=np.linspace(0,1,int(sr*.12))[:,None]
out[-3*sr:]*=np.linspace(1,0,3*sr)[:,None]
with wave.open('first-page-20270101.wav','wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((out*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-v','error','-n','-i','first-page-20270101.wav','-codec:a','libmp3lame','-b:a','80k','first-page-20270101.mp3'],check=True)
print({'seconds':round(total/sr,3),'peak':float(np.max(np.abs(out))),'rms':float(np.sqrt(np.mean(out**2)))})
