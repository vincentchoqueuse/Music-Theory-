<script setup lang="ts">
// Chapter 6, step 1: one oscillator listens to a rhythm. Its state z is a point of the plane: at each
// step it turns by 2 pi k / N, shrinks a little, and an event pushes it by 1 to the right.
import { computed, onUnmounted, ref } from 'vue'
import { audio, click } from '../lib/grid'
import { RHYTHMS, parse, simulate } from '../lib/oscillators'

const N = 16, BARS = 8, T = N * BARS
const sel = ref(3)
const k = ref(5)
const t = ref(T - 1)
const pattern = computed(() => parse(RHYTHMS[sel.value][1]))
const sim = computed(() => simulate(pattern.value, [k.value], BARS, 0))
const amp = computed(() => sim.value.re.map((v, q) => Math.hypot(v[0], sim.value.im[q][0])))
// where the length settles if the rhythm goes on for ever: the largest length of a late cycle
const limit = computed(() => {
  const s = simulate(pattern.value, [k.value], 60, 0)
  return Math.max(...s.re.slice(-N).map((v, q) => Math.hypot(v[0], s.im.slice(-N)[q][0])))
})
const top = computed(() => Math.max(1.5, limit.value * 1.05, ...amp.value))

// plane
const CX = 150, CY = 160, RAD = 118
const px = (re: number) => CX + (re / top.value) * RAD
const py = (im: number) => CY - (im / top.value) * RAD
const trail = computed(() => {
  const from = Math.max(0, t.value - 15)
  return Array.from({ length: t.value - from + 1 }, (_, c) => from + c)
    .map((q) => `${px(sim.value.re[q][0])},${py(sim.value.im[q][0])}`).join(' ')
})
const now = computed(() => ({ re: sim.value.re[t.value][0], im: sim.value.im[t.value][0] }))
// timeline
const X0 = 330, X1 = 690
const sx = (q: number) => X0 + ((q + 0.5) * (X1 - X0)) / T
const curve = computed(() => amp.value.map((v, q) => `${sx(q)},${285 - (v / top.value) * 150}`).join(' '))

let timer = 0
function play() {
  clearInterval(timer)
  t.value = 0
  const t0 = audio().currentTime + 0.05
  for (let q = 0; q < T; q++) if (pattern.value[q % N]) click(t0 + q * 0.1, 1100, 0.3)
  timer = window.setInterval(() => { if (t.value >= T - 1) clearInterval(timer); else t.value++ }, 100)
}
onUnmounted(() => clearInterval(timer))
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <button v-for="(r, c) in RHYTHMS.slice(0, 5)" :key="r[0]" :class="{ active: sel === c }" @click="sel = c">{{ r[0] }}</button>
    </div>
    <div class="controls">
      <span>oscillator k =</span>
      <button v-for="c in 9" :key="c" :class="{ active: k === c - 1 }" @click="k = c - 1">{{ c - 1 }}</button>
      <label>step <input type="range" min="0" :max="T - 1" v-model.number="t" /> {{ t }}</label>
      <button @click="play">▶ play</button>
    </div>
    <svg viewBox="0 0 700 330" width="100%">
      <!-- the plane of the state -->
      <circle :cx="CX" :cy="CY" :r="RAD" fill="none" stroke="var(--lg-grid)" stroke-opacity="0.4" />
      <line :x1="CX - RAD" :y1="CY" :x2="CX + RAD" :y2="CY" stroke="var(--lg-grid)" stroke-opacity="0.4" />
      <line :x1="CX" :y1="CY - RAD" :x2="CX" :y2="CY + RAD" stroke="var(--lg-grid)" stroke-opacity="0.4" />
      <polyline :points="trail" fill="none" stroke="var(--lg-latent)" stroke-width="1.5" stroke-opacity="0.6" />
      <line :x1="CX" :y1="CY" :x2="px(now.re)" :y2="py(now.im)" stroke="var(--lg-latent)" stroke-width="2.5" />
      <circle :cx="px(now.re)" :cy="py(now.im)" r="7" fill="var(--lg-latent)" />
      <text :x="CX" y="22" font-size="13" text-anchor="middle" fill="var(--vp-c-text-2)">state z of oscillator k = {{ k }}</text>
      <text :x="CX" y="322" font-size="12" text-anchor="middle" fill="var(--vp-c-text-2)">length |z| = {{ amp[t].toFixed(2) }}</text>
      <!-- the timeline -->
      <text :x="X0" y="22" font-size="13" fill="var(--vp-c-text-2)">events heard, eight cycles</text>
      <g v-for="q in T" :key="q">
        <rect v-if="pattern[(q - 1) % N]" :x="sx(q - 1) - 1.5" y="40" width="3" height="34" rx="1.5"
          :fill="q - 1 <= t ? 'var(--lg-onset)' : 'var(--lg-grid)'" :fill-opacity="q - 1 <= t ? 1 : 0.4" />
      </g>
      <line v-for="b in BARS + 1" :key="'b' + b" :x1="X0 + ((b - 1) * (X1 - X0)) / BARS" y1="34" :x2="X0 + ((b - 1) * (X1 - X0)) / BARS" y2="290" stroke="var(--lg-grid)" stroke-opacity="0.35" />
      <text :x="X0" y="118" font-size="13" fill="var(--vp-c-text-2)">length |z|: how much the oscillator is excited</text>
      <line :x1="X0" y1="285" :x2="X1" y2="285" stroke="var(--lg-grid)" />
      <line :x1="X0" :y1="285 - (limit / top) * 150" :x2="X1" :y2="285 - (limit / top) * 150" stroke="var(--lg-latent)" stroke-dasharray="5 4" stroke-opacity="0.8" />
      <text :x="X1" :y="285 - (limit / top) * 150 - 6" font-size="11" text-anchor="end" fill="var(--vp-c-text-2)">never above {{ limit.toFixed(2) }}</text>
      <polyline :points="curve" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
      <line :x1="sx(t)" y1="34" :x2="sx(t)" y2="290" stroke="var(--vp-c-text-1)" stroke-width="1" stroke-dasharray="3 3" />
      <circle :cx="sx(t)" :cy="285 - (amp[t] / top) * 150" r="5" fill="var(--lg-latent)" />
    </svg>
    <div class="caption">Left: the state of the oscillator. At each step it turns by k sixteenths of a turn and shrinks a
      little; each event pushes it one unit to the right. Right: the events, and the length of the state. When the
      events come back each time the state points to the right, the pushes add up and the oscillator is excited;
      otherwise they cancel. The dashed line is the length that the pushes and the shrinking never let it pass.</div>
  </div>
</template>
