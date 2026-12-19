// Renders chosen frames of a project in one browser session (much faster than one `remotion still` per frame).
//   npx tsx scripts/stills.ts <props.json> <out dir> <frame,frame,...|mid> [--scale 0.5]
// "mid" = the middle frame of every shot in a final.json / storyboard file. BROWSER env var = a Chrome executable.
import fs from "node:fs";
import path from "node:path";
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition, openBrowser } from "@remotion/renderer";

const [propsPath, outDir, which, ...rest] = process.argv.slice(2);
const scale = rest.includes("--scale") ? Number(rest[rest.indexOf("--scale") + 1]) : 1;
const comp = rest.includes("--comp") ? rest[rest.indexOf("--comp") + 1] : "Final";
const props = JSON.parse(fs.readFileSync(propsPath, "utf8"));
let frames: number[];
if (which === "mid") {
  let n = 0; frames = [];
  for (const s of props.shots.shots) { frames.push(n + Math.floor(s.frames * (props.__at ?? 0.6))); n += s.frames; }
} else if (which.startsWith("at:")) {
  const u = Number(which.slice(3)); let n = 0; frames = [];
  for (const s of props.shots.shots) { frames.push(n + Math.min(s.frames - 1, Math.floor(s.frames * u))); n += s.frames; }
} else frames = which.split(",").map(Number);
fs.mkdirSync(outDir, { recursive: true });
(async () => {
  const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), publicDir: path.resolve("public") });
  const browserExecutable = process.env.BROWSER ?? null;
  const browser = await openBrowser("chrome", { browserExecutable, chromiumOptions: { gl: "angle" } });
  const composition = await selectComposition({ serveUrl, id: comp, inputProps: props, puppeteerInstance: browser, browserExecutable, chromiumOptions: { gl: "angle" } });
  let k = 0;
  for (const f of frames) {
    const out = path.join(outDir, `f${String(k++).padStart(3, "0")}_${f}.jpeg`);
    await renderStill({ composition, serveUrl, output: out, frame: f, inputProps: props, imageFormat: "jpeg", jpegQuality: 88, scale, puppeteerInstance: browser, browserExecutable, chromiumOptions: { gl: "angle" }, timeoutInMilliseconds: 180000 });
    process.stdout.write(".");
  }
  await browser.close({ silent: true });
  console.log(`\n${frames.length} stills -> ${outDir}`);
})();
