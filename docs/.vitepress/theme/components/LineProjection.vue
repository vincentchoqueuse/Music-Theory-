<script setup lang="ts">
// The straight line s[n] = (K/N) n + phi, its projection onto Z sample by sample
// (argmin over Z^(N+1): the staircase c[n] = floor(s[n] + 1/2)), the residuals ε[n],
// and the data x[n] = c[n] - c[n-1] (backward difference, N identified with 0).
// The line is drawn over R periods: after N steps it has climbed exactly K, an integer, so the
// residuals and the pattern repeat. This periodicity is what justifies the circle Z_N.
import { computed, ref } from 'vue'
import { audio, click } from '../lib/grid'

const props = withDefaults(defineProps<{ n?: number; k?: number; phi?: number; sound?: boolean }>(), { n: 16, k: 5, phi: 0, sound: false })
const n = ref(props.n)
const k = ref(props.k)
const phi = ref(props.phi)
const R = 3 // periods shown
const kk = computed(() => Math.min(k.value, n.value))
const T = computed(() => R * n.value)
const y = (t: number) => (kk.value * t) / n.value + phi.value
const c = computed(() => Array.from({ length: T.value + 1 }, (_, t) => Math.floor(y(t) + 0.5)))
// backward difference x[n] = c[n] - c[n-1], n = 1..N, with N identified with 0 on the circle
const p = computed(() => Array.from({ length: n.value }, (_, t) => (t === 0 ? c.value[n.value] - c.value[n.value - 1] : c.value[t] - c.value[t - 1])))
const res = computed(() => c.value.slice(0, n.value).map((ct, t) => y(t) - ct))
const rms = computed(() => Math.sqrt(res.value.reduce((a, r) => a + r * r, 0) / res.value.length))
const ioi = computed(() => {
  const on = p.value.flatMap((b, t) => (b ? [t] : []))
  return on.map((t, i) => (i + 1 < on.length ? on[i + 1] : on[0] + n.value) - t)
})

// geometry
const W = 640, H = 300, X0 = 44, X1 = 16, Y0 = 18, Y1 = 30
const yMax = computed(() => Math.ceil(R * kk.value + phi.value + 0.5))
const yMin = computed(() => Math.floor(phi.value - 0.5))
const sx = (t: number) => X0 + (t / T.value) * (W - X0 - X1)
const sy = (v: number) => Y0 + ((yMax.value - v) / Math.max(1, yMax.value - yMin.value)) * (H - Y0 - Y1)
const yStep = computed(() => Math.max(1, Math.ceil((yMax.value - yMin.value) / 14)))
const periods = Array.from({ length: R }, (_, r) => r)
const stairs = computed(() => {
  let d = `M${sx(0)},${sy(c.value[0])}`
  for (let t = 1; t <= T.value; t++) d += ` L${sx(t)},${sy(c.value[t - 1])} L${sx(t)},${sy(c.value[t])}`
  return d
})
const halfLines = computed(() => { const out = []; for (let z = yMin.value; z < yMax.value; z++) out.push(z + 0.5); return out })
const cw = computed(() => (W - X0 - X1) / T.value)
const toString = (q: number[]) => q.map((b) => (b ? 'x' : '.')).join('')
// listening (time grid): the R periods shown, one step every 0.125 s; a soft tick every 4 steps
const pos = ref(-1)
function listen() {
  const a = audio(), t0 = a.currentTime + 0.05, dt = 0.125
  for (let t = 0; t < T.value; t++) {
    if (p.value[t % n.value]) click(t0 + t * dt, 1000, 0.3)
    if (t % 4 === 0) click(t0 + t * dt, 300, 0.08)
    setTimeout(() => (pos.value = t), 50 + t * dt * 1000)
  }
  setTimeout(() => (pos.value = -1), 50 + T.value * dt * 1000)
}
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <label><i>N</i> <input type="range" min="4" max="24" v-model.number="n" /> {{ n }}</label>
      <label><i>K</i> (slope <i>K/N</i>) <input type="range" min="0" :max="n" v-model.number="k" /> {{ kk }}</label>
      <label><i>φ</i> <input type="range" min="0" max="1" step="0.01" v-model.number="phi" /> {{ phi.toFixed(2) }}</label>
      <button @click="listen">▶ listen</button>
    </div>
    <svg :viewBox="`0 0 ${W} ${H + 62}`" width="100%">
      <!-- the periods: after N steps the line has climbed exactly K -->
      <g v-for="r in periods" :key="'P' + r">
        <rect v-if="r % 2 === 1" :x="sx(r * n)" :y="Y0 - 14" :width="sx((r + 1) * n) - sx(r * n)" :height="H + 46" fill="var(--vp-c-text-3)" fill-opacity="0.07" />
        <line :x1="sx(r * n)" :y1="Y0 - 14" :x2="sx(r * n)" :y2="H + 32" stroke="var(--vp-c-text-3)" stroke-dasharray="4 4" />
        <text :x="(sx(r * n) + sx((r + 1) * n)) / 2" :y="Y0 - 4" font-size="12" text-anchor="middle" fill="var(--vp-c-text-2)">period {{ r + 1 }}</text>
        <text :x="sx(r * n)" :y="H + 46" font-size="11" text-anchor="middle" fill="var(--vp-c-text-3)">{{ r === 0 ? '0' : r === 1 ? 'N' : r + 'N' }}</text>
      </g>
      <line :x1="sx(T)" :y1="Y0 - 14" :x2="sx(T)" :y2="H + 32" stroke="var(--vp-c-text-3)" stroke-dasharray="4 4" />
      <text :x="sx(T)" :y="H + 46" font-size="11" text-anchor="middle" fill="var(--vp-c-text-3)">{{ R }}N</text>
      <!-- half-integers: crossing one = a step of the staircase -->
      <line v-for="h in halfLines" :key="'h' + h" :x1="X0" :y1="sy(h)" :x2="W - X1" :y2="sy(h)" stroke="var(--vp-c-divider)" stroke-dasharray="2 4" />
      <template v-for="z in yMax - yMin + 1" :key="'z' + z">
        <text v-if="(yMin + z - 1) % yStep === 0" :x="X0 - 8" :y="sy(yMin + z - 1) + 4" font-size="10" text-anchor="end" fill="var(--vp-c-text-3)">{{ yMin + z - 1 }}</text>
      </template>
      <!-- the climb of K per period -->
      <g v-for="r in periods" :key="'K' + r">
        <line :x1="sx((r + 1) * n)" :y1="sy(y(r * n))" :x2="sx((r + 1) * n)" :y2="sy(y((r + 1) * n))" stroke="var(--lg-latent)" stroke-width="1" stroke-dasharray="2 3" />
        <line :x1="sx(r * n)" :y1="sy(y(r * n))" :x2="sx((r + 1) * n)" :y2="sy(y(r * n))" stroke="var(--lg-latent)" stroke-width="1" stroke-dasharray="2 3" />
        <text :x="sx((r + 1) * n) - 5" :y="(sy(y(r * n)) + sy(y((r + 1) * n))) / 2 + 4" font-size="11" text-anchor="end" fill="var(--lg-latent)">+K</text>
      </g>
      <!-- residuals -->
      <line v-for="t in T + 1" :key="'r' + t" :x1="sx(t - 1)" :y1="sy(y(t - 1))" :x2="sx(t - 1)" :y2="sy(c[t - 1])" stroke="var(--lg-latent)" stroke-width="2.5" stroke-opacity="0.55" />
      <!-- the line -->
      <line :x1="sx(0)" :y1="sy(y(0))" :x2="sx(T)" :y2="sy(y(T))" stroke="var(--lg-latent)" stroke-width="2" />
      <!-- its projection onto Z -->
      <path :d="stairs" fill="none" stroke="var(--lg-onset)" stroke-width="2" />
      <circle v-for="t in T + 1" :key="'c' + t" :cx="sx(t - 1)" :cy="sy(c[t - 1])" r="2.8" fill="var(--lg-onset)" />
      <text :x="sx(0) + 8" :y="Y0 + 22" font-size="12" fill="var(--lg-latent)">s[n] = φ + (K/N) n</text>
      <!-- the pattern: first difference of the staircase, the same in every period -->
      <g v-for="t in T" :key="'p' + t">
        <rect :x="sx(t - 1) + 1" :y="H + 8" :width="Math.max(1, cw - 2)" height="16" rx="2" :fill="p[(t - 1) % n] ? 'var(--lg-onset)' : 'var(--vp-c-bg)'" stroke="var(--vp-c-divider)" />
      </g>
      <text :x="X0 - 8" :y="H + 21" font-size="11" text-anchor="end" fill="var(--vp-c-text-2)">x[n]</text>
      <rect v-if="pos >= 0" :x="sx(pos)" :y="Y0 - 14" :width="cw" :height="H + 46" fill="var(--lg-latent)" fill-opacity="0.18" />
    </svg>
    <div class="readout">
      <div>ĉ[n] = P(s[n]) = {{ c.slice(0, n + 1).join(' ') }} …   (first period)</div>
      <div>x[n] = ĉ[n] − ĉ[n−1]     <span class="pattern">{{ toString(p) }}</span>   gaps {{ ioi.join('-') }}   ({{ kk }} ones)</div>
      <div>errors ε[n] = s[n] − ĉ[n], the same in every period; rms {{ rms.toFixed(3) }}</div>
    </div>
    <div class="caption">Orange: the line of slope K/N, drawn over three periods of N steps; thick orange segments: the errors
      ε[n] = s[n] − ĉ[n]. Blue: its projection, sample by sample (the staircase ĉ[n]). In each period the line climbs
      exactly K, an integer: the errors and the pattern x[n] of one period are repeated in the next.</div>
  </div>
</template>
