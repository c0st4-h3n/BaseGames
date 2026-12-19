"""Gera legenda karaokê (.ass) palavra a palavra a partir de lines.json + timeline.json.
uso: python captions.py <lines.json> <timeline.json> <saida.ass>
"""
import json, re, sys
lines = {l[0]: l for l in json.load(open(sys.argv[1]))}
TL = json.load(open(sys.argv[2]))
SKIP = {'L19', 'L21'}           # falas que já aparecem em balão
SUB = {'dezesseis': '16', 'cem': '100'}
def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"
out = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: K,Nunito Black,110,&H00FFFFFF,&H00FFFFFF,&H00161616,&H64000000,-1,0,0,0,100,100,1,0,1,10,4,5,60,60,0,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
Y = 1440
for l in TL['lines']:
    if l['id'] in SKIP: continue
    text = lines[l['id']][2]
    words = text.split()
    wts = [len(re.sub(r'\W', '', w)) + 2 + (4 if re.search(r'[,.:!?]$', w) else 0) for w in words]
    dur = l['end'] - l['start']; tot = sum(wts); t = l['start']; times = []
    for w in wts:
        times.append((t, t + dur * w / tot)); t += dur * w / tot
    # pedaços de até 3 palavras, quebrando na pontuação
    chunks, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if len(cur) == 3 or re.search(r'[,.:!?]$', w): chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    def disp(w):
        core = re.sub(r'[^\wÀ-ÿ]', '', w)
        return SUB.get(core.lower(), w.rstrip(',.:') if not w.endswith(('?', '!')) else w).upper()
    for ci, ch in enumerate(chunks):
        for k, i in enumerate(ch):
            st = times[i][0]
            en = times[i][1] if k < len(ch) - 1 else (times[chunks[ci + 1][0]][0] if ci + 1 < len(chunks) else l['end'] + .15)
            parts = []
            for j in ch:
                wd = disp(words[j])
                if j == i: parts.append(r"{\c&H3FD2FF&\fscx112\fscy112\t(0,90,\fscx100\fscy100)}" + wd + r"{\c&HFFFFFF&}")
                else: parts.append(wd)
            out.append(f"Dialogue: 0,{ts(st)},{ts(en)},K,,0,0,0,,{{\\pos(540,{Y})}}" + " ".join(parts))
open(sys.argv[3], 'w').write("\n".join(out) + "\n")
print(len(out), 'linhas')
