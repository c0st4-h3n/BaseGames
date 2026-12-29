/* Materiais das peças soltas do mundo aberto (web/assets/mundo.json, feito por blender/z_pecas.py). Só definições: quem monta e espalha as peças é o MUNDO.
   As peças usam também materiais já prontos do núcleo (casca, musgo, pedra, ferro, vela, cartoes), da Coutada (cou_casca, cou_folhas, cou_osso, cou_corda...) e do canil (z_tabua, z_palha, z_pardo, z_brasao, z_brasa...). O material só é procurado na hora de usar: a ordem das tags não importa, mas zonas/coutada.js e zonas/canil.js precisam estar na página.
   Texturas novas: t_mun_mato.png (trigo, capim, junco, taboa), t_mun_ramos.png (pinho, cardo, galho pelado, cerca viva), t_mun_rocha.jpg, t_mun_carvao.jpg, t_mun_sebe.jpg. */
'use strict';
{
const C = ENG.C, D = THREE.DoubleSide, m = (n, t, o) => J.material('mun_' + n, t, o);
m('mato', 't_mun_mato.png', { cut: .4, side: D, sway: .6, tint: C(1.46, 1.15, .82) });
m('ramos', 't_mun_ramos.png', { cut: .4, side: D, tint: C(1.25, 1.2, 1.2) });
m('galho', 't_mun_ramos.png', { cut: .4, side: D, tint: C(1.75, 1.75, 1.95) });
m('branco', 't_casca.jpg', { side: D, tint: C(2.3, 2.3, 2.6) });
m('rocha', 't_mun_rocha.jpg', { side: D, bias: -.2, tint: C(1.12, 1.08, 1.2) });
m('carvao', 't_mun_carvao.jpg', { side: D, tint: C(1, .95, 1.05) });
m('cinza', 't_cou_trilha.jpg', { side: D, bias: .8, tint: C(.78, .98, 1.12) });
m('sebe', 't_mun_sebe.jpg', { side: D, tint: C(1.05, 1, 1.05) });
m('tora', 't_cou_casca.jpg', { side: D, tint: C(.92, .84, .92) });
m('cerne', 't_madeira.jpg', { side: D, tint: C(1.5, 1.25, .95) });
m('lama', 't_cou_trilha.jpg', { side: D, tint: C(.8, .7, .7) });
m('fungo', 't_cou_agua.jpg', { side: D, tint: C(1.3, 1.5, 1.25), emit: .85 });
}
