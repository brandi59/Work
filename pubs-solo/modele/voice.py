import subprocess,os,json,numpy as np
CH="highpass=f=90,equalizer=f=220:t=q:w=1:g=-3.5,equalizer=f=500:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=3.5,highshelf=f=8500:g=4,afftdn=nr=8,deesser,acompressor=threshold=-22dB:ratio=2.5:attack=10:release=150,loudnorm=I=-13:TP=-1.5:LRA=11,aresample=44100"
SR="silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.06:stop_threshold=-45dB:stop_silence=0.025"
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/raw.mp3','-af',SR+','+CH+',atempo=1.06','audio/voice1.wav'],check=True)
raw=subprocess.run(['ffmpeg','-v','error','-i','audio/voice1.wav','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout
a=np.frombuffer(raw,np.float32);n=1600;r=[float(np.sqrt(np.mean(a[i:i+n]**2))) for i in range(0,len(a),n)];m=max(r)
open('env.js','w').write('const ENV='+json.dumps([round(min(1,x/m*1.6),3) for x in r])+';')
print('dur',len(a)/48000)
raw=subprocess.run(['ffmpeg','-v','error','-i','audio/voice1.wav','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
from faster_whisper import WhisperModel
m=WhisperModel('small',compute_type='int8');segs,_=m.transcribe(np.frombuffer(raw,np.float32),language='fr',word_timestamps=True)
print(' '.join(f'{w.word.strip()} {w.start:.2f}-{w.end:.2f}' for s in segs for w in s.words))
