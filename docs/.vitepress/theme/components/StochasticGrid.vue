<script setup lang="ts">
import { computed, ref } from 'vue'
import { audio, click, evenLatent, mod, project, toString } from '../lib/grid'

const props = withDefaults(defineProps<{ n?: number; k?: number }>(), { n: 16, k: 5 })
const n = ref(props.n)
const k = ref(props.k)
const sigma = ref(0.3)
const model = ref<'jitter' | 'uniform'>('jitter')
const seed = ref(1)

// small deterministic PRNG (mulberry32) so that the page renders identically on server and client
function rng(s: number) {
  return () => {
    s |= 0; s = (s + 0x6d2b79f5) | 0
    let t = Math.imul(s ^ (s >>> 15), 1 | s)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}
function gauss(r: () => number) {
  return Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r())
}
function draw(r: () => number): number[] {
  if (model.value === 'uniform') return Array.from({ length: k.value }, () => r() * n.value)
  return evenLatent(k.value, n.value).map((x) => x + sigma.value * gauss(r))
}

const one = computed(() => project(draw(rng(seed.value)), n.value))
const TRIALS = 3000
const stats = computed(() => {
  const r = rng(12345 + seed.value)
  const freq = new Array(n.value).fill(0)
  const ref0 = toString(project(evenLatent(k.value, n.value), n.value).pattern)
  let same = 0, lost = 0
  for (let i = 0; i < TRIALS; i++) {
    const p = project(draw(r), n.value)
    p.pattern.forEach((b, t) => (freq[t] += b))
    if (toString(p.pattern) === ref0) same++
    lost += k.value - p.pattern.reduce((a, b) => a + b, 0)
  }
  return { freq: freq.map((f) => f / TRIALS), same: same / TRIALS, lost: lost / TRIALS }
})

const W = 640, H = 200, X0 = 20
const sx = (x: number) => X0 + (x / n.value) * (W - 2 * X0)
function play() {
  const a = audio()
  const t0 = a.currentTime + 0.05, step = 0.125
  for (let rep = 0; rep < 2; rep++)
    one.value.latent.forEach((x) => click(t0 + (rep * n.value + x) * step, 700, 0.3))
  for (let rep = 0; rep < 2; rep++)
    one.value.pattern.forEach((b, t) => b && click(t0 + (2 + rep) * n.value * step + t * step, 1200, 0.3))
}
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <label>model
        <select v-model="model"><option value="jitter">even + Gaussian jitter</option><option value="uniform">uniform (Poisson-like)</option></select>
      </label>
      <label><i>K</i> <input type="range" min="1" :max="n" v-model.number="k" /> {{ k }}</label>
      <label v-if="model === 'jitter'">σ <input type="range" min="0" max="2" step="0.01" v-model.number="sigma" /> {{ sigma.toFixed(2) }} step</label>
      <button @click="seed++">↻ new draw</button>
      <button @click="play" title="twice the latent rhythm, then twice its projection">▶ latent, then projected</button>
    </div>
    <svg :viewBox="`0 0 ${W} ${H}`" :width="W" :height="H">
      <text :x="X0" y="16" font-size="11" fill="var(--vp-c-text-2)">one draw: latent (orange) → grid (blue)</text>
      <line :x1="sx(0)" y1="40" :x2="sx(n)" y2="40" stroke="var(--lg-latent)" stroke-dasharray="2 4" />
      <g v-for="t in n" :key="t">
        <rect :x="sx(t - 1) + 2" y="70" :width="sx(1) - sx(0) - 4" height="18" rx="3"
          :fill="one.pattern[t - 1] ? 'var(--lg-onset)' : 'var(--vp-c-bg)'" stroke="var(--lg-grid)" />
      </g>
      <g v-for="(x, j) in one.latent" :key="j">
        <line :x1="sx(x)" y1="40" :x2="sx(one.grid[j] + 0.5)" y2="70" stroke="var(--lg-latent)" />
        <circle :cx="sx(x)" cy="40" r="5" fill="var(--lg-latent)" />
      </g>
      <text :x="X0" y="118" font-size="11" fill="var(--vp-c-text-2)">P(x[n] = 1) for each step n ({{ TRIALS }} draws)</text>
      <g v-for="(f, t) in stats.freq" :key="'f' + t">
        <rect :x="sx(t) + 2" :y="190 - f * 60" :width="sx(1) - sx(0) - 4" :height="f * 60" fill="var(--lg-onset)" fill-opacity="0.75" />
      </g>
      <line :x1="sx(0)" y1="190" :x2="sx(n)" y2="190" stroke="var(--lg-grid)" />
    </svg>
    <div class="readout">
      <div>x[n] (this draw) <span class="pattern">{{ toString(one.pattern) }}</span></div>
      <div>P(maximally even pattern, phase 0) = {{ stats.same.toFixed(3) }}</div>
      <div>mean number of events lost to collisions (K − Σ x[n]) = {{ stats.lost.toFixed(3) }}</div>
    </div>
    <div class="caption">Each latent event time is τ[n] = n·N/K + w[n], w[n] ~ 𝒩(0, σ²), n = 0..K−1 (jitter model). Small σ: the grid absorbs the noise and the
      even pattern survives. Large σ: the projection becomes a random rhythm whose step probabilities still remember the latent.</div>
  </div>
</template>
