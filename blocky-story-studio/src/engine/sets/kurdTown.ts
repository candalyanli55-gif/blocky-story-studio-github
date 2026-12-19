// A bright town street in the look of the user's colour reference (Video A): smooth brick and plaster fronts with white
// window frames, shops with awnings and signs, an asphalt road with yellow centre lines, pale paving, round trees,
// lamp posts and parked cars. Optional: a tea house (tables, stools, tea glasses) and wedding decoration
// (string lights, bunting, a dance floor). The road runs along -Z; x = 0 is its centre. Units are studs.
import * as THREE from "three";
import { makeRng } from "../tex/pocRng";
import { toTexture } from "../tex/textures";

export type Shop = { side: "left" | "right"; index: number; sign: string; awning?: string; signColor?: string; signText?: string };
export type KurdTownParams = {
  seed: number;
  roadHalf: number;          // half the road width (x)
  walk: number;              // pavement width
  length: number;            // how far the street runs (-z)
  sides: ("left" | "right")[];
  colors: string[];          // facade colours, picked in turn
  shops: Shop[];
  trees: boolean; lamps: boolean; cars: boolean;
  /** tables in front of a shop; z defaults to the centre of the first shop whose sign starts with "ÇAY" */
  teahouse: null | { side: "left" | "right"; z?: number; tables: number };
  wedding: null | { z0: number; z1: number; floor?: boolean };
};
export const KURD_TOWN: KurdTownParams = {
  seed: 3, roadHalf: 8, walk: 9, length: 420, sides: ["left", "right"],
  colors: ["#c45a44", "#ecdcc0", "#f4f1ea", "#a8cbe8", "#d98a62", "#f2e2b8", "#b9473c", "#e8e4dc"],
  shops: [
    { side: "left", index: 1, sign: "ÇAYXANE", awning: "#2f9a4a" },
    { side: "right", index: 1, sign: "GOŞT Û BIRINC", awning: "#c8302a" },
    { side: "left", index: 3, sign: "SALONA DAWETÊ", awning: "#e0b040" },
    { side: "right", index: 3, sign: "MARKET", awning: "#3a6ab8" },
  ],
  trees: true, lamps: true, cars: true, teahouse: null, wedding: null,
};

const tex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, repeat: [number, number] = [1, 1]) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!);
  return toTexture(c, repeat);
};
const shade = (hex: string, k: number) => "#" + new THREE.Color(hex).multiplyScalar(k).getHexString();
const isBrick = (hex: string) => { const c = new THREE.Color(hex); return c.r > c.b * 1.6 && c.r > 0.55 && c.g < 0.6; };

/** a facade: brick or plaster, a grid of white-framed windows, a ground floor (shop window or door) */
const facadeTexture = (color: string, cols: number, rows: number, shop: boolean, seed: number) => tex(512, 512 * (rows + 0.9) / cols, (g) => {
  const W = g.canvas.width, H = g.canvas.height, r = makeRng(seed);
  g.fillStyle = color; g.fillRect(0, 0, W, H);
  if (isBrick(color)) { // running-bond bricks with pale mortar
    const bh = 9, bw = 26;
    g.fillStyle = shade(color, 1.18); g.globalAlpha = 0.35;
    for (let y = 0; y < H; y += bh) for (let x = (y / bh) % 2 ? -bw / 2 : 0; x < W; x += bw) if (r() < 0.25) g.fillRect(x + 1, y + 1, bw - 2, bh - 2);
    g.globalAlpha = 1; g.fillStyle = "rgba(240,230,220,0.55)";
    for (let y = 0; y < H; y += bh) { g.fillRect(0, y, W, 1.5); for (let x = (y / bh) % 2 ? -bw / 2 : 0; x < W; x += bw) g.fillRect(x, y, 1.5, bh); }
  } else { // plaster with faint mottling
    for (let i = 0; i < 400; i++) { g.fillStyle = r() < 0.5 ? "rgba(0,0,0,0.03)" : "rgba(255,255,255,0.05)"; g.fillRect(r() * W, r() * H, 8 + r() * 20, 6 + r() * 14); }
  }
  const cw = W / cols, rh = (H - 0.9 * cw) / rows;
  for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
    const x0 = x * cw + cw * 0.22, y0 = y * rh + rh * 0.18, ww = cw * 0.56, wh = rh * 0.62;
    g.fillStyle = "#f6f6f2"; g.fillRect(x0 - 5, y0 - 5, ww + 10, wh + 10);                 // white frame
    const gl = g.createLinearGradient(x0, y0, x0 + ww, y0 + wh); gl.addColorStop(0, "#6f9cc8"); gl.addColorStop(0.55, "#2e4e78"); gl.addColorStop(1, "#4a72a0");
    g.fillStyle = gl; g.fillRect(x0, y0, ww, wh);
    g.fillStyle = "#f6f6f2"; g.fillRect(x0 + ww / 2 - 2, y0, 4, wh); g.fillRect(x0, y0 + wh * 0.4, ww, 4); // mullions
    g.fillStyle = "rgba(255,255,255,0.35)"; g.beginPath(); g.moveTo(x0 + 4, y0 + wh * 0.35); g.lineTo(x0 + ww * 0.25, y0 + 4); g.lineTo(x0 + ww * 0.38, y0 + 4); g.lineTo(x0 + 4, y0 + wh * 0.5); g.fill();
    g.fillStyle = "#e8e6e0"; g.fillRect(x0 - 9, y0 + wh + 5, ww + 18, 6);                    // sill
  }
  // ground floor
  const gy = H - 0.9 * cw;
  g.fillStyle = shade(color, 0.92); g.fillRect(0, gy, W, H - gy);
  g.fillStyle = "#f0eee8"; g.fillRect(0, gy, W, 8);
  if (shop) {
    g.fillStyle = "#2a2a30"; g.fillRect(W * 0.06, gy + 0.2 * cw, W * 0.88, H - gy - 0.2 * cw);
    const gl = g.createLinearGradient(0, gy, W, H); gl.addColorStop(0, "#9cc0e0"); gl.addColorStop(1, "#4a6a90");
    g.fillStyle = gl; g.fillRect(W * 0.08, gy + 0.22 * cw, W * 0.84, H - gy - 0.24 * cw);
    g.fillStyle = "#2a2a30"; for (const u of [0.36, 0.64]) g.fillRect(W * u, gy + 0.2 * cw, 5, H);
  } else {
    const dx = W * 0.42; g.fillStyle = "#f6f6f2"; g.fillRect(dx - 5, gy + 0.25 * cw, W * 0.16 + 10, H);
    g.fillStyle = "#6a3a22"; g.fillRect(dx, gy + 0.25 * cw + 5, W * 0.16, H);
  }
});

const signTexture = (text: string, bg: string, fg: string) => tex(1024, 192, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, 1024, 192);
  g.strokeStyle = "rgba(255,255,255,0.6)"; g.lineWidth = 8; g.strokeRect(10, 10, 1004, 172);
  g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle";
  let size = 118; g.font = `900 ${size}px Poppins, Arial Black, sans-serif`;
  while (g.measureText(text).width > 930 && size > 40) { size -= 6; g.font = `900 ${size}px Poppins, Arial Black, sans-serif`; }
  g.fillText(text, 512, 100);
});

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial({ roughness: 0.8, ...o });
const put = (scene: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material | THREE.Material[], x: number, y: number, z: number, opts: { ry?: number; rx?: number; rz?: number; cast?: boolean } = {}) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(opts.rx ?? 0, opts.ry ?? 0, opts.rz ?? 0);
  m.castShadow = opts.cast ?? true; m.receiveShadow = true; scene.add(m); return m;
};

export const buildKurdTown = (scene: THREE.Scene, p: KurdTownParams) => {
  const r = makeRng(p.seed), R = p.roadHalf, Wk = p.walk, L = p.length;
  // ---- ground: asphalt, markings, pavement, kerbs
  const asphalt = tex(512, 512, (g) => {
    g.fillStyle = "#6c6e74"; g.fillRect(0, 0, 512, 512);
    const rr = makeRng(5); for (let i = 0; i < 5000; i++) { g.fillStyle = rr() < 0.5 ? "rgba(0,0,0,0.06)" : "rgba(255,255,255,0.05)"; g.fillRect(rr() * 512, rr() * 512, 2, 2); }
  }, [2 * R / 16, L / 16]);
  put(scene, new THREE.PlaneGeometry(2 * R, L + 200), std({ map: asphalt, roughness: 0.92 }), 0, 0, -L / 2 + 60, { rx: -Math.PI / 2, cast: false });
  const yellow = std({ color: "#f2c21c", roughness: 0.6 }), white = std({ color: "#f4f4f0", roughness: 0.6 });
  for (const dx of [-0.32, 0.32]) put(scene, new THREE.PlaneGeometry(0.3, L + 200), yellow, dx, 0.012, -L / 2 + 60, { rx: -Math.PI / 2, cast: false });
  for (const sx of [-1, 1]) put(scene, new THREE.PlaneGeometry(0.3, L + 200), white, sx * (R - 0.8), 0.012, -L / 2 + 60, { rx: -Math.PI / 2, cast: false });
  const tiles = tex(256, 256, (g) => {
    g.fillStyle = "#d8d8d4"; g.fillRect(0, 0, 256, 256); g.fillStyle = "#b8b8b4";
    for (let i = 0; i <= 256; i += 64) { g.fillRect(i, 0, 3, 256); g.fillRect(0, i, 256, 3); }
    const rr = makeRng(9); for (let i = 0; i < 600; i++) { g.fillStyle = "rgba(0,0,0,0.04)"; g.fillRect(rr() * 256, rr() * 256, 3, 3); }
  }, [Wk / 4, (L + 200) / 4]);
  const kerb = std({ color: "#c4c4c0" });
  for (const sx of [-1, 1]) {
    put(scene, new THREE.BoxGeometry(Wk, 0.35, L + 200), std({ map: tiles }), sx * (R + Wk / 2), 0.175, -L / 2 + 60, { cast: false });
    put(scene, new THREE.BoxGeometry(0.4, 0.4, L + 200), kerb, sx * (R + 0.2), 0.2, -L / 2 + 60, { cast: false });
  }
  // the far ground beyond the buildings (seen in high shots)
  put(scene, new THREE.PlaneGeometry(2000, 2000), std({ color: "#cfd2d4" }), 0, -0.02, -300, { rx: -Math.PI / 2, cast: false });

  // ---- buildings
  const fronts: Record<string, { z: number; w: number }[]> = { left: [], right: [] };
  const shopCentres: { side: string; sign: string; z: number; w: number }[] = [];
  let ci = 0;
  for (const side of p.sides) {
    const sx = side === "left" ? -1 : 1, x = sx * (R + Wk);
    let z = 40, i = 0;
    while (z > -L) {
      const w = 14 + Math.floor(r() * 3) * 3, floors = 3 + Math.floor(r() * 4), depth = 16, h = floors * 4.2 + 4;
      const color = p.colors[ci++ % p.colors.length];
      const shop = p.shops.find((s) => s.side === side && s.index === i);
      const cols = Math.max(2, Math.round(w / 4.6));
      const front = std({ map: facadeTexture(color, cols, floors, !!shop || r() < 0.4, p.seed * 100 + i + (sx > 0 ? 50 : 0)), roughness: 0.85 });
      const sideM = std({ color: shade(color, 0.9) });
      // material order: +x, -x, +y, -y, +z, -z. The front faces the road (toward x = 0).
      const mats = sx < 0 ? [front, sideM, sideM, sideM, sideM, sideM] : [sideM, front, sideM, sideM, sideM, sideM];
      if (sx < 0) front.map!.repeat.set(1, 1);
      put(scene, new THREE.BoxGeometry(depth, h, w), mats, x + sx * depth / 2, h / 2, z - w / 2);
      // cornice and roof edge
      put(scene, new THREE.BoxGeometry(depth + 0.8, 0.9, w + 0.2), std({ color: "#f2f0ea" }), x + sx * depth / 2 - sx * 0.4, h + 0.2, z - w / 2);
      put(scene, new THREE.BoxGeometry(0.6, 0.5, w), std({ color: "#f2f0ea" }), x - sx * 0.1, 4.4, z - w / 2); // band above the ground floor
      if (shop) {
        const aw = std({ color: shop.awning ?? "#2f9a4a", roughness: 0.7 });
        put(scene, new THREE.BoxGeometry(3.4, 0.25, w - 2), aw, x - sx * 1.6, 4.0, z - w / 2, { rz: sx * 0.32 });
        put(scene, new THREE.BoxGeometry(0.15, 0.9, w - 2), aw, x - sx * 3.25, 3.35, z - w / 2);
        const sign = put(scene, new THREE.PlaneGeometry(w - 3, (w - 3) * 0.19), std({ map: signTexture(shop.sign, shop.signColor ?? "#1f4a2a", shop.signText ?? "#ffffff"), roughness: 0.5, emissive: "#ffffff", emissiveIntensity: 0.08 }), x - sx * 0.35, 5.9, z - w / 2, { ry: -sx * Math.PI / 2, cast: false });
        { const sm = sign.material as THREE.MeshStandardMaterial; sm.emissiveMap = sm.map; }
      }
      fronts[side].push({ z, w });
      if (shop) shopCentres.push({ side, sign: shop.sign, z: z - w / 2, w });
      z -= w + 0.0; i++;
    }
  }
  // ---- trees, lamps, benches along the pavement
  const trunk = std({ color: "#7a5434" }), leaf = std({ color: "#4fb04a", roughness: 0.75 }), leaf2 = std({ color: "#3e9a3e", roughness: 0.75 });
  const ball = new THREE.IcosahedronGeometry(1, 2);
  const lampM = std({ color: "#2a2c30", roughness: 0.5 }), bulb = std({ color: "#fff6d8", emissive: "#fff2c8", emissiveIntensity: 0.8 });
  for (const sx of [-1, 1]) {
    for (let z = 10; z > -L; z -= 16) {
      if (p.trees) {
        const tx = sx * (R + 2.2), tz = z + (sx > 0 ? 8 : 0);
        put(scene, new THREE.CylinderGeometry(0.35, 0.45, 5.5, 8), trunk, tx, 3, tz);
        for (const [dx, dy, dz, s, m] of [[0, 7.4, 0, 2.6, leaf], [1.3, 6.6, 0.6, 1.9, leaf2], [-1.2, 6.8, -0.5, 2.0, leaf], [0.2, 8.9, -0.3, 1.8, leaf2]] as [number, number, number, number, THREE.Material][]) {
          const b = put(scene, ball, m, tx + dx, dy, tz + dz); b.scale.setScalar(s);
        }
      }
      if (p.lamps && Math.round(z / 16) % 2 === 0) {
        const lx = sx * (R + 1.0), lz = z - 6;
        put(scene, new THREE.CylinderGeometry(0.14, 0.18, 9, 8), lampM, lx, 4.6, lz);
        put(scene, new THREE.BoxGeometry(1.8, 0.2, 0.25), lampM, lx - sx * 0.8, 9.1, lz);
        put(scene, new THREE.BoxGeometry(0.8, 0.35, 0.6), bulb, lx - sx * 1.6, 8.9, lz, { cast: false });
      }
    }
  }
  // ---- parked cars
  if (p.cars) {
    const carCols = ["#f4f4f0", "#f2c21c", "#c8302a", "#3a6ab8", "#2b2b2e"];
    const glass = std({ color: "#2a3a50", roughness: 0.2 }), wheel = std({ color: "#1a1a1c" });
    for (let k = 0; k < 6; k++) {
      const sx = k % 2 ? 1 : -1, cz = -30 - k * 38 - r() * 10, cx = sx * (R - 3), body = std({ color: carCols[k % carCols.length], roughness: 0.45 });
      put(scene, new THREE.BoxGeometry(3.6, 1.5, 8), body, cx, 1.25, cz);
      put(scene, new THREE.BoxGeometry(3.2, 1.3, 4.4), body, cx, 2.6, cz + 0.4);
      put(scene, new THREE.BoxGeometry(3.25, 1.0, 4.0), glass, cx, 2.6, cz + 0.4, { cast: false });
      for (const [wx, wz] of [[-1.8, 2.6], [1.8, 2.6], [-1.8, -2.6], [1.8, -2.6]]) put(scene, new THREE.CylinderGeometry(0.75, 0.75, 0.5, 14), wheel, cx + wx, 0.75, cz + wz, { rz: Math.PI / 2 });
    }
  }
  // ---- tea house: low tables and stools in front of a shop, tea glasses, a samovar
  if (p.teahouse) {
    const t = p.teahouse, sx = t.side === "left" ? -1 : 1;
    const cay = shopCentres.find((c) => c.side === t.side && c.sign.startsWith("ÇAY"));
    const tz0 = t.z ?? (cay ? cay.z + cay.w / 2 - 3.5 : -20);
    const wood = std({ color: "#8a5a34" }), stoolM = std({ color: "#c8302a" }), top = std({ color: "#f2efe8" }), tea = std({ color: "#b8401c", roughness: 0.2, transparent: true, opacity: 0.88 });
    for (let k = 0; k < t.tables; k++) {
      const tx = sx * (R + 4.6), tz = tz0 - k * 7;
      put(scene, new THREE.CylinderGeometry(1.2, 1.2, 0.16, 16), top, tx, 2.5, tz);
      put(scene, new THREE.CylinderGeometry(0.15, 0.2, 2.4, 8), wood, tx, 1.3, tz);
      for (const [dx, dz] of [[1.2, 1.2], [-1.2, -1.2], [1.3, -1.3]]) put(scene, new THREE.CylinderGeometry(0.06, 0.06, 0.12, 8), top, tx + dx * 0.4, 2.65, tz + dz * 0.4);
      for (const [dx, dz] of [[0.35, 0.3], [-0.4, 0.1], [0.1, -0.45]]) put(scene, new THREE.CylinderGeometry(0.17, 0.12, 0.42, 10), tea, tx + dx, 2.79, tz + dz, { cast: false });
      for (const a of [0, 2.1, 4.2]) {
        const qx = tx + Math.sin(a) * 2.6, qz = tz + Math.cos(a) * 2.6;
        put(scene, new THREE.CylinderGeometry(0.75, 0.75, 0.25, 12), stoolM, qx, 1.5, qz);
        put(scene, new THREE.CylinderGeometry(0.12, 0.12, 1.4, 6), wood, qx, 0.7, qz);
      }
    }
    // samovar on a stand by the door
    const brass = std({ color: "#d8a83a", metalness: 0.6, roughness: 0.35 });
    const sxp = sx * (R + Wk - 1.5), sz = tz0 + 1.5;
    put(scene, new THREE.BoxGeometry(1.8, 2.4, 1.8), wood, sxp, 1.2, sz);
    put(scene, new THREE.CylinderGeometry(0.6, 0.75, 1.6, 14), brass, sxp, 3.2, sz);
    put(scene, new THREE.SphereGeometry(0.4, 12, 8), brass, sxp, 4.2, sz);
  }
  // ---- wedding: string lights and bunting across the street, a dance floor
  const fx: { update: (f: number) => void }[] = [];
  if (p.wedding) {
    const wd = p.wedding, flagCols = ["#c8302a", "#f2c21c", "#2f9a4a", "#f4f4f0", "#3a6ab8", "#e86a9a"];
    const bulbs: THREE.MeshStandardMaterial[] = [];
    for (let z = wd.z0; z > wd.z1; z -= 7) {
      // a sagging line from one pavement to the other
      for (let k = 0; k <= 18; k++) {
        const u = k / 18, x = -(R + Wk - 1) + u * 2 * (R + Wk - 1), y = 11 - Math.sin(u * Math.PI) * 2.2;
        if (k % 2 === 0) {
          const m = std({ color: "#fff2c0", emissive: "#ffd870", emissiveIntensity: 1.2 }); bulbs.push(m);
          put(scene, new THREE.SphereGeometry(0.22, 8, 6), m, x, y - 0.25, z, { cast: false });
        } else {
          const tri = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-0.6, 0, 0), new THREE.Vector3(0.6, 0, 0), new THREE.Vector3(0, -1.1, 0)]);
          tri.computeVertexNormals();
          put(scene, tri, std({ color: flagCols[(k + Math.round(z)) % flagCols.length], side: THREE.DoubleSide }), x, y, z + 0.5, { cast: false });
        }
      }
    }
    if (wd.floor !== false) {
      const floor = tex(256, 256, (g) => { for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = (x + y) % 2 ? "#f2e6c8" : "#c8a060"; g.fillRect(x * 32, y * 32, 32, 32); } }, [3, 3]);
      put(scene, new THREE.BoxGeometry(2 * R - 1, 0.12, (wd.z0 - wd.z1) * 0.7), std({ map: floor, roughness: 0.5 }), 0, 0.06, (wd.z0 + wd.z1) / 2, { cast: false });
    }
    fx.push({ update: (f: number) => bulbs.forEach((m, i) => (m.emissiveIntensity = 1.0 + 0.4 * Math.sin(f * 0.25 + i * 1.7))) });
  }
  return fx;
};

/** where the shops of a street are (for placing actors): centre z of each shop front */
export const shopLayout = (p: KurdTownParams) => {
  const r = makeRng(p.seed), out: { side: string; sign: string; z: number; w: number }[] = [];
  for (const side of p.sides) {
    let z = 40, i = 0;
    while (z > -p.length) {
      const w = 14 + Math.floor(r() * 3) * 3; r();
      const shop = p.shops.find((s) => s.side === side && s.index === i);
      if (!shop) r();
      if (shop) out.push({ side, sign: shop.sign, z: z - w / 2, w });
      z -= w; i++;
    }
  }
  return out;
};
