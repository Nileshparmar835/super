from pathlib import Path
import sys,os,subprocess,shutil
os.chdir(Path(__file__).resolve().parent)
def run(*a):subprocess.run([sys.executable,*a],check=True)
if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):sys.exit('FFmpeg and ffprobe must be on PATH.')
if '--voice' in sys.argv or not Path('output/narration.wav').exists():run('voice.py','story.json','output')
run('diction.py');run('sound.py');run('film.py')
if '--preview' not in sys.argv:run('render.py');run('check.py')
