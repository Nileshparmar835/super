import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from film import *
from multiprocessing import Pool
def render(n):
 img=frame(n/30)
 b=io.BytesIO();img.save(b,'JPEG',quality=96,subsampling=0);return b.getvalue()
if __name__=='__main__':
 n=math.ceil(T*30)
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-i','output/mix.wav','-vf','scale=in_range=full:out_range=tv,format=yuv420p','-color_range','tv','-c:v','libx264','-preset','veryfast','-threads','3','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','output/The-Yellow-Coat.mp4'],stdin=subprocess.PIPE)
 with Pool(int(os.getenv('WORKERS','5'))) as workers:
  for i,b in enumerate(workers.imap(render,range(n),chunksize=4)):
   p.stdin.write(b)
   if i%120==0:print(i,n,flush=True)
 p.stdin.close();assert p.wait()==0
