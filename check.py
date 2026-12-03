from film import *
from pathlib import Path
import re
p='output/The-Yellow-Coat.mp4'
def ts(t):
 n=round(t*1000);return '%02d:%02d:%02d,%03d'%(n//3600000,n//60000%60,n//1000%60,n%1000)
def verify():
 streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))['streams'];v=next(x for x in streams if x['codec_type']=='video');a=next(x for x in streams if x['codec_type']=='audio')
 assert (v['width'],v['height'],v['r_frame_rate'],v['codec_name'],v['pix_fmt'],a['codec_name'])==(720,1280,'30/1','h264','yuv420p','aac')
 assert abs(float(v['duration'])-T)<.05 and abs(float(a['duration'])-T)<.05
 assert all(0<=s<e<=T and font(48).getlength(t)<650 for s,e,t in groups)
 assert all(a[1]<=b[0]+.001 for a,b in zip(groups,groups[1:]))
 assert all(a<b for a,b in zip(cuts,cuts[1:]))
 Path('output/The-Yellow-Coat.srt').write_text(''.join(f'{i+1}\n{ts(s)} --> {ts(e)}\n{t}\n\n' for i,(s,e,t) in enumerate(groups)),encoding='utf8')
 r=subprocess.run(['ffmpeg','-nostats','-xerror','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True)
 info=r.stderr.decode(errors='replace').split('Summary:')[-1].split('[out#')[0]
 summary=f"{v['duration']} s • {v['nb_frames']} frames • 720 × 1280 • 30 fps • H.264/AAC\n{len(cuts)-1} shots • {len(groups)} caption cues • Full stream decode passed\n"+info
 Path('output/Verification.txt').write_text(summary,encoding='utf8');print(summary)
if __name__=='__main__':verify()
