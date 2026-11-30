<script setup lang="ts">
// Choosing N with the cost of chapter 4. On a grid of N equal steps, a ratio ρ is replaced by the
// nearest ratio of the grid, 2^(n/N) with n = P(N log2 ρ). J(N) is the sum of the costs of the four
// ratios as the grid plays them (latentgrid.sound.grid_cost), to compare with the exact ratios.
import { computed, onBeforeUnmount, ref } from 'vue'
import { audio, soundCost } from '../lib/grid'

const ALL = [
  { label: '5/4', r: 5 / 4 }, { label: '4/3', r: 4 / 3 }, { label: '3/2', r: 3 / 2 }, { label: '5/3', r: 5 / 3 },
]
const NMAX = 53, F = 220, HC = 6
const P = (v: number) => Math.floor(v + 0.5)
const N = ref(12)
const heard = ref(2) // ratio played by the buttons
const steps = (m: number) => ALL.map((q) => P(m * Math.log2(q.r)))
const holds = (m: number) => { const s = steps(m); return new Set(s).size === s.length && s.every((n) => n > 0 && n < m) }
const J = (m: number) => steps(m).reduce((acc, n) => acc + soundCost(Math.pow(2, n / m)), 0)
const FLOOR = ALL.reduce((acc, q) => acc + soundCost(q.r), 0)
const bars = (() => {
  let best = Infinity
  return Array.from({ length: NMAX }, (_, c) => {
    const m = c + 1, ok = holds(m), cost = J(m), record = ok && cost < best - 1e-12
    if (record) best = cost
    return { m, ok, cost, record }
  })
})()
const rows = computed(() => ALL.map((q) => {
  const n = P(N.value * Math.log2(q.r)), rg = Math.pow(2, n / N.value)
  return { ...q, v: Math.log2(q.r), n, rg, c: soundCost(rg), c0: soundCost(q.r) }
}))
const dots = computed(() => Array.from({ length: N.value + 1 }, (_, n) => ({ n, v: n / N.value, c: soundCost(Math.pow(2, n / N.value)) })))

// two voices of 6 components, as in the cost
let live: { o: OscillatorNode[]; g: GainNode } | null = null
const on = ref<null | 'exact' | 'grid'>(null)
function stop() {
  if (live) {
    const t = audio().currentTime
    live.g.gain.cancelScheduledValues(t); live.g.gain.setTargetAtTime(0, t, 0.02); live.o.forEach((o) => o.stop(t + 0.2))
  }
  live = null; on.value = null
}
function play(which: 'exact' | 'grid') {
  const same = on.value === which
  stop()
  if (same) return
  const ctx = audio(), t = ctx.currentTime
  const imag = new Float32Array(HC + 1), real = new Float32Array(HC + 1)
  for (let k = 1; k <= HC; k++) imag[k] = 1 / k
  const w = ctx.createPeriodicWave(real, imag), g = ctx.createGain()
  g.gain.setValueAtTime(0, t); g.gain.setTargetAtTime(0.14, t, 0.02)
  g.connect(ctx.destination)
  const ratio = which === 'exact' ? ALL[heard.value].r : rows.value[heard.value].rg
  const o = [F, F * ratio].map((hz) => { const os = ctx.createOscillator(); os.setPeriodicWave(w); os.frequency.value = hz; os.connect(g); os.start(t); return os })
  live = { o, g }; on.value = which
}
onBeforeUnmount(stop)

// drawing: the cost on a logarithmic axis, then J(N)
const W = 640, PL = 46, PR = 16
const CT = 30, CB = 150, CMAX = 0.28
const xv = (v: number) => PL + v * (W - PL - PR)
const yc = (c: number) => CB - (Math.min(c, CMAX) / CMAX) * (CB - CT)
const curvePath = (() => {
  let d = ''
  for (let m = 0; m <= 600; m++) d += `${m ? 'L' : 'M'}${xv(m / 600).toFixed(1)},${yc(soundCost(Math.pow(2, m / 600))).toFixed(1)} `
  return d
})()
const H = 360, BT = 215, BB = H - 34, CAP = 0.07
const bw = (W - PL - PR) / NMAX
const bx = (m: number) => PL + (m - 1) * bw
const by = (c: number) => BB - (Math.min(Math.max(c - FLOOR, 0), CAP) / CAP) * (BB - BT)
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <label><i>N</i> <input type="range" min="1" :max="NMAX" step="1" v-model.number="N" style="width:200px" @input="stop" /> {{ N }}</label>
      <span>listen to</span>
      <button v-for="(q, m) in ALL" :key="q.label" :class="{ active: m === heard }" @click="heard = m; stop()">{{ q.label }}</button>
      <button :class="{ active: on === 'exact' }" @click="play('exact')">{{ on === 'exact' ? '■' : '▶' }} exact</button>
      <button :class="{ active: on === 'grid' }" @click="play('grid')">{{ on === 'grid' ? '■' : '▶' }} on the grid</button>
    </div>
    <div class="readout">cost on the grid (exact): <template v-for="(q, m) in rows" :key="q.label">{{ m ? ' · ' : '' }}{{ q.label }} → step {{ q.n }}: {{ q.c.toFixed(3) }} ({{ q.c0.toFixed(3) }})</template>
      · J({{ N }}) = {{ J(N).toFixed(3) }} · exact ratios: {{ FLOOR.toFixed(3) }}<template v-if="!holds(N)"> · the four ratios do not fall on four distinct steps</template></div>
    <svg :viewBox="`0 0 ${W} ${H}`" width="100%">
      <!-- the cost c(ρ) on a logarithmic axis, and the N + 1 ratios of the grid -->
      <text :x="PL" :y="14" font-size="12" fill="var(--vp-c-text-2)">cost c(ρ), and the ratios of the grid of N equal steps</text>
      <line :x1="xv(0)" :y1="CB" :x2="xv(1)" :y2="CB" stroke="var(--lg-grid)" />
      <path :d="curvePath" fill="none" stroke="var(--vp-c-text-1)" stroke-width="1.6" />
      <g v-for="q in rows" :key="'t' + q.label">
        <line :x1="xv(q.v)" :y1="CT - 2" :x2="xv(q.v)" :y2="CB" stroke="var(--lg-latent)" stroke-width="1.5" stroke-dasharray="4 3" />
        <text :x="xv(q.v)" :y="CT - 6" font-size="12" text-anchor="middle" fill="var(--lg-latent)">{{ q.label }}</text>
      </g>
      <g v-for="d in dots" :key="'d' + d.n">
        <line :x1="xv(d.v)" :y1="CB" :x2="xv(d.v)" :y2="CB + 5" stroke="var(--vp-c-text-3)" />
        <circle :cx="xv(d.v)" :cy="yc(d.c)" r="2.6" fill="var(--lg-grid)" />
      </g>
      <circle v-for="q in rows" :key="'p' + q.label" :cx="xv(q.n / N)" :cy="yc(q.c)" r="5.5" fill="var(--lg-onset)" />
      <text :x="xv(0)" :y="CB + 19" font-size="11" text-anchor="middle" fill="var(--vp-c-text-3)">1</text>
      <text :x="xv(1)" :y="CB + 19" font-size="11" text-anchor="middle" fill="var(--vp-c-text-3)">2</text>
      <text :x="xv(0.5)" :y="CB + 19" font-size="11" text-anchor="middle" fill="var(--vp-c-text-3)">ratio ρ (logarithmic axis)</text>
      <!-- J(N) against N -->
      <text :x="PL" :y="BT - 14" font-size="12" fill="var(--vp-c-text-2)">J(N): cost of the four ratios as the grid plays them</text>
      <g v-for="c in [0, 0.02, 0.04, 0.06]" :key="'y' + c">
        <line :x1="PL" :y1="by(FLOOR + c)" :x2="W - PR" :y2="by(FLOOR + c)" :stroke="c ? 'var(--vp-c-divider)' : 'var(--lg-latent)'" :stroke-dasharray="c ? '3 4' : ''" />
        <text :x="PL - 6" :y="by(FLOOR + c) + 4" font-size="11" text-anchor="end" :fill="c ? 'var(--vp-c-text-3)' : 'var(--lg-latent)'">{{ (FLOOR + c).toFixed(3) }}</text>
      </g>
      <g v-for="b in bars" :key="b.m" style="cursor:pointer" @click="N = b.m; stop()">
        <rect :x="bx(b.m)" :y="BT" :width="bw" :height="BB - BT" :fill="b.m === N ? 'var(--lg-latent)' : 'transparent'" fill-opacity="0.15" />
        <rect v-if="b.ok" :x="bx(b.m) + 1.5" :y="by(b.cost)" :width="bw - 3" :height="Math.max(1.5, BB - by(b.cost))" rx="1.5"
          :fill="b.record ? 'var(--lg-onset)' : 'var(--lg-grid)'" :fill-opacity="b.record ? 1 : 0.45" />
        <text v-if="b.m === N || (b.record && Math.abs(b.m - N) !== 1)" :x="bx(b.m) + bw / 2" :y="BB + 16" font-size="11" text-anchor="middle"
          :font-weight="700" :fill="b.m === N ? 'var(--lg-latent)' : 'var(--lg-onset)'">{{ b.m }}</text>
      </g>
      <text :x="W - PR" :y="H - 2" font-size="12" font-style="italic" text-anchor="end" fill="var(--vp-c-text-2)">N</text>
    </svg>
    <div class="caption">Top: the cost of chapter 4. Orange: the four exact ratios. Grey dots: the ratios of the grid.
      Blue dots: the ratios of the grid that replace the four exact ones. Bottom: J(N) for every N; the orange line
      is the cost of the exact ratios, blue bars are the grids that beat every smaller one, and there is no bar when
      two of the four ratios fall on the same step. Press a bar to choose N.</div>
  </div>
</template>

<style scoped>
button { margin: 0 3px; padding: 2px 10px; border: 1px solid var(--vp-c-divider); border-radius: 6px; font-size: 13px; }
button.active { border-color: var(--lg-onset); color: var(--lg-onset); font-weight: 700; }
.readout { margin: 4px 0; }
</style>
