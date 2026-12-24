// node tools/trailer/montage.mjs — corta as tomadas nos compassos, aplica fades e textos, junta o áudio → trailer/veu-de-cinzas-trailer.mp4
import { execFileSync } from 'node:child_process'; import { mkdir } from 'node:fs/promises';
import { WORK, ROOT } from './lib.mjs'; import { SEGS, CARDS, T1, T2, TOTAL, FPS } from './timeline.mjs';
const OUT = `${ROOT}/trailer/veu-de-cinzas-trailer.mp4`, inp = [], f = []; await mkdir(`${ROOT}/trailer`, { recursive: true });
const N = SEGS.at(-1).f0 + SEGS.at(-1).n, D = N / FPS;
const IN = { titulo: 1.1, chama: 0.45, fardo: 0.3, logo: 0.7 }, OUTF = { titulo: 0.35, olho: 0.3, golpe: 0.12, logo: 1.3 }; // mergulhos no preto; o resto é corte seco
SEGS.forEach((s, i) => { inp.push('-i', `${WORK}/${s.name}.mp4`); const d = s.n / FPS; f.push(`[${i}:v]trim=end_frame=${s.n},setpts=PTS-STARTPTS,format=yuv420p${IN[s.name] ? `,fade=t=in:st=0:d=${IN[s.name]}` : ''}${OUTF[s.name] ? `,fade=t=out:st=${(d - OUTF[s.name]).toFixed(3)}:d=${OUTF[s.name]}` : ''}[s${i}]`); });
f.push(SEGS.map((_, i) => `[s${i}]`).join('') + `concat=n=${SEGS.length}:v=1:a=0[v0]`); let v = 'v0';
CARDS.forEach((c, k) => { const i = SEGS.length + k; inp.push('-i', `${WORK}/card_${c.id}.mov`); f.push(`[${i}:v]format=yuva420p,setpts=PTS-STARTPTS+${(Math.round(c.at * FPS) / FPS).toFixed(5)}/TB[c${k}]`, `[${v}][c${k}]overlay=eof_action=pass:format=yuv420[v${k + 1}]`); v = `v${k + 1}`; });
const A = SEGS.length + CARDS.length; inp.push('-i', `${WORK}/audio.wav`);
f.push(`[${A}:a]aresample=48000,volume=${process.env.GAIN || '1.5dB'},alimiter=limit=0.80:attack=3:release=80:level=false,afade=t=out:st=${(D - 1.6).toFixed(3)}:d=1.6,apad,atrim=end=${D.toFixed(4)}[a]`);
// duas passagens: o tamanho final fica previsível (~38 MB)
const run = (pass) => execFileSync('ffmpeg', ['-y', '-loglevel', 'warning', ...inp, '-filter_complex', (pass === 1 ? f.slice(0, -1) : f).join(';'), '-map', `[${v}]`, ...(pass === 1 ? [] : ['-map', '[a]']), '-r', String(FPS), '-frames:v', String(N), '-pass', String(pass), '-passlogfile', `${WORK}/x264`, '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-b:v', process.env.VBR || '5400k', '-maxrate', '10M', '-bufsize', '16M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', ...(pass === 1 ? ['-an', '-f', 'null', '-'] : [OUT])], { stdio: 'inherit' });
run(1); run(2);
console.log(OUT, D.toFixed(2), 's'); for (const s of SEGS) console.log((s.f0 / FPS).toFixed(2).padStart(6), s.name);
