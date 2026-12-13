// A-STAGEB-MAT-01 Revision 1: CPU twin of Favela/TriplanarLit's FavelaPeelField (same hash, value noise, FBM octaves, domain warp, zone term).
// Monte-Carlo over 400k deterministic world points in the 60 x 60 m district (0..20 m high) -> coverage P(field > threshold) per theme.
//   node verification/A-STAGEB-MAT-01/scripts/peel_coverage_calibration.js [out.json]
const fs = require("fs");
const frac = x => x - Math.floor(x);
function hash(p) { let x = frac(p[0] * 0.1031), y = frac(p[1] * 0.1031), z = frac(p[2] * 0.1031); const d = x * (z + 31.32) + y * (y + 31.32) + z * (x + 31.32); x += d; y += d; z += d; return frac((x + y) * z); }
function vn(p) {
  const i = p.map(Math.floor), f = p.map((v, k) => { const t = v - i[k]; return t * t * (3 - 2 * t); });
  const h = (a, b, c) => hash([i[0] + a, i[1] + b, i[2] + c]), l = (a, b, t) => a + (b - a) * t;
  return l(l(l(h(0, 0, 0), h(1, 0, 0), f[0]), l(h(0, 1, 0), h(1, 1, 0), f[0]), f[1]), l(l(h(0, 0, 1), h(1, 0, 1), f[0]), l(h(0, 1, 1), h(1, 1, 1), f[0]), f[1]), f[2]);
}
const add = (p, s) => p.map(v => v + s), mul = (p, s) => p.map(v => v * s);
const fbm = x => (0.5 * vn(x) + 0.25 * vn(add(mul(x, 2.03), 5.1)) + 0.125 * vn(add(mul(x, 4.01), 11.7)) + 0.0625 * vn(add(mul(x, 8.07), 23.3))) / 0.9375;
function peel(pos, scale) {
  let x = mul(pos, scale);
  const w = [vn(add(mul(x, 0.5), 40.2)) - 0.5, vn(add(mul(x, 0.5), 71.9)) - 0.5, vn(add(mul(x, 0.5), 13.4)) - 0.5];
  x = x.map((v, k) => v + w[k] * 1.2);
  return fbm(x) + (vn(add(mul(pos, 0.07), 91.7)) - 0.5) * 0.18;
}
const N = 400000, scale = 0.8, mortar = 0.03, vals = []; let s = 1; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
for (let i = 0; i < N; i++) vals.push(peel([-60 * rnd(), 20 * rnd(), -60 * rnd()], scale));
vals.sort((a, b) => a - b);
const cov = t => vals.filter(v => v > t).length / N;
const themes = { "Theme 1 - Lightly Worn": 0.752, "Theme 2 - Lived-In": 0.697, "Theme 3 - Aged / Neglected": 0.657 };
const out = { samples: N, peelScale: scale, mortarWidth: mortar, thresholdForCoverage: {}, themes: {} };
for (const c of [0.01, 0.02, 0.05, 0.08, 0.10, 0.12]) out.thresholdForCoverage[c] = +vals[Math.floor(N * (1 - c))].toFixed(4);
for (const [k, t] of Object.entries(themes)) out.themes[k] = { threshold: t, coveragePct: +(cov(t) * 100).toFixed(2), brickCorePct: +(cov(t + mortar) * 100).toFixed(2) };
const txt = JSON.stringify(out, null, 1); console.log(txt); if (process.argv[2]) fs.writeFileSync(process.argv[2], txt);
