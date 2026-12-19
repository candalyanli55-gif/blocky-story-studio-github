// Hair and hats: separate faceted low-poly meshes sitting on the head (head: radius 0.6, height 1.2, origin at the chin).
import * as THREE from "three";

export type HairStyle = "sidePart" | "bob" | "long" | "ponytail" | "tufts" | "bun" | "curly" | "spikyTop" | "bald" | "beanie" | "rainHat" | "pushi" | "headscarf" | "flatCap" | "buzz";

const cap = (r: number, h: number, seg = 9) => {
  // faceted dome covering the top of the head
  const g = new THREE.SphereGeometry(r, seg, 4, 0, Math.PI * 2, 0, Math.PI / 2);
  g.scale(1, h / r, 1);
  return g;
};
const add = (grp: THREE.Group, geo: THREE.BufferGeometry, mat: THREE.Material, p: [number, number, number], rot: [number, number, number] = [0, 0, 0], s: [number, number, number] = [1, 1, 1]) => {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(...p); m.rotation.set(...rot); m.scale.set(...s);
  m.castShadow = true;
  grp.add(m);
  return m;
};

/** checked pattern of a Kurdish puşî (or any patterned scarf) */
const scarfTexture = (a: string, b: string) => {
  const c = document.createElement("canvas"); c.width = c.height = 128;
  const g = c.getContext("2d")!; g.fillStyle = a; g.fillRect(0, 0, 128, 128);
  g.fillStyle = b;
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) if ((x + y) % 2 === 0) { g.beginPath(); g.moveTo(x * 16 + 8, y * 16 + 2); g.lineTo(x * 16 + 14, y * 16 + 8); g.lineTo(x * 16 + 8, y * 16 + 14); g.lineTo(x * 16 + 2, y * 16 + 8); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 1);
  return t;
};

export const buildHair = (style: HairStyle, color: string, color2?: string) => {
  const grp = new THREE.Group();
  if (style === "bald") return grp;
  const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.75, flatShading: true });
  const R = 0.66;
  const spike = new THREE.ConeGeometry(0.16, 0.42, 4);
  const box = new THREE.BoxGeometry(1, 1, 1);
  switch (style) {
    case "sidePart": { // H01: smooth swept cap sitting low on the forehead, lower on one side, short pointed sideburns
      const smooth = new THREE.MeshStandardMaterial({ color, roughness: 0.75 });
      // hairline: high over the forehead (tilted back), lower at the back; tilted sideways so one side sits lower
      const dome = new THREE.SphereGeometry(0.71, 16, 8, 0, Math.PI * 2, 0, Math.PI * 0.5);
      add(grp, dome, smooth, [0, 0.8, -0.05], [-0.3, 0, -0.14], [1, 0.86, 1.03]);
      add(grp, new THREE.SphereGeometry(0.3, 10, 6), smooth, [0.22, 1.0, 0.34], [0, 0, -0.3], [1.25, 0.5, 1]); // the swept fringe bulge
      for (const sx of [-1, 1]) add(grp, spike, smooth, [sx * 0.59, 0.72, 0.1], [Math.PI, 0, 0], [0.3, 0.6, 0.8]);
      break;
    }
    case "bob": // H02: shoulder-length straight bob with a straight fringe
      add(grp, cap(R, 0.4), mat, [0, 0.9, 0]);
      add(grp, box, mat, [0, 0.42, -0.34], [0, 0, 0], [1.34, 1.05, 0.66]);
      for (const sx of [-1, 1]) add(grp, box, mat, [sx * 0.6, 0.45, 0], [0, 0, 0], [0.16, 1.0, 0.9]);
      add(grp, box, mat, [0, 0.98, 0.52], [0, 0, 0], [1.1, 0.2, 0.16]);
      break;
    case "long": // H03: long layered hair, one thick lock in front of the shoulder
      add(grp, cap(R + 0.04, 0.48), mat, [0, 0.9, 0]);
      add(grp, box, mat, [0, 0.1, -0.4], [0.08, 0, 0], [1.4, 1.9, 0.6]);
      add(grp, box, mat, [0.62, 0.0, 0.2], [0, 0, 0.08], [0.34, 1.8, 0.4]);
      add(grp, box, mat, [-0.62, 0.45, 0.05], [0, 0, 0], [0.18, 1.0, 0.8]);
      add(grp, spike, mat, [0.2, 0.98, 0.5], [1.75, 0, 0.9], [1.1, 1.1, 0.6]);
      break;
    case "ponytail": // H04
      add(grp, cap(R + 0.02, 0.46), mat, [0, 0.9, 0]);
      add(grp, box, mat, [0, 0.65, -0.3], [0, 0, 0], [1.3, 0.6, 0.7]);
      add(grp, box, mat, [0.5, -0.1, -0.2], [0, 0, 0.12], [0.36, 1.7, 0.36]);
      break;
    case "tufts": // H05
      add(grp, cap(R, 0.36), mat, [0, 0.92, 0]);
      for (let i = 0; i < 6; i++) add(grp, spike, mat, [Math.cos(i * 1.05) * 0.36, 1.2, Math.sin(i * 1.05) * 0.36], [Math.sin(i) * 0.5, 0, Math.cos(i * 2) * 0.5], [0.8, 0.7, 0.8]);
      break;
    case "bun": // H06
      add(grp, cap(R, 0.4), mat, [0, 0.9, 0]);
      add(grp, new THREE.IcosahedronGeometry(0.26, 0), mat, [0, 1.42, -0.1]);
      break;
    case "curly": // H07
      for (let i = 0; i < 9; i++) add(grp, new THREE.IcosahedronGeometry(0.3, 0), mat, [Math.cos(i * 0.7) * 0.42 * (i < 8 ? 1 : 0), 0.95 + (i % 3) * 0.13, Math.sin(i * 0.7) * 0.42 * (i < 8 ? 1 : 0) - 0.05]);
      break;
    case "spikyTop": // H08
      add(grp, cap(R, 0.3), mat, [0, 0.92, 0]);
      for (let i = 0; i < 7; i++) add(grp, spike, mat, [Math.cos(i * 0.9) * 0.3, 1.32, Math.sin(i * 0.9) * 0.3], [0, i, 0], [0.9, 1.3, 0.9]);
      break;
    case "rainHat": // a domed hat with a wide brim, lower at the back
      mat.flatShading = false;
      add(grp, cap(R + 0.04, 0.6, 20), mat, [0, 0.8, 0]);
      add(grp, new THREE.CylinderGeometry(R + 0.42, R + 0.5, 0.09, 24), mat, [0, 0.82, -0.06], [-0.12, 0, 0]);
      break;
    case "pushi": { // Kurdish puşî: patterned scarf wound round the head, a knot and a short tail at the back
      const smat = new THREE.MeshStandardMaterial({ map: scarfTexture(color, color2 ?? "#f4f2ee"), roughness: 0.85 });
      add(grp, cap(R + 0.05, 0.62, 18), smat, [0, 0.8, 0]);
      add(grp, new THREE.TorusGeometry(R + 0.04, 0.13, 8, 22), smat, [0, 0.98, 0], [Math.PI / 2 - 0.12, 0, 0]);
      add(grp, new THREE.TorusGeometry(R + 0.02, 0.11, 8, 22), smat, [0, 1.15, -0.02], [Math.PI / 2 - 0.05, 0, 0]);
      add(grp, new THREE.IcosahedronGeometry(0.17, 0), smat, [0.3, 1.0, -0.56]);
      add(grp, new THREE.BoxGeometry(0.22, 0.6, 0.06), smat, [0.34, 0.66, -0.66], [0.25, 0, -0.2]);
      break;
    }
    case "headscarf": { // a scarf over the hair, framing the face and falling to the shoulders
      const smat = new THREE.MeshStandardMaterial({ color, roughness: 0.85 });
      add(grp, cap(R + 0.06, 0.66, 20), smat, [0, 0.76, 0]);
      add(grp, box, smat, [0, 0.4, -0.36], [0, 0, 0], [1.38, 0.95, 0.62]);
      for (const sx of [-1, 1]) add(grp, box, smat, [sx * 0.64, 0.5, 0.05], [0, 0, 0], [0.12, 0.85, 1.0]);
      add(grp, box, new THREE.MeshStandardMaterial({ color: color2 ?? "#f2d24a", roughness: 0.6 }), [0, 1.02, 0.47], [-0.35, 0, 0], [1.22, 0.1, 0.12]);
      break;
    }
    case "flatCap": { // short hair under a flat cap with a small peak
      const smat = new THREE.MeshStandardMaterial({ color: color2 ?? "#4a4038", roughness: 0.9 });
      add(grp, cap(R + 0.02, 0.3), mat, [0, 0.9, 0]);
      add(grp, new THREE.CylinderGeometry(R + 0.06, R + 0.1, 0.32, 20), smat, [0, 1.12, -0.04], [-0.12, 0, 0]);
      add(grp, new THREE.BoxGeometry(0.9, 0.06, 0.4), smat, [0, 1.06, 0.62], [0.18, 0, 0]);
      break;
    }
    case "buzz": { // very short dark hair, a thin cap with a straight hairline
      const smooth = new THREE.MeshStandardMaterial({ color, roughness: 0.8 });
      add(grp, new THREE.SphereGeometry(0.64, 18, 8, 0, Math.PI * 2, 0, Math.PI * 0.5), smooth, [0, 0.86, -0.02], [-0.22, 0, 0], [1, 0.7, 1]);
      break;
    }
    case "beanie": // H11
      mat.flatShading = false;
      add(grp, cap(R + 0.03, 0.62, 20), mat, [0, 0.78, 0]);
      add(grp, new THREE.CylinderGeometry(R + 0.06, R + 0.06, 0.2, 20), mat, [0, 0.82, 0]);
      break;
  }
  return grp;
};
