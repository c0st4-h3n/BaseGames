import json,subprocess,os
import sys
L=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'lines.json'))
os.makedirs('wav',exist_ok=True)
t=0;out=[]
for i,(id,v,txt,gap) in enumerate(L):
    raw=f'wav/{id}_raw.wav';fin=f'wav/{id}.wav'
    ls={'n':'0.95','p':'1.15','w':'1.1','g':'1.05'}[v]
    subprocess.run(['./venv/bin/piper','-m','pt_BR-faber-medium.onnx','--length_scale',ls,'--sentence_silence','0.12','-f',raw],input=txt.encode(),check=True,capture_output=True)
    if v=='n': af='asetrate=22050*1.07,aresample=44100,atempo=0.9346,highpass=f=80,acompressor=threshold=0.1:ratio=3,volume=1.4'
    if v=='p': af='asetrate=22050*1.32,aresample=44100,atempo=0.82,aecho=0.6:0.5:40:0.25,volume=1.3'
    if v=='g': af='asetrate=22050*1.24,aresample=44100,atempo=0.84,highpass=f=120,acompressor=threshold=0.1:ratio=3,volume=1.35'
    if v=='w': af='asetrate=22050*1.28,aresample=44100,atempo=0.85,highpass=f=300,aecho=0.7:0.6:60:0.3,volume=1.0'
    subprocess.run(['ffmpeg','-v','error','-y','-i',raw,'-af',af+',silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ar','44100','-ac','1',fin],check=True)
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',fin],capture_output=True,text=True).stdout)
    t+=gap
    out.append({'id':id,'v':v,'text':txt,'start':round(t,3),'end':round(t+d,3)})
    t+=d
json.dump({'lines':out,'total':round(t+2.8,3)},open('timeline.json','w'),ensure_ascii=False,indent=1)
print(round(t+2.4,2))
for o in out: print(o['id'],o['start'],o['end'])
