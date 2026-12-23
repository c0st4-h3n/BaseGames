// Chão e luz provisórios para testar o core sozinho: só com ?coredev na URL e enquanto não houver mundo de verdade.
import * as THREE from 'three';

export function installDevWorld(ctx) {
  if (!ctx.params.has('coredev') || ctx.world?.heightAt) return;
  const s = ctx.scene, g = new THREE.Group(); g.name = 'coredev'; s.add(g);
  s.background = new THREE.Color(0x1a2130); s.fog = new THREE.Fog(0x1a2130, 30, 130);
  g.add(new THREE.HemisphereLight(0x9fb2dc, 0x2a2622, 1.5)); const d = new THREE.DirectionalLight(0xffd9ae, 2.2); d.position.set(6, 12, 4); g.add(d);
  const h = (x, z) => Math.sin(x * 0.05) * Math.cos(z * 0.06) * 1.6 * Math.min(1, Math.hypot(x, z) / 40);
  const geo = new THREE.PlaneGeometry(400, 400, 100, 100).rotateX(-Math.PI / 2), p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, h(p.getX(i), p.getZ(i))); geo.computeVertexNormals();
  g.add(new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: 0x4a5244 })));
  const colliders = [{ x: 8, z: 0, r: 1.6, h: 4 }, { x: -7, z: 3, r: 2.4, h: 6 }, { x: 0, z: 30, r: 2, h: 5 }];
  for (const c of colliders) { const m = new THREE.Mesh(new THREE.CylinderGeometry(c.r, c.r * 1.1, c.h, 7), new THREE.MeshLambertMaterial({ color: 0x5b6070 })); m.position.set(c.x, h(c.x, c.z) + c.h / 2, c.z); g.add(m); }
  const grid = new THREE.GridHelper(200, 50, 0x6a7288, 0x3a4152); grid.position.y = 0.06; g.add(grid);
  const out = { x: 0, z: 0 };
  Object.assign(ctx.world || (ctx.world = {}), { heightAt: h, colliders, collide(x, z, r) { out.x = x; out.z = z; for (const c of colliders) { const dx = out.x - c.x, dz = out.z - c.z, l = Math.hypot(dx, dz), m = c.r + r; if (l < m && l > 0) { out.x = c.x + dx / l * m; out.z = c.z + dz / l * m; } } return out; } });
}
