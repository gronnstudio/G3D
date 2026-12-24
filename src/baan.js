// Het camerapad van de rit, gelijk aan RIT en rit() in blender/wereld.py. Zo weet een live 3D-voorwerp waar de camera bij elk beeld staat.
const K = [[0, 1.2, 2.2, 25, 1.2, 3, 0, 27], [32, -2.6, -13.6, 10.5, 1.8, 4.6, .2, 26], [56, -3.3, -12.6, 3.8, 1.2, 4.8, .6, 27], [76, -3.4, -9.6, 1.65, 1, 6, .85, 28], [98, -3.3, -5.4, 1.5, -6.2, .2, .7, 31], [116, -3, -2.6, 1.4, -6.8, 1.4, .7, 34], [136, -2.75, -.4, 1.4, -.2, 7, .6, 32], [156, -2.45, 3.2, 1.35, 3.4, 9, .35, 30], [172, -2.2, 6.4, 1.5, 1.7, 10.8, .7, 29], [188, .5, 8, 1.62, 1.9, 11.2, .95, 28], [200, 4, 8.15, 1.75, 7.4, 9.5, .8, 29], [208, 6.45, 7.6, 2, 7.3, 9.3, .95, 30], [214, 7.3, 7.72, 2.12, 7.42, 9.32, .95, 30], [228, 3, -1, 4.6, 3.4, 8.2, .5, 28], [240, -1, -10.8, 8.2, 2.4, 6, .1, 26]]
const N = K.length, h = i => K[i + 1][0] - K[i][0], d = (i, k) => (K[i + 1][k] - K[i][k]) / h(i)
const helling = K.map((_, i) => Array.from({ length: 8 }, (_, k) => { if (!k || !i || i === N - 1) return 0; const a = d(i - 1, k), b = d(i, k), w1 = 2 * h(i) + h(i - 1), w2 = h(i) + 2 * h(i - 1); return a * b > 0 ? (w1 + w2) / (w1 / a + w2 / b) : 0 }))
/** @returns {number[]} [x, y, z, kijkpunt x, y, z, lens in mm bij 36 mm beeldbreedte]; z is omhoog */
export function baan (f) {
  let i = 0; while (i < N - 2 && K[i + 1][0] <= f) i++
  const s = h(i), t = Math.min(1, Math.max(0, (f - K[i][0]) / s)), t2 = t * t, t3 = t2 * t
  return [1, 2, 3, 4, 5, 6, 7].map(k => K[i][k] * (2 * t3 - 3 * t2 + 1) + helling[i][k] * s * (t3 - 2 * t2 + t) + K[i + 1][k] * (3 * t2 - 2 * t3) + helling[i + 1][k] * s * (t3 - t2))
}
