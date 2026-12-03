"""Generate connected English phrases and a timed caption track from Kokoro."""
import argparse,json,tempfile,wave
from pathlib import Path
import numpy as np
import onnxruntime as ort
ort.disable_telemetry_events()
from kokoro_onnx import Kokoro
from kokoro_onnx.sliding import token_edges
from duration_graph import timing_model
ROOT=Path(__file__).resolve().parent
SR=24000
def render_take(engine,session,row):
    spoken=row['spoken'];display=row.get('caption',spoken)
    phones=engine.tokenizer.phonemize(spoken,'en-us');groups=phones.split()
    labels=display.split()
    # For a phone/name which expands to several words, the author may group captions explicitly.
    if 'labels' in row:labels=row['labels']
    if len(labels)!=len(groups):raise ValueError(f'Provide one labels entry per phoneme group for {spoken!r}. Groups: {groups}')
    tokens=engine.tokenizer.tokenize(phones)
    if len(tokens)>500:raise ValueError('Split this line at a natural breath.')
    key=engine._tokens_input
    args={key:np.array([[0,*tokens,0]],dtype=engine._input_dtypes[key]),
        'style':engine._style_for(engine.get_voice_style('am_michael'),len(tokens)),
        'speed':np.array([row.get('speed',1.0)],dtype=engine._input_dtypes['speed'])}
    raw,durations=session.run(None,args);y=raw.ravel()
    edges=token_edges(durations.ravel(),len(y))[1:]
    active=np.flatnonzero(abs(y)>.003)
    if not len(active):raise ValueError(f'Silent take: {spoken}')
    lo=max(0,active[0]-650);hi=min(len(y),active[-1]+1200)
    y=y[lo:hi].copy();y[:72]*=np.linspace(0,1,72);y[-72:]*=np.linspace(1,0,72)
    marks=[];i=0
    for label,group in zip(labels,groups):
        j=i+len(engine.tokenizer.tokenize(group))
        marks.append(dict(text=label,start=float(np.clip(edges[i]-lo,0,len(y)))/SR,end=float(np.clip(edges[j]-lo,0,len(y)))/SR))
        i=j+1
    return y,marks
def main():
    ap=argparse.ArgumentParser();ap.add_argument('phrases',type=Path);ap.add_argument('folder',type=Path);a=ap.parse_args()
    pieces=[];words=[];beats=[];n=0;opts=ort.SessionOptions();opts.intra_op_num_threads=3;opts.inter_op_num_threads=1
    with tempfile.TemporaryDirectory() as tmp:
        timed=Path(tmp)/'timed.onnx';timing_model(ROOT/'models/kokoro-v1.0.int8.onnx',timed)
        sess=ort.InferenceSession(str(timed),sess_options=opts,providers=['CPUExecutionProvider'])
        engine=Kokoro.from_session(sess,str(ROOT/'models/voices-v1.0.bin'))
        for row in json.loads(a.phrases.read_text()):
            y,marks=render_take(engine,sess,row)
            beats.append(dict(id=row["id"],start=round(n/SR,5),speech_end=round((n+len(y))/SR,5),text=row["spoken"]))
            words.extend(dict(text=m['text'],start=round(m['start']+n/SR,4),end=round(m['end']+n/SR,4)) for m in marks)
            pause=np.zeros(round(SR*row.get('pause',.22)));pieces.extend([y,pause]);n+=len(y)+len(pause)
    audio=np.concatenate(pieces);audio*=.86/max(.001,np.abs(audio).max())
    a.folder.mkdir(parents=True,exist_ok=True)
    with wave.open(str(a.folder/'narration.wav'),'wb') as f:
        f.setparams((1,2,SR,0,'NONE',''));f.writeframes((audio*32767).astype('<i2').tobytes())
    (a.folder/'words.json').write_text(json.dumps(words,indent=2))
    (a.folder/"beats.json").write_text(json.dumps(beats,indent=2))
    print(f'{n/SR:.2f} s, {len(words)} timed words')
if __name__=='__main__':main()
