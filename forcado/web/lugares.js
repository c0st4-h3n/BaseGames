/* Lugares do mundo aberto: materiais (lug_*) e o que cada lugar faz enquanto o jogador está perto. Modelos em blender/z_lugares.py; leitura e recompensa são de quem usa as marcas. */
'use strict';
{
const { R, clamp, lerp, sm, PI, T } = J, C = ENG.C, D = T.DoubleSide, m = (n, t, o) => J.material('lug_' + n, t, o);
/* ------------------------------------------------------------ materiais */
m('sapo', 't_lug_sapo.jpg', { side: D, tint: C(1.05, 1.1, 1) }); m('queimado', 't_lug_queimado.jpg', { side: D }); m('cascalho', 't_lug_cascalho.jpg', { side: D }); m('vitral', 't_lug_vitral.png', { cut: .5, side: D, emit: .92, fog: .35, tint: C(1.15, 1.1, 1.15) });
m('placas', 't_lug_placas.png', { cut: .5, side: D, tint: C(1.12, 1.12, 1.16), bias: -.5 }); m('olhos', 't_lug_placas.png', { cut: .5, side: D, emit: 1, fog: .35, tint: C(1.1, 1.05, 1), bias: -.6 }); m('cera', 't_pedra.jpg', { side: D, tint: C(1.7, .30, .26), emit: .12, bias: 2 });
m('solar', 't_muro.jpg', { side: D, tint: C(1.55, 1.5, 1.52) }); m('rocha', 't_pedra.jpg', { side: D, tint: C(.80, .78, .96), bias: .8 }); m('lodo', 't_pedra.jpg', { side: D, tint: C(.66, .92, .92), bias: .6 }); m('sebe', 't_zon_feno.jpg', { side: D, tint: C(.46, .56, .40) }); m('estatua', 't_pedra.jpg', { side: D, tint: C(1.55, 1.5, 1.62) }); m('cinza', 't_zon_reboco.jpg', { side: D, tint: C(.62, .60, .70), bias: 1 }); m('corda', 't_zon_feno.jpg', { side: D, tint: C(.95, .88, .80) }); m('pena', 't_pedra.jpg', { side: D, tint: C(.70, .78, 1.12) }); m('agua', 't_cou_agua.jpg', { side: D, emit: .30, tint: C(.42, .62, .70), bias: 1.4 });
}
