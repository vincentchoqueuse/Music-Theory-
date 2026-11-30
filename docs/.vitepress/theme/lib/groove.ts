// TypeScript port of latentgrid.groove / latentgrid.spectral (what the GrooveLatent widget needs).

export interface Osc { m: number; phi: number }

export const oscValues = (o: Osc, n: number) =>
  Array.from({ length: n }, (_, t) => Math.cos((2 * Math.PI * o.m * t) / n - o.phi))

export function latent(bank: Osc[], gains: number[], n: number): number[] {
  const s = new Array(n).fill(0)
  bank.forEach((o, j) => {
    const g = gains[j] ?? 0
    if (g) oscValues(o, n).forEach((v, t) => (s[t] += g * v))
  })
  return s
}

/** Indicator of the k largest samples (stable order on ties, as in Python). */
export function topK(s: number[], k: number): number[] {
  const idx = s.map((_, i) => i).sort((a, b) => s[b] - s[a] || a - b)
  const out = new Array(s.length).fill(0)
  idx.slice(0, k).forEach((i) => (out[i] = 1))
  return out
}

export const parse = (str: string) => [...str].map((c) => (c === 'x' ? 1 : 0))

function dft(p: number[], m: number): [number, number] {
  const n = p.length
  let re = 0, im = 0
  p.forEach((b, t) => {
    re += b * Math.cos((2 * Math.PI * m * t) / n)
    im -= b * Math.sin((2 * Math.PI * m * t) / n)
  })
  return [re, im]
}

/** Contribution of each harmonic m = 1..n/2 to the centred inner product <a~, b~>. */
export function crossSpectrum(a: number[], b: number[]): number[] {
  const n = a.length
  return Array.from({ length: Math.floor(n / 2) }, (_, i) => {
    const m = i + 1
    const [ar, ai] = dft(a, m), [br, bi] = dft(b, m)
    const w = 2 * m === n ? 1 : 2
    return (w * (ar * br + ai * bi)) / n
  })
}

export function correlation(a: number[], b: number[]): number {
  const n = a.length
  const ma = a.reduce((x, y) => x + y, 0) / n, mb = b.reduce((x, y) => x + y, 0) / n
  let num = 0, da = 0, db = 0
  for (let t = 0; t < n; t++) {
    num += (a[t] - ma) * (b[t] - mb)
    da += (a[t] - ma) ** 2
    db += (b[t] - mb) ** 2
  }
  return da && db ? num / Math.sqrt(da * db) : 0
}

/** Correlation two disjoint voices with these densities would have (the minimum). */
export function disjointBound(ka: number, kb: number, n: number): number {
  if (ka + kb > n || !ka || !kb || ka === n || kb === n) return NaN
  return (-ka * kb) / n / Math.sqrt(ka * (1 - ka / n) * kb * (1 - kb / n))
}
