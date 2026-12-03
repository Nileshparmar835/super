"""Conform the single-word HIV pickup to the original line length without altering pitch."""
import json,numpy as np,subprocess
from scipy.io import wavfile
from pathlib import Path
def main():
 p=Path('output/narration.wav');s,y=wavfile.read(p);a=json.load(open('output/words.json'));b=json.load(open('output/beats.json'))
 if len(b)<3 or b[2]['text']!='A tabloid blamed her for a rise in H I V diagnoses across Europe.':return
 start=b[2]['start'];end=b[2]['speech_end'];speed=1.036
 x=np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i','pickup/narration.wav','-af','atempo=1.036','-f','s16le','-']),'<i2').astype(float)
 i=round(s*start);j=round(s*end);x=x[:j-i];x[-180:]*=np.linspace(1,0,180);x*=np.sqrt(np.mean(y[i:j].astype(float)**2)/np.mean(x**2))
 y[i:j]=0;y[i:i+len(x)]=x.clip(-32767,32767);wavfile.write(p,s,y)
 a=[w for w in a if not start<=w['start']<end]
 for w in json.load(open('pickup/words.json')):
  for k in ['start','end']:w[k]=round(start+w[k]/speed,4)
  a.append(w)
 Path('output/words.json').write_text(json.dumps(sorted(a,key=lambda w:w['start']),indent=2))
if __name__=='__main__':main()
