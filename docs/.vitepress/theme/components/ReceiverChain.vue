<script setup lang="ts">
// A pattern p on Z_n, its orthogonal projection onto a harmonic subspace S_H
// (argmin over S_H), then the projection onto the set of binary vectors with k
// ones (argmin over B_{n,k}: the k largest samples).
import { computed, ref } from 'vue'

const props = withDefaults(defineProps<{ init?: string; harmonics?: number[] }>(), {
  init: 'x..x..x...x.x...', harmonics: () => [5],
})
const parse = (s: string) => [...s].map((c) => (c === 'x' ? 1 : 0))
const p = ref<number[]>(parse(props.init))
const n = computed(() => p.value.length)
const H = ref<number[]>([...props.harmonics])
const k = computed(() => p.value.reduce((a, b) => a + b, 0))
const mean = computed(() => k.value / n.value)

// orthogonal projection of the centred pattern onto span{cos, sin} of each m in H
// (the Fourier basis is orthogonal, so P_H x = sum of the per-harmonic projections)
function coef(m: number) {
  let re = 0, im = 0
  p.value.forEach((b, t) => { re += (b - mean.value) * Math.cos((2 * Math.PI * m * t) / n.value); im += (b - mean.value) * Math.sin((2 * Math.PI * m * t) / n.value) })
  return { re, im }
}
function proj(x: number) {
  let s = 0
  for (const m of H.value) {
    const { re, im } = coef(m)
    const w = 2 * m === n.value ? 1 : 2
    s += (w / n.value) * (re * Math.cos((2 * Math.PI * m * x) / n.value) + im * Math.sin((2 * Math.PI * m * x) / n.value))
  }
  return s
}
const s = computed(() => Array.from({ length: n.value }, (_, t) => proj(t)))
const decided = computed(() => {
  const idx = s.value.map((_, i) => i).sort((a, b) => s.value[b] - s.value[a] || a - b)
  const out = new Array(n.value).fill(0)
  idx.slice(0, k.value).forEach((i) => (out[i] = 1))
  return out
})
const exact = computed(() => decided.value.every((b, t) => b === p.value[t]))
const centred = computed(() => p.value.map((b) => b - mean.value))
const eTot = computed(() => centred.value.reduce((a, x) => a + x * x, 0))
const eIn = computed(() => s.value.reduce((a, x) => a + x * x, 0))
const toggleH = (m: number) => (H.value = H.value.includes(m) ? H.value.filter((x) => x !== m) : [...H.value, m].sort((a, b) => a - b))
const toggleT = (t: number) => (p.value = p.value.map((b, i) => (i === t ? 1 - b : b)))

const PRESETS: [string, string][] = [
  ['x..x..x...x..x..', 'K = 5, maximally even'], ['x..x..x...x.x...', 'K = 5, one step off'],
  ['x.......x.......', 'K = 2'], ['....x.......x...', 'K = 2, shifted by 4'],
  ['x......x..x.....', 'K = 3'], ['xxxxx...........', 'K = 5, cluster'],
]

// drawing
const W = 620, Hh = 220, X0 = 26, PAD = 16
const sx = (x: number) => X0 + (x / n.value) * (W - 2 * X0) + (W - 2 * X0) / n.value / 2
const amp = computed(() => Math.max(1 - mean.value, mean.value, ...s.value.map(Math.abs), 0.3))
const sy = (v: number) => Hh / 2 - (v / amp.value) * (Hh / 2 - PAD)
const curve = computed(() => {
  let d = ''
  for (let i = 0; i <= 400; i++) {
    const x = (i / 400) * n.value - 0.5
    d += `${i ? 'L' : 'M'}${sx(x).toFixed(1)},${sy(proj(x)).toFixed(1)}`
  }
  return d
})
const thr = computed(() => {
  const v = [...s.value].sort((a, b) => b - a)
  return k.value > 0 && k.value < n.value ? (v[k.value - 1] + v[k.value]) / 2 : NaN
})
const cw = computed(() => (W - 2 * X0) / n.value)
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <span>x[n]:</span>
      <button v-for="[str, nm] in PRESETS" :key="str" @click="p = parse(str)">{{ nm }}</button>
    </div>
    <div class="controls">
      <span>subspace S<sub>𝒦</sub>, frequencies <i>k</i> ∈ 𝒦 =</span>
      <label v-for="m in n / 2" :key="m" style="gap:2px"><input type="checkbox" :checked="H.includes(m)" @change="toggleH(m)" />{{ m }}</label>
    </div>
    <svg :viewBox="`0 0 ${W} ${Hh + 70}`" :width="W" :height="Hh + 70">
      <line :x1="X0" :y1="Hh / 2" :x2="W - X0" :y2="Hh / 2" stroke="var(--lg-grid)" stroke-width="0.6" />
      <!-- centred pattern (I - P_1) p -->
      <g v-for="(x, t) in centred" :key="'c' + t">
        <rect :x="sx(t) - cw * 0.3" :width="cw * 0.6" :y="x >= 0 ? sy(x) : Hh / 2" :height="Math.abs(sy(x) - Hh / 2)"
          fill="var(--vp-c-text-3)" fill-opacity="0.25" style="cursor:pointer" @click="toggleT(t)" />
      </g>
      <!-- P_H of it, continuous -->
      <path :d="curve" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
      <circle v-for="(v, t) in s" :key="'s' + t" :cx="sx(t)" :cy="sy(v)" r="4" :fill="decided[t] ? 'var(--lg-onset)' : 'var(--vp-c-bg)'" stroke="var(--lg-latent)" />
      <line v-if="!isNaN(thr)" :x1="X0" :y1="sy(thr)" :x2="W - X0" :y2="sy(thr)" stroke="var(--lg-onset)" stroke-dasharray="6 4" />
      <!-- p and the decision -->
      <text :x="X0 - 4" :y="Hh + 22" font-size="11" text-anchor="end" fill="var(--vp-c-text-2)">x</text>
      <text :x="X0 - 4" :y="Hh + 50" font-size="11" text-anchor="end" fill="var(--vp-c-text-2)">x̂</text>
      <g v-for="t in n" :key="'r' + t">
        <rect :x="sx(t - 1) - cw / 2 + 2" :y="Hh + 10" :width="cw - 4" height="16" rx="3" style="cursor:pointer" @click="toggleT(t - 1)"
          :fill="p[t - 1] ? 'var(--vp-c-text-2)' : 'var(--vp-c-bg)'" stroke="var(--vp-c-divider)" />
        <rect :x="sx(t - 1) - cw / 2 + 2" :y="Hh + 38" :width="cw - 4" height="16" rx="3"
          :fill="decided[t - 1] ? (p[t - 1] ? 'var(--lg-onset)' : 'var(--lg-latent)') : 'var(--vp-c-bg)'" stroke="var(--vp-c-divider)" />
      </g>
    </svg>
    <div class="readout">
      <div>‖(I−P₁)x‖² = {{ eTot.toFixed(3) }}  =  ‖P<sub>𝒦</sub>x‖² {{ eIn.toFixed(3) }}  +  ‖ε‖² = ‖(I−P<sub>𝒦</sub>)(I−P₁)x‖² {{ (eTot - eIn).toFixed(3) }}   ({{ (100 * eIn / Math.max(eTot, 1e-9)).toFixed(1) }} % captured)</div>
      <div>x̂ = argmin over 𝓑<sub>N,K</sub> (N = {{ n }}, K = {{ k }}) of ‖P<sub>𝒦</sub>x − b‖ :  {{ exact ? 'x̂ = x (exact recovery)' : 'x̂ ≠ x (' + decided.reduce((a, b, t) => a + (b !== p[t] ? 1 : 0), 0) / 2 + ' hit(s) misplaced)' }}</div>
    </div>
    <div class="caption">Grey bars: the centred data (I − P₁)x, x = x[n] (click to edit). Orange: its orthogonal projection onto the
      subspace S<sub>𝒦</sub> spanned by the DFT frequencies k ∈ 𝒦, drawn as a continuous curve and sampled on the grid (dots). Dashed line: the decision
      threshold; the second row x̂ is the projection of the samples onto 𝓑<sub>N,K</sub>, the binary vectors with K ones, i.e. the samples
      above a threshold set to keep K events (blue: correct, orange: wrong).</div>
  </div>
</template>
