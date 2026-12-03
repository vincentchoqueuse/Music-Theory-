// Oscillators that listen (chapter 6). TypeScript port of latentgrid.oscillators (drive, play,
// holds_pattern, fewest_oscillators): keep the two in sync.
//   z_k[n] = rho e^{j 2 pi k / N} z_k[n-1] + x[n]                 one damped rotation per frequency k
//   u[n]   = gain * sum_k w_k Re(e^{j 2 pi k / N} z_k[n-1])       what the bank expects at step n
//   x[n]   = 1 if u[n] >= 1/2                                     the gate, once the machine plays alone

export const halfLife = (n: number, bars = 2) => Math.pow(0.5, 1 / (bars * n))

export const RHYTHMS: [string, string][] = [
  ['four on the floor', 'x...x...x...x...'],
  ['eighth notes', 'x.x.x.x.x.x.x.x.'],
  ['backbeat', '....x.......x...'],
  ['bossa nova', 'x..x..x...x..x..'],
  ['rumba clave', 'x..x...x..x.x...'],
  ['son clave', 'x..x..x...x.x...'],
  ['soukous', 'x..x..x...xx....'],
]
export const parse = (s: string) => [...s].map((c) => (c === 'x' ? 1 : 0))

export interface Trace {
  x: number[] // events, step by step
  u: number[] // drive at each step, computed before the event of the step
  re: number[][] // state of each oscillator after the step
  im: number[][]
}

export function simulate(pattern: number[], ks: number[], heard: number, alone: number, rho?: number, level = 0.5): Trace {
  const n = pattern.length
  const r = rho ?? halfLife(n)
  const gain = (1 - Math.pow(r, n)) / (n * Math.pow(r, n - 1))
  const c = ks.map((k) => Math.cos((2 * Math.PI * k) / n))
  const s = ks.map((k) => Math.sin((2 * Math.PI * k) / n))
  const w = ks.map((k) => (k === 0 || 2 * k === n ? 1 : 2))
  let re = ks.map(() => 0), im = ks.map(() => 0)
  const out: Trace = { x: [], u: [], re: [], im: [] }
  for (let t = 0; t < (heard + alone) * n; t++) {
    // turn every state once: this is the forecast (real part) and the next state before the kick
    const tr = re.map((v, q) => c[q] * v - s[q] * im[q])
    const ti = re.map((v, q) => s[q] * v + c[q] * im[q])
    const u = gain * tr.reduce((a, v, q) => a + w[q] * v, 0)
    const x = t < heard * n ? pattern[t % n] : u >= level - 1e-9 ? 1 : 0
    re = tr.map((v) => r * v + x)
    im = ti.map((v) => r * v)
    out.x.push(x); out.u.push(u); out.re.push(re); out.im.push(im)
  }
  return out
}

export function holds(pattern: number[], ks: number[], rho?: number): boolean {
  const n = pattern.length
  const x = simulate(pattern, ks, 4, 8, rho).x.slice(-n)
  return x.every((v, q) => v === pattern[q])
}

// smallest set of frequencies with which the machine holds the pattern (ties: the lowest frequencies)
export function fewest(pattern: number[], rho?: number): number[] | null {
  const n = pattern.length, all = Array.from({ length: n / 2 + 1 }, (_, k) => k)
  for (let m = 1; m <= all.length; m++) {
    const pick = (start: number, set: number[]): number[] | null => {
      if (set.length === m) return holds(pattern, set, rho) ? set : null
      for (let k = start; k < all.length; k++) {
        const got = pick(k + 1, [...set, k])
        if (got) return got
      }
      return null
    }
    const got = pick(0, [])
    if (got) return got
  }
  return null
}
