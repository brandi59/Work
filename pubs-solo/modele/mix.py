import json,subprocess,sys
v=sys.argv[1];names={'1':''}
sfx=json.load(open(f'sfx{v}.json'));N=len(__import__('os').listdir(f'frames{v}'));END=N/30
inp=['-framerate','30','-i',f'frames{v}/f%04d.jpg','-i',f'audio/voice{v}.wav','-i','audio/music.mp3','-i','audio/salon.wav']
fc=[f"[1:a]adelay=250|250,apad,atrim=0:{END}[vo]",
    f"[2:a]atrim=0:{END},volume=-19dB,afade=t=in:d=0.3,afade=t=out:st={END-0.8}:d=0.8[mu]",
    f"[3:a]atrim=0:{END},volume=-21dB,afade=t=in:d=0.4,afade=t=out:st={END-0.8}:d=0.8[rn]"]
lab=['[vo]','[mu]','[rn]']
for i,c in enumerate(sfx):
  inp+=['-i',f"sfx/{c['name']}.mp3"];k=4+i;ms=int(c['t']*1000)
  fc.append(f"[{k}:a]atrim=0:1.6,afade=t=out:st=1.2:d=0.4,volume={c['gain']-6}dB,adelay={ms}|{ms}[s{i}]");lab.append(f'[s{i}]')
fc.append(''.join(lab)+f"amix=inputs={len(lab)}:normalize=0:duration=first,alimiter=limit=0.95[a]")
name=sys.argv[2] if len(sys.argv)>2 else "pub_dialogue"
out=f"/home/user/Work/livrables/{name}.mp4"
subprocess.run(['ffmpeg','-y','-v','error',*inp,'-filter_complex',';'.join(fc),'-map','0:v','-map','[a]','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',str(END),out],check=True)
print(out,len(sfx),'sfx')
