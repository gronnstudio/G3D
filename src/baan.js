// Het camerapad van de rit, gelijk aan RIT en rit() in blender/wereld.py. Zo weet een live 3D-voorwerp waar de camera bij elk beeld staat.
const K = [[0, .6, 1.4, 17, .6, 2, 0, 27], [32, -1.5, -9, 9, .5, 2.5, 0, 26], [56, -2, -9.3, 3.6, .2, 2.4, .3, 27], [76, -2.2, -7.4, 1.5, .1, 2.2, .45, 28], [98, -2.5, -4.6, 1.32, -3.6, 1.6, .6, 31], [116, -2.35, -2.3, 1.18, -5.2, 1.1, .62, 34], [136, -2.05, -2, 1, -1.2, 3.2, .3, 32], [156, -1.5, -1.3, .75, 2.2, 3, 0, 32], [172, -1.62, .9, 1.15, 2.8, 4.3, .1, 30], [188, -1.45, 3.3, 1.35, 4, 4.9, .25, 30], [202, -.4, 3, 1.45, 2.6, 7.6, .75, 30], [214, 1, 2, 1.5, 1.2, 8.4, 1.05, 31], [228, .6, -2.4, 4.2, 1, 4.8, .5, 28], [240, .2, -7.6, 7.2, .9, 3.4, .1, 26]]
const N = K.length, h = i => K[i + 1][0] - K[i][0], d = (i, k) => (K[i + 1][k] - K[i][k]) / h(i)
const helling = K.map((_, i) => Array.from({ length: 8 }, (_, k) => { if (!k || !i || i === N - 1) return 0; const a = d(i - 1, k), b = d(i, k), w1 = 2 * h(i) + h(i - 1), w2 = h(i) + 2 * h(i - 1); return a * b > 0 ? (w1 + w2) / (w1 / a + w2 / b) : 0 }))
/** @returns {number[]} [x, y, z, kijkpunt x, y, z, lens in mm bij 36 mm beeldbreedte]; z is omhoog */
export function baan (f) {
  let i = 0; while (i < N - 2 && K[i + 1][0] <= f) i++
  const s = h(i), t = Math.min(1, Math.max(0, (f - K[i][0]) / s)), t2 = t * t, t3 = t2 * t
  return [1, 2, 3, 4, 5, 6, 7].map(k => K[i][k] * (2 * t3 - 3 * t2 + 1) + helling[i][k] * s * (t3 - 2 * t2 + t) + K[i + 1][k] * (3 * t2 - 2 * t3) + helling[i + 1][k] * s * (t3 - t2))
}
