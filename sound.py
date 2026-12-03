import numpy as np,json,subprocess
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d,maximum_filter1d
from scipy.signal import butter,sosfilt
S,y=wavfile.read('output/narration.wav');y=y.astype(float)/32768;T=len(y)/S
rng=np.random.default_rng(71);m=np.zeros_like(y);fx=m.copy()
def sound(bus,t,d,hz,amp,decay=4,sweep=0,noise=0,attack=.008):
 i=round(t*S);buf=bus[i:i+int(S*d)];u=np.arange(len(buf))/S
 f=np.pi*2*(hz*u+.5*sweep*u*u);env=np.minimum(1,u/attack)*np.exp(-decay*u/d)*np.minimum(1,(d-u)*70)
 buf+=env*amp*(np.sin(f)+.22*np.sin(2*f)+.13*np.sin(3.006*f)+noise*rng.normal(size=len(u)))
def hiss(t,d,a,lo=700,hi=3200):
 b=fx[round(t*S):round((t+d)*S)];u=np.arange(len(b))/S;b+=a*np.sin(np.pi*u/d)**2*sosfilt(butter(2,[lo,hi],fs=S,btype='bandpass',output='sos'),rng.normal(size=len(u)))
def hz(n):return 440*2**((n-69)/12)
chords=[[50,53,57,64],[46,53,57,62],[43,50,55,58],[45,52,56,62],[50,57,60,65],[48,55,60,64],[46,53,58,62],[45,52,56,61]]
for k,t in enumerate(np.arange(0,T,.2142857)):
 if any(a<t<b for a,b in [(13.55,14.25),(25.58,27.11),(37.55,38.56),(55.53,56.97),(58.2,58.92),(59.65,65)]):continue
 c=chords[(k//8)%8]
 if k%8==0:
  for n in c:sound(m,t,1.73,hz(n),.018,1.5,0,.01,.24)
  sound(m,t,.82,hz(c[0]-12),.095,3)
 if k%8 in (0,3,4,6) or (29<t<37 and k%2):sound(m,t,.42,hz(c[[1,2,3,2,1,2,3,1][k%8]]+12),.044,6)
 if k%4==2:sound(m,t,.065,154,.016,6,-1310,1.6)
 if k%8==4:sound(m,t,.33,89,.06,7,-145)
for t in [0,4.9,5.97,6.86,8,14.35,17.95,18.42,18.9,20,20.93,22,27.28,27.84,28.4,32.6,33.14,33.68,35.34,36,36.6,41.05,43.5,57.42,59.42]:
 hiss(t,.14,.095);sound(fx,t+.045,.075,320,.061,5,-2330,.3);sound(fx,t+.13,.085,177,.045,5,-1330,.24)
for t in [1.98,7.72,13.95,23.7,25.82,32.26,38.55,40.92,46.09,52.02,58.68]:hiss(t,.35,.093,180,1200)
for t in [0,8.4,14.46,15.73,28.9,37.12,42.5,59.48]:sound(fx,t,.58,108,.12,4,-104,.025)
for t in [26.35,30,34.7,44.6,56.56,59.6]:
 for j,n in enumerate([81,88]):sound(fx,t+j*.086,.66,hz(n),.041,4)
for j in range(3):sound(fx,52.35+j*.135,.13,654,.034,2)
for j in range(7):sound(fx,26.1+j*.119,.135,215+j*6,.018,1,-87,.06)
for j in range(7):sound(fx,16.34+j*.19,.12,127,.038,6,-430,.55)
for j in range(3):sound(fx,59.71+.08*j,.83,hz([62,69,77][j]),.065,4)
env=uniform_filter1d(maximum_filter1d(abs(y),size=5000),size=3500)
m*=1-.55*np.clip(env*9,0,1)
for a,n in [(m,'score'),(fx,'effects'),(np.tanh(y*2+m+fx),'premix')]:wavfile.write('output/'+n+'.wav',S,(np.clip(a,-1,1)*32767).astype('<i2'))
subprocess.run(['ffmpeg','-loglevel','error','-y','-i','output/premix.wav','-af','loudnorm=I=-13:TP=-2:LRA=5','-ar','48000','output/mix.wav'],check=True)
