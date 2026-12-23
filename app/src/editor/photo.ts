// "Trazer uma imagem": abre a foto, tira o fundo e põe o personagem no meio da
// folha, do tamanho do molde. Tudo no aparelho.
import { cutout } from '../lib/pixels';

/** Lado maior em que a foto é olhada. */
const LOOK = 1500;

const surface = (w: number, h: number) => {
  const c = document.createElement('canvas');
  c.width = Math.max(1, Math.round(w));
  c.height = Math.max(1, Math.round(h));
  const ctx = c.getContext('2d', { willReadFrequently: true })!;
  ctx.imageSmoothingQuality = 'high';
  return { c, ctx };
};

/** Os pixels prontos para colar na folha, ou por que não deu. */
export async function placePhoto(file: Blob, W: number, H: number): Promise<{ x: number; y: number; w: number; h: number; px: Uint8Array } | string> {
  let img: ImageBitmap;
  try {
    img = await createImageBitmap(file);
  } catch {
    return 'Não consegui abrir essa imagem. Tente uma foto JPG ou PNG.';
  }
  const k = Math.min(1, LOOK / Math.max(img.width, img.height));
  const a = surface(img.width * k, img.height * k);
  a.ctx.drawImage(img, 0, 0, a.c.width, a.c.height);
  img.close();
  const cut = cutout({ w: a.c.width, h: a.c.height, px: a.ctx.getImageData(0, 0, a.c.width, a.c.height).data });
  if (!cut) return 'Não achei o personagem. Tente uma foto com fundo claro e liso.';
  const b = surface(cut.w, cut.h);
  b.ctx.putImageData(new ImageData(cut.px as Uint8ClampedArray<ArrayBuffer>, cut.w, cut.h), 0, 0);
  // Folga em cima para pular e dos lados para abrir os braços.
  const s = Math.min((H * 0.82) / cut.h, (W * 0.7) / cut.w);
  const w = Math.max(1, Math.round(cut.w * s));
  const h = Math.max(1, Math.round(cut.h * s));
  const d = surface(w, h);
  d.ctx.drawImage(b.c, 0, 0, w, h);
  return { x: Math.round((W - w) / 2), y: Math.max(0, H - 90 - h), w, h, px: new Uint8Array(d.ctx.getImageData(0, 0, w, h).data.buffer) };
}
