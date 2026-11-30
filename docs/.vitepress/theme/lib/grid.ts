// TypeScript port of the core of the Python library `latentgrid` (grid.py, pattern.py).
// Kept deliberately small: what the interactive widgets need.

export const mod = (x: number, n: number) => ((x % n) + n) % n
export const wrap = (x: number, n: number) => mod(x + n / 2, n) - n / 2

export type Rule = 'round' | 'floor' | 'ceil'
export const quantize = (x: number, rule: Rule = 'round') =>
  rule === 'round' ? Math.floor(x + 0.5) : rule === 'floor' ? Math.floor(x) : Math.ceil(x)

export function evenLatent(k: number, n: number, phase = 0): number[] {
  return Array.from({ length: k }, (_, j) => phase + (j * n) / k)
}

export interface Projection {
  n: number
  latent: number[]
  grid: number[]
  residual: number[]
  pattern: number[]
}

export function project(latent: number[], n: number, rule: Rule = 'round'): Projection {
  const x = latent.map((v) => mod(v, n))
  const grid = x.map((v) => mod(quantize(v, rule), n))
  const residual = x.map((v, i) => wrap(v - grid[i], n))
  const pattern = new Array(n).fill(0)
  grid.forEach((g) => (pattern[g] = 1))
  return { n, latent: x, grid, residual, pattern }
}

export function bjorklund(k: number, n: number): number[] {
  if (k <= 0) return new Array(n).fill(0)
  let groups: number[][] = Array.from({ length: k }, () => [1])
  let rests: number[][] = Array.from({ length: n - k }, () => [0])
  while (rests.length > 1) {
    const m = Math.min(groups.length, rests.length)
    const paired = groups.slice(0, m).map((g, i) => g.concat(rests[i]))
    const left = groups.length > m ? groups.slice(m) : rests.slice(m)
    groups = paired
    rests = left
  }
  return groups.concat(rests).flat()
}

export const onsets = (p: number[]) => p.flatMap((b, i) => (b ? [i] : []))
export const toString = (p: number[]) => p.map((b) => (b ? 'x' : '.')).join('')
export const rotate = (p: number[], r: number) => p.map((_, i) => p[mod(i - r, p.length)])

export function intervals(p: number[]): number[] {
  const o = onsets(p)
  return o.map((t, i) => (i + 1 < o.length ? o[i + 1] : o[0] + p.length) - t)
}

/** Magnitudes |F(k)| of the DFT, k = 0..n-1. */
export function dftMag(p: number[]): number[] {
  const n = p.length
  return Array.from({ length: n }, (_, k) => {
    let re = 0, im = 0
    p.forEach((b, t) => {
      if (b) {
        re += Math.cos((2 * Math.PI * k * t) / n)
        im -= Math.sin((2 * Math.PI * k * t) / n)
      }
    })
    return Math.hypot(re, im)
  })
}

export function evenness(p: number[]): number {
  const n = p.length
  const k = p.reduce((a, b) => a + b, 0)
  if (k === 0 || k === n) return 1
  return dftMag(p)[k] / dftMag(project(evenLatent(k, n), n).pattern)[k]
}

export const PC_NAMES = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']

/** Name a 12-step pattern when it is a known scale or mode, else ''. */
const NAMED: Record<string, number[]> = {
  ionian: [0, 2, 4, 5, 7, 9, 11],
  dorian: [0, 2, 3, 5, 7, 9, 10],
  phrygian: [0, 1, 3, 5, 7, 8, 10],
  lydian: [0, 2, 4, 6, 7, 9, 11],
  mixolydian: [0, 2, 4, 5, 7, 9, 10],
  aeolian: [0, 2, 3, 5, 7, 8, 10],
  locrian: [0, 1, 3, 5, 6, 8, 10],
  'major pentatonic': [0, 2, 4, 7, 9],
  'minor pentatonic': [0, 3, 5, 7, 10],
  'whole tone': [0, 2, 4, 6, 8, 10],
  octatonic: [0, 1, 3, 4, 6, 7, 9, 10],
  'diminished seventh': [0, 3, 6, 9],
  augmented: [0, 4, 8],
  'major triad': [0, 4, 7],
  'minor triad': [0, 3, 7],
}

export function nameScale(p: number[]): string {
  if (p.length !== 12) return ''
  const o = onsets(p)
  const names: string[] = []
  for (const root of o) {
    const rel = o.map((t) => mod(t - root, 12)).sort((a, b) => a - b).join(',')
    for (const [name, ivs] of Object.entries(NAMED)) {
      if (ivs.join(',') === rel) names.push(`${PC_NAMES[root]} ${name}`)
    }
  }
  return names.join(' · ')
}

// ---------------------------------------------------------------- audio
let ctx: AudioContext | null = null
// Cost of two periodic sounds of frequencies f and ratio·f, H components of amplitude 1/k each
// (Plomp–Levelt kernel, Sethares' fit; same as latentgrid.sound.sound_cost).
export function soundCost(ratio: number, f = 220, H = 6): number {
  let c = 0
  for (let k = 1; k <= H; k++) for (let l = 1; l <= H; l++) {
    const f1 = k * f, f2 = l * ratio * f
    const x = (0.24 / (0.021 * Math.min(f1, f2) + 19)) * Math.abs(f2 - f1)
    c += (Math.exp(-3.5 * x) - Math.exp(-5.75 * x)) / (k * l)
  }
  return c
}

export function audio(): AudioContext {
  if (!ctx) ctx = new AudioContext()
  if (ctx.state === 'suspended') ctx.resume()
  return ctx
}

export function click(time: number, freq = 1000, gain = 0.3, dur = 0.05) {
  const a = audio()
  const o = a.createOscillator()
  const g = a.createGain()
  o.frequency.value = freq
  g.gain.setValueAtTime(gain, time)
  g.gain.exponentialRampToValueAtTime(0.001, time + dur)
  o.connect(g).connect(a.destination)
  o.start(time)
  o.stop(time + dur + 0.01)
}

// Shared effects: a wide reverb (noise impulse response) and a feedback delay of one beat.
let fx: { rev: GainNode; del: GainNode; delay: DelayNode } | null = null
function effects() {
  const a = audio()
  if (fx) return fx
  const len = Math.floor(a.sampleRate * 2.2)
  const ir = a.createBuffer(2, len, a.sampleRate)
  for (let c = 0; c < 2; c++) {
    const d = ir.getChannelData(c)
    for (let n = 0; n < len; n++) d[n] = (Math.random() * 2 - 1) * Math.pow(1 - n / len, 3)
  }
  const conv = a.createConvolver(); conv.buffer = ir
  const rev = a.createGain(); rev.gain.value = 0.22
  rev.connect(conv).connect(a.destination)
  const delay = a.createDelay(2), fb = a.createGain(), del = a.createGain(), wet = a.createGain()
  fb.gain.value = 0.35; del.gain.value = 0; wet.gain.value = 0.3
  del.connect(delay); delay.connect(fb).connect(delay); delay.connect(wet).connect(a.destination); delay.connect(rev)
  fx = { rev, del, delay }
  return fx
}

// Subtractive "pluck": two square waves (the second one octave up) and a triangle one octave
// down, through a resonant low-pass whose cutoff falls in 250 ms; gate envelope (10 ms attack,
// full sustain, 15 ms release). `beat` > 0 adds a delay of one beat (seconds).
export function pluck(time: number, midi: number, dur = 0.35, gain = 0.15, beat = 0) {
  const a = audio(), e = effects()
  const f = 440 * Math.pow(2, (midi - 69) / 12)
  const lp = a.createBiquadFilter(), g = a.createGain()
  lp.type = 'lowpass'; lp.Q.value = 7
  const base = Math.max(320, 1.5 * f) // cutoff at rest (about 40 % of the range)
  lp.frequency.setValueAtTime(Math.min(12000, base * 12), time)
  lp.frequency.exponentialRampToValueAtTime(base, time + 0.25)
  for (const [type, ratio, level] of [['square', 1, 0.5], ['square', 2, 0.3], ['triangle', 0.5, 0.6]] as const) {
    const o = a.createOscillator(), og = a.createGain()
    o.type = type; o.frequency.value = f * ratio; og.gain.value = level
    o.connect(og).connect(lp)
    o.start(time); o.stop(time + dur + 0.05)
  }
  g.gain.setValueAtTime(0, time)
  g.gain.linearRampToValueAtTime(gain, time + 0.01)
  g.gain.setValueAtTime(gain, time + dur)
  g.gain.linearRampToValueAtTime(0, time + dur + 0.015)
  lp.connect(g); g.connect(a.destination); g.connect(e.rev)
  if (beat > 0) {
    e.delay.delayTime.setValueAtTime(beat, time)
    const send = a.createGain(); send.gain.value = 1
    g.connect(send).connect(e.delay)
  }
}

// Pitched notes of the site use the pluck.
export function tone(time: number, midi: number, dur = 0.35, gain = 0.15) {
  pluck(time, midi, dur, gain * 0.7)
}
