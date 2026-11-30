<script setup lang="ts">
// Values u_i on a ruler of N steps, their projection P(u_i) = floor(u_i + 1/2)
// and the residual eps_i = u_i - P(u_i), drawn on its own scale [-1/2, 1/2).
import { computed, ref } from 'vue'
import { audio, click } from '../lib/grid'

const props = withDefaults(defineProps<{ mode?: 'pitch' | 'time' }>(), { mode: 'pitch' })

const RATIOS = [{ r: 1, label: '1' }, { r: 5 / 4, label: '5/4' }, { r: 3 / 2, label: '3/2' }]
const TIMES = [0.01, 0.37, 0.76, 1.24, 1.51] // seconds
const DELTA = 0.125 // seconds per step

const nPitch = ref(12)
const n = computed(() => (props.mode === 'pitch' ? nPitch.value : 16))

const P = (v: number) => Math.floor(v + 0.5)
const points = computed(() =>
  props.mode === 'pitch'
    ? RATIOS.map((q) => ({ u: n.value * Math.log2(q.r), label: q.label }))
    : TIMES.map((t) => ({ u: t / DELTA, label: t.toFixed(2) + ' s' })),
)
const proj = computed(() => points.value.map((p) => ({ ...p, z: P(p.u), eps: p.u - P(p.u) })))
const pattern = computed(() => {
  const on = new Set(proj.value.map((p) => ((p.z % n.value) + n.value) % n.value))
  return Array.from({ length: n.value }, (_, i) => (on.has(i) ? 'x' : '.')).join('')
})
// listening (time mode): the events at their played times, or moved to the grid; soft tick on the beats
function listen(onGrid: boolean) {
  const t0 = audio().currentTime + 0.05
  for (let b = 0; b < 4; b++) click(t0 + b * 4 * DELTA, 300, 0.08)
  proj.value.forEach((q) => click(t0 + (onGrid ? q.z : q.u) * DELTA, 1000, 0.3))
}
const fmt = (v: number) => (Math.abs(v) < 5e-4 ? '0' : (v > 0 ? '+' : '−') + Math.abs(v).toFixed(3))

const W = 560, H = 292, PL = 54, PR = 30
const YU = 40, YG = 76 // latent row, grid row
const Y0 = 208, HALF = 60 // residual panel: baseline and half height
const sx = (v: number) => PL + (v / n.value) * (W - PL - PR)
const sy = (e: number) => Y0 - e * 2 * HALF
const ticks = computed(() => Array.from({ length: n.value + 1 }, (_, i) => i))
const every = computed(() => (n.value <= 16 ? 1 : n.value <= 32 ? 2 : 5))
</script>

<template>
  <div class="lg-widget">
    <div v-if="mode === 'pitch'" class="controls">
      <label><i>N</i> <input type="range" min="5" max="53" step="1" v-model.number="nPitch" style="width:240px" /> {{ nPitch }}</label>
      <span style="color: var(--vp-c-text-2)">three frequencies in ratio 4 : 5 : 6</span>
    </div>
    <div v-else class="controls">
      <span><i>N</i> = 16 steps of 0.125 s</span>
      <span style="color: var(--vp-c-text-2)">five event times</span>
      <button @click="listen(false)">▶ as played</button>
      <button @click="listen(true)">▶ on the grid</button>
    </div>

    <svg :viewBox="`0 0 ${W} ${H}`" width="100%">
      <!-- row labels -->
      <text :x="PL - 14" :y="YU + 4" font-size="16" font-style="italic" text-anchor="end" fill="var(--lg-latent)">u</text>
      <text :x="PL - 14" :y="YG + 4" font-size="16" text-anchor="end" fill="var(--lg-onset)">P(<tspan font-style="italic">u</tspan>)</text>
      <text :x="PL - 14" :y="Y0 + 4" font-size="17" font-style="italic" text-anchor="end" fill="var(--lg-latent)">ε</text>

      <!-- the grid -->
      <line :x1="sx(0)" :y1="YG" :x2="sx(n)" :y2="YG" stroke="var(--lg-grid)" stroke-width="1" />
      <g v-for="t in ticks" :key="'t' + t">
        <line :x1="sx(t)" :y1="YG - 5" :x2="sx(t)" :y2="YG + 5" stroke="var(--lg-grid)" stroke-width="1" />
        <text v-if="t % every === 0 && t < n" :x="sx(t)" :y="YG + 23" font-size="13" text-anchor="middle" fill="var(--vp-c-text-3)">{{ t }}</text>
      </g>

      <!-- values, projection -->
      <g v-for="(p, i) in proj" :key="'p' + i">
        <text :x="sx(p.u)" :y="YU - 14" font-size="14" text-anchor="middle" fill="var(--vp-c-text-2)">{{ p.label }}</text>
        <line :x1="sx(p.u)" :y1="YU" :x2="sx(p.z)" :y2="YG" stroke="var(--vp-c-text-3)" stroke-width="1" />
        <circle :cx="sx(p.u)" :cy="YU" r="5" fill="var(--lg-latent)" />
        <circle :cx="sx(p.z)" :cy="YG" r="6" fill="var(--lg-onset)" />
      </g>

      <!-- residual panel -->
      <line :x1="sx(0)" :y1="sy(0.5)" :x2="sx(n)" :y2="sy(0.5)" stroke="var(--vp-c-divider)" stroke-dasharray="3 4" />
      <line :x1="sx(0)" :y1="sy(-0.5)" :x2="sx(n)" :y2="sy(-0.5)" stroke="var(--vp-c-divider)" stroke-dasharray="3 4" />
      <line :x1="sx(0)" :y1="Y0" :x2="sx(n)" :y2="Y0" stroke="var(--lg-grid)" stroke-width="1" />
      <text :x="sx(n) + 4" :y="sy(0.5) + 4" font-size="13" fill="var(--vp-c-text-3)">+½</text>
      <text :x="sx(n) + 4" :y="sy(-0.5) + 4" font-size="13" fill="var(--vp-c-text-3)">−½</text>
      <g v-for="(p, i) in proj" :key="'e' + i">
        <line :x1="sx(p.z)" :y1="Y0" :x2="sx(p.z)" :y2="sy(p.eps)" stroke="var(--lg-latent)" stroke-width="3" />
        <circle :cx="sx(p.z)" :cy="sy(p.eps)" r="4.5" fill="var(--lg-latent)" />
        <text :x="sx(p.z)" :y="p.eps >= 0 ? sy(p.eps) - 11 : sy(p.eps) + 22" font-size="14" text-anchor="middle"
          fill="var(--vp-c-text-1)">{{ fmt(p.eps) }}</text>
      </g>
    </svg>

    <div class="readout">x[n]  {{ pattern }}</div>
    <div class="caption">Orange: the values <i>u</i>. Blue: the nearest grid point P(<i>u</i>). Bottom: the error
      ε = <i>u</i> − P(<i>u</i>), in steps; it always stays between −½ and +½.</div>
  </div>
</template>
