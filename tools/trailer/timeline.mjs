// Linha do tempo do trailer: os cortes caem nos compassos das duas peças do próprio jogo.
export const FPS = 30, BT = 180 / 62, BB = 240 / 104; // compasso de "O Olho que Sonha" e de "Missa do Sol Negro"
export const T1 = BT * 7.07, T2 = T1 + BB * 12, LOGO = 6.8, TOTAL = T2 + LOGO; // entra o chefe · corte para o logotipo
/** [tomada, duração] em ordem. */
export const CUT = [
  ['titulo', BT * 3], ['chama', BT], ['catedral', BT], ['costelas', BT], ['rosto', BT * 0.535], ['olho', BT * 0.535],
  ['fardo', BB * 1.5], ['cavaleiro', BB * 1.5], ['mago', BB * 1.5], ['assassina', BB * 1.5], ['praca', BB], ['cacada', BB],
  ['morvak', BB], ['grupo', BB], ['cerco', BB], ['golpe', BB], ['logo', LOGO],
];
let at = 0; export const SEGS = CUT.map(([name, d]) => { const a = at; at += d; const f0 = Math.round(a * FPS), f1 = Math.round(at * FPS); return { name, at: a, f0, n: f1 - f0 }; });
export const at_ = (n) => SEGS.find((s) => s.name === n).at;
/** Textos: estilo, linhas, entrada e duração em s. */
export const CARDS = [
  { id: 'c1', cls: 'fala', html: 'O sol morreu.', at: 1.1, dur: 2.7 },
  { id: 'c2', cls: 'fala', html: 'Algo abriu os olhos.', at: 4.7, dur: 3.5 },
  { id: 'c3', cls: 'titulo', html: 'Escolha seu fardo', at: at_('fardo') + 0.1, dur: BB * 1.5 - 0.15 },
  { id: 'k1', cls: 'classe', html: '<b>Cavaleiro Oco</b><i>Julgamento Final</i>', at: at_('cavaleiro') + 0.08, dur: BB * 1.5 - 0.1 },
  { id: 'k2', cls: 'classe', html: '<b>Arauto do Eclipse</b><i>Eclipse</i>', at: at_('mago') + 0.08, dur: BB * 1.5 - 0.1 },
  { id: 'k3', cls: 'classe', html: '<b>Lâmina do Silêncio</b><i>Mil Cortes</i>', at: at_('assassina') + 0.08, dur: BB * 1.5 - 0.1 },
  { id: 'f1', cls: 'fim', html: '<b>Jogue no navegador — PC e celular</b><i>Em desenvolvimento</i>', at: at_('logo') + 1.5, dur: LOGO - 2.0 },
];
