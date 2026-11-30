<script setup lang="ts">
// Event generators (port of latentgrid.generators): a continuous latent s(t), a decision rule,
// and the projection onto the grid Z_N. Continuous rules emit real times tau_i, projected with a
// residual eps_i = tau_i - P(tau_i); grid rules decide on the samples s[n].
import { computed, ref } from 'vue'

type Method = 'crossing' | 'peaks' | 'fire' | 'topk' | 'threshold' | 'random'
const props = withDefaults(defineProps<{ method?: Method; m?: number; m2?: number; a2?: number; fixed?: boolean }>(),
  { method: 'peaks', m: 5, m2: 3, a2: 0, fixed: false })

const N = 16
const OS = 128
const method = ref<Method>(props.method)
const m = ref(props.m)
const m2 = ref(props.m2)
const a2 = ref(props.a2)
const phi = ref(0.1)
const level = ref(0)
const K = ref(5)
const seed = ref(1)

const s = (t: number) =>
  Math.cos(2 * Math.PI * ((m.value * t) / N - phi.value)) + a2.value * Math.cos((2 * Math.PI * m2.value * t) / N)
const rate = (t: number) => Math.max(0, s(t) - level.value)
const mod = (v: number, n: number) => ((v % n) + n) % n
const P = (v: number) => Math.floor(v + 0.5)

const samples = computed(() => Array.from({ length: N }, (_, n) => s(n)))
const continuous = computed(() => method.value === 'crossing' || method.value === 'peaks' || method.value === 'fire')

// continuous rules: real event times in [0, N)
const times = computed<number[]>(() => {
  const out: number[] = []
  const L = N * OS
  if (method.value === 'crossing') {
    for (let i = 0; i < L; i++) {
      const a = s(i / OS) - level.value, b = s((i + 1) / OS) - level.value
      if (a < 0 && b >= 0) out.push(mod((i + -a / (b - a)) / OS, N))
    }
  } else if (method.value === 'peaks') {
    for (let i = 0; i < L; i++) {
      const p = s((i - 1) / OS), v = s(i / OS), q = s((i + 1) / OS)
      if (v > p && v >= q && v >= level.value) {
        const den = p - 2 * v + q
        out.push(mod((i + (den !== 0 ? (0.5 * (p - q)) / den : 0)) / OS, N))
      }
    }
  }
  else if (method.value === 'fire' && K.value > 0) {
    // integrate r(t) = max(0, s(t) - level); fire each time the integral gains total / K
    const c = [0]
    for (let i = 0; i < L; i++) c.push(c[i] + 0.5 * (rate(i / OS) + rate((i + 1) / OS)) / OS)
    const total = c[L]
    if (total > 0) {
      let i = 0
      for (let q = 0; q < K.value; q++) {
        const target = ((q + 0.5) * total) / K.value
        while (i < L && c[i + 1] < target) i++
        const d = c[i + 1] - c[i]
        out.push((i + (d > 0 ? (target - c[i]) / d : 0)) / OS)
      }
    }
  }
  return out.sort((x, y) => x - y)
})
const projected = computed(() => times.value.map((t) => {
  const z = mod(P(t), N)
  let e = t - P(t)
  return { t, z, e, tDraw: t > N - 0.5 ? t - N : t }
}))

function rng(a: number) { // mulberry32
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}
const prob = computed(() => samples.value.map((v) => 1 / (1 + Math.exp(-4 * (v - level.value)))))

const pattern = computed<number[]>(() => {
  const x = new Array(N).fill(0)
  if (continuous.value) projected.value.forEach((p) => (x[p.z] = 1))
  else if (method.value === 'topk') {
    samples.value.map((v, n) => ({ v, n })).sort((a, b) => b.v - a.v || a.n - b.n).slice(0, K.value).forEach((o) => (x[o.n] = 1))
  } else if (method.value === 'threshold') samples.value.forEach((v, n) => (x[n] = v >= level.value ? 1 : 0))
  else { const r = rng(seed.value * 7919); prob.value.forEach((p, n) => (x[n] = r() < p ? 1 : 0)) }
  return x
})
const count = computed(() => pattern.value.reduce((a, b) => a + b, 0))
const rms = computed(() => (projected.value.length ? Math.sqrt(projected.value.reduce((a, p) => a + p.e * p.e, 0) / projected.value.length) : 0))
// level actually used by "K largest": halfway between the K-th and (K+1)-th samples
const topkLevel = computed(() => {
  const v = [...samples.value].sort((a, b) => b - a)
  if (K.value <= 0 || K.value >= N) return null
  return (v[K.value - 1] + v[K.value]) / 2
})
const shownLevel = computed(() => (method.value === 'topk' ? topkLevel.value : level.value))

const W = 600, H = 300, PL = 44, PR = 14
const YT = 16, YB = 170, AMP = 2.05
const YR = 232, CH = 26 // grid row centre and cell height
const sx = (t: number) => PL + ((t + 0.5) / N) * (W - PL - PR)
const sy = (v: number) => (YT + YB) / 2 - (v / AMP) * ((YB - YT) / 2)
const curve = computed(() => {
  let d = ''
  for (let i = 0; i <= N * 16; i++) { const t = -0.5 + i / 16; d += `${i ? 'L' : 'M'}${sx(t).toFixed(1)},${sy(s(t)).toFixed(1)} ` }
  return d
})
const area = computed(() => {
  let d = `M${sx(-0.5)},${sy(level.value)} `
  for (let i = 0; i <= N * 16; i++) { const t = -0.5 + i / 16; d += `L${sx(t).toFixed(1)},${sy(Math.max(s(t), level.value)).toFixed(1)} ` }
  return d + `L${sx(N - 0.5)},${sy(level.value)} Z`
})
const cells = Array.from({ length: N }, (_, n) => n)
const fmt = (v: number) => (v >= 0 ? '+' : '−') + Math.abs(v).toFixed(2)
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <label v-if="!fixed">decision
        <select v-model="method">
          <option value="peaks">maxima above a threshold</option>
          <option value="crossing">level crossing</option>
          <option value="fire">integrate and fire</option>
          <option value="threshold">threshold, fixed level</option>
          <option value="topk">threshold, level set for K events</option>
          <option value="random">random draw</option>
        </select>
      </label>
      <label v-if="method === 'topk' || method === 'fire'"><i>K</i> <input type="range" min="0" max="16" step="1" v-model.number="K" /> {{ K }}</label>
      <label v-if="method !== 'topk'">threshold <i>λ</i> <input type="range" min="-2" max="2" step="0.01" v-model.number="level" /> {{ level.toFixed(2) }}</label>
      <button v-if="method === 'random'" @click="seed++">redraw</button>
    </div>
    <div class="controls">
      <label><i>m</i> <input type="range" min="1" max="8" step="1" v-model.number="m" /> {{ m }}</label>
      <label><i>φ</i> <input type="range" min="0" max="1" step="0.01" v-model.number="phi" /> {{ phi.toFixed(2) }}</label>
      <label>second sinusoid <input type="range" min="0" max="1" step="0.01" v-model.number="a2" /> {{ a2.toFixed(2) }}</label>
    </div>

    <svg :viewBox="`0 0 ${W} ${H}`" width="100%">
      <!-- Voronoi cells of the grid -->
      <line v-for="n in N + 1" :key="'b' + n" :x1="sx(n - 1.5)" :y1="YT" :x2="sx(n - 1.5)" :y2="YR + CH / 2"
        stroke="var(--vp-c-divider)" stroke-dasharray="2 4" />
      <!-- latent, zero line, level -->
      <line :x1="sx(-0.5)" :y1="sy(0)" :x2="sx(N - 0.5)" :y2="sy(0)" stroke="var(--lg-grid)" stroke-width="0.6" />
      <line v-if="shownLevel !== null" :x1="sx(-0.5)" :y1="sy(shownLevel)" :x2="sx(N - 0.5)" :y2="sy(shownLevel)"
        stroke="var(--vp-c-text-2)" stroke-width="1" stroke-dasharray="6 4" />
      <text v-if="shownLevel !== null" :x="PL - 6" :y="sy(shownLevel) + 4" font-size="13" font-style="italic" text-anchor="end" fill="var(--vp-c-text-2)">λ</text>
      <path v-if="method === 'fire'" :d="area" fill="var(--lg-latent)" fill-opacity="0.18" stroke="none" />
      <path :d="curve" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
      <text :x="PL - 6" :y="YT + 12" font-size="13" font-style="italic" text-anchor="end" fill="var(--lg-latent)">s(t)</text>

      <!-- grid rules: the samples -->
      <template v-if="!continuous">
        <g v-for="n in cells" :key="'s' + n">
          <line :x1="sx(n)" :y1="sy(0)" :x2="sx(n)" :y2="sy(samples[n])" :stroke="pattern[n] ? 'var(--lg-onset)' : 'var(--lg-grid)'" :stroke-width="pattern[n] ? 2 : 1" />
          <circle :cx="sx(n)" :cy="sy(samples[n])" :r="pattern[n] ? 5 : 3" :fill="pattern[n] ? 'var(--lg-onset)' : 'var(--lg-grid)'" />
        </g>
      </template>
      <!-- continuous rules: event times, then projection with its residual -->
      <template v-else>
        <g v-for="(p, i) in projected" :key="'c' + i">
          <line :x1="sx(p.tDraw)" :y1="sy(s(p.t))" :x2="sx(p.tDraw)" :y2="YR - CH / 2 - 12" stroke="var(--lg-latent)" stroke-width="1" stroke-dasharray="3 3" />
          <circle :cx="sx(p.tDraw)" :cy="sy(s(p.t))" r="4.5" fill="var(--lg-latent)" />
          <line :x1="sx(p.tDraw)" :y1="YR - CH / 2 - 12" :x2="sx(p.tDraw - p.e)" :y2="YR - CH / 2 - 12" stroke="var(--lg-latent)" stroke-width="4" />
          <circle :cx="sx(p.tDraw)" :cy="YR - CH / 2 - 12" r="3.5" fill="var(--lg-latent)" />
        </g>
        <text :x="PL - 6" :y="YR - CH / 2 - 8" font-size="13" font-style="italic" text-anchor="end" fill="var(--lg-latent)">ε</text>
      </template>

      <!-- the data x[n] -->
      <g v-for="n in cells" :key="'x' + n">
        <rect :x="sx(n - 0.5) + 2" :y="YR - CH / 2" :width="sx(n + 0.5) - sx(n - 0.5) - 4" :height="CH" rx="4"
          :fill="pattern[n] ? 'var(--lg-onset)' : 'transparent'" stroke="var(--lg-grid)" stroke-width="1" />
        <text :x="sx(n)" :y="YR + CH / 2 + 16" font-size="11" text-anchor="middle" fill="var(--vp-c-text-3)">{{ n }}</text>
        <rect v-if="method === 'random'" :x="sx(n - 0.5) + 2" :y="YR + CH / 2 + 22" :width="(sx(n + 0.5) - sx(n - 0.5) - 4) * prob[n]" height="4" rx="2" fill="var(--lg-latent)" />
      </g>
      <text :x="PL - 6" :y="YR + 4" font-size="13" font-style="italic" text-anchor="end" fill="var(--lg-onset)">x[n]</text>
      <text v-if="method === 'random'" :x="PL - 6" :y="YR + CH / 2 + 28" font-size="11" font-style="italic" text-anchor="end" fill="var(--lg-latent)">p[n]</text>
    </svg>

    <div class="readout">x[n]  {{ pattern.map((b) => (b ? 'x' : '.')).join('') }}   ·   {{ count }} events<span v-if="continuous">   ·   rms ε = {{ rms.toFixed(3) }} step</span></div>
    <div class="caption">
      <span v-if="continuous">Decision in continuous time (orange points), then projection onto the grid; the thick segments are the errors ε.</span>
      <span v-else>Decision on the samples s[n]: the events are on the grid by construction, there is no error in time.</span>
    </div>
  </div>
</template>
