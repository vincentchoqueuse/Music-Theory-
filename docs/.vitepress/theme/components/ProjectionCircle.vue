<script setup lang="ts">
import { computed, ref } from 'vue'
import PatternStrip from './PatternStrip.vue'
import { audio, click, evenLatent, evenness, intervals, nameScale, project, toString, tone,
  type Rule } from '../lib/grid'

const props = withDefaults(defineProps<{ n?: number; k?: number; phase?: number; mode?: 'rhythm' | 'pitch' }>(), {
  n: 16, k: 5, phase: 0, mode: 'rhythm',
})

const n = ref(props.n)
const k = ref(props.k)
const phase = ref(props.phase)
const rule = ref<Rule>('round')

const kk = computed(() => Math.min(k.value, n.value))
const proj = computed(() => project(evenLatent(kk.value, n.value, phase.value), n.value, rule.value))
const rms = computed(() => Math.sqrt(proj.value.residual.reduce((a, r) => a + r * r, 0) / Math.max(1, kk.value)))
const collisions = computed(() => kk.value - proj.value.pattern.reduce((a, b) => a + b, 0))
const name = computed(() => (n.value === 12 ? nameScale(proj.value.pattern) : ''))

const S = 320, C = S / 2, R = 120, RL = 96
const ang = (x: number) => (2 * Math.PI * x) / n.value - Math.PI / 2
const pt = (x: number, r: number) => ({ x: C + r * Math.cos(ang(x)), y: C + r * Math.sin(ang(x)) })
// grid points are labelled by their index in Z_n; in pitch mode the note name follows, small and grey
const noteName = (t: number) => (props.mode === 'pitch' && n.value === 12
  ? ['C', 'D♭', 'D', 'E♭', 'E', 'F', 'F♯', 'G', 'A♭', 'A', 'B♭', 'B'][t] : '')

function arcPath(x0: number, x1: number, r: number) {
  const a = pt(x0, r), b = pt(x1, r)
  const large = Math.abs(x1 - x0) > n.value / 2 ? 1 : 0
  const sweep = x1 > x0 ? 1 : 0
  return `M ${a.x} ${a.y} A ${r} ${r} 0 ${large} ${sweep} ${b.x} ${b.y}`
}

const active = ref(-1)
const keyboard = computed(() => props.mode === 'pitch' && n.value === 12)
function mark(idx: number, at: number, a: AudioContext) {
  setTimeout(() => (active.value = idx), Math.max(0, (at - a.currentTime) * 1000))
}
function play() {
  const a = audio()
  const t0 = a.currentTime + 0.05
  if (props.mode === 'pitch') {
    const notes = [...new Set(proj.value.grid)].sort((x, y) => x - y)
    const seq = notes.concat([notes[0] + n.value])
    seq.forEach((s, i) => { tone(t0 + i * 0.3, 60 + (s * 12) / n.value); mark(s % n.value, t0 + i * 0.3, a) })
    mark(-1, t0 + seq.length * 0.3, a)
  } else {
    const step = 0.125
    for (let rep = 0; rep < 2; rep++)
      for (let t = 0; t < n.value; t++) {
        const time = t0 + (rep * n.value + t) * step
        if (proj.value.pattern[t]) click(time, t === 0 ? 1500 : 1000, 0.35)
        else click(time, 3000, 0.03, 0.02)
        mark(t, time, a)
      }
    mark(-1, t0 + 2 * n.value * step, a)
  }
}
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <label><i>N</i> <input type="range" min="3" max="24" v-model.number="n" /> {{ n }}</label>
      <label><i>K</i> <input type="range" min="1" :max="n" v-model.number="k" /> {{ kk }}</label>
      <label>offset <i>φ</i> <input type="range" min="0" :max="n" step="0.01" v-model.number="phase" /> {{ phase.toFixed(2) }}</label>
      <label>rule
        <select v-model="rule"><option>round</option><option>floor</option><option>ceil</option></select>
      </label>
      <button @click="play">▶ play</button>
    </div>
    <svg :viewBox="`${noteName(0) ? -12 : 0} ${noteName(0) ? -12 : 0} ${S + (noteName(0) ? 24 : 0)} ${S + (noteName(0) ? 24 : 0)}`"
      :width="S + (noteName(0) ? 24 : 0)" :height="S + (noteName(0) ? 24 : 0)">
      <circle :cx="C" :cy="C" :r="R" fill="none" stroke="var(--lg-grid)" stroke-width="1" />
      <circle :cx="C" :cy="C" :r="RL" fill="none" stroke="var(--lg-latent)" stroke-width="1" stroke-dasharray="2 4" />
      <!-- before projection: the regular polygon of the latent points -->
      <polygon v-if="kk >= 2" :points="proj.latent.map((x) => `${pt(x, RL).x},${pt(x, RL).y}`).join(' ')"
        fill="var(--lg-latent)" fill-opacity="0.10" stroke="var(--lg-latent)" stroke-width="1.5" />
      <!-- after projection: the same polygon, deformed onto the grid -->
      <polygon v-if="kk >= 2" :points="proj.grid.map((g) => `${pt(g, R).x},${pt(g, R).y}`).join(' ')"
        fill="none" stroke="var(--lg-onset)" stroke-width="1.5" stroke-dasharray="5 3" />
      <g v-for="t in n" :key="'g' + t">
        <line :x1="pt(t - 1, R - 6).x" :y1="pt(t - 1, R - 6).y" :x2="pt(t - 1, R + 6).x" :y2="pt(t - 1, R + 6).y"
          stroke="var(--lg-grid)" />
        <circle :cx="pt(t - 1, R).x" :cy="pt(t - 1, R).y" r="7"
          :fill="proj.pattern[t - 1] ? 'var(--lg-onset)' : 'var(--vp-c-bg)'" stroke="var(--lg-grid)" />
        <text :x="pt(t - 1, R + 22).x" :y="pt(t - 1, R + 22).y" font-size="11" text-anchor="middle"
          dominant-baseline="middle" fill="var(--vp-c-text-2)">{{ t - 1 }}</text>
        <text v-if="noteName(t - 1)" :x="pt(t - 1, R + 35).x" :y="pt(t - 1, R + 35).y" font-size="8.5" text-anchor="middle"
          dominant-baseline="middle" fill="var(--vp-c-text-3)">{{ noteName(t - 1) }}</text>
      </g>
      <g v-for="(x, j) in proj.latent" :key="'l' + j">
        <path :d="arcPath(x, x - proj.residual[j], RL)" fill="none" stroke="var(--lg-latent)" stroke-width="3" />
        <line :x1="pt(x - proj.residual[j], RL).x" :y1="pt(x - proj.residual[j], RL).y"
          :x2="pt(proj.grid[j], R - 8).x" :y2="pt(proj.grid[j], R - 8).y" stroke="var(--lg-latent)" stroke-width="1" />
        <circle :cx="pt(x, RL).x" :cy="pt(x, RL).y" r="5" fill="var(--lg-latent)" />
      </g>
      <text :x="C" :y="C - 8" font-size="13" text-anchor="middle" fill="var(--vp-c-text-1)">Z<tspan baseline-shift="sub" font-size="9">{{ n }}</tspan></text>
      <text :x="C" :y="C + 12" font-size="11" text-anchor="middle" fill="var(--vp-c-text-2)">K = {{ kk }}</text>
    </svg>
    <PatternStrip :pattern="proj.pattern" :kind="keyboard ? 'keyboard' : 'sequencer'" :active="active" />
    <div class="readout">
      <div>x[n]      <span class="pattern">{{ toString(proj.pattern) }}</span></div>
      <div>gaps      {{ intervals(proj.pattern).join('-') }}</div>
      <div>ε         {{ proj.residual.map((r) => (r >= 0 ? '+' : '') + r.toFixed(2)).join(' ') }}   (rms {{ rms.toFixed(3) }} step)</div>
      <div>evenness  {{ evenness(proj.pattern).toFixed(3) }}<template v-if="collisions">   ({{ collisions }} collision{{ collisions > 1 ? 's' : '' }})</template></div>
      <div v-if="name" class="tr">scale     {{ name }}</div>
    </div>
    <div class="caption">Orange: the latent event times τ[n] = φ + n·N/K and their <b>regular</b> polygon, before projection; the
      thick arcs are the residuals ε. Blue: the data x[n] on ℤ<sub>{{ n }}</sub> and the same polygon after
      projection, deformed (dashed) unless K divides N.</div>
  </div>
</template>

<style scoped>
.tr { color: var(--vp-c-text-3); }
</style>
