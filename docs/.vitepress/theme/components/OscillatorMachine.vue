<script setup lang="ts">
// Chapter 6, step 3: the whole machine in time. It hears a rhythm a few times, then plays alone.
import { computed, onUnmounted, ref } from 'vue'
import { audio, click } from '../lib/grid'
import { RHYTHMS, fewest, halfLife, parse, simulate } from '../lib/oscillators'

const N = 16, ALONE = 3
const sel = ref(3)
const heard = ref(3)
const bars = ref(2) // the memory halves in this many cycles
const mode = ref<'all' | 'fewest'>('all')
const now = ref(-1)
const pattern = computed(() => parse(RHYTHMS[sel.value][1]))
const rho = computed(() => halfLife(N, bars.value))
const ks = computed(() => (mode.value === 'all' ? [0, 1, 2, 3, 4, 5, 6, 7, 8] : fewest(pattern.value, rho.value) ?? [0, 1, 2, 3, 4, 5, 6, 7, 8]))
const sim = computed(() => simulate(pattern.value, ks.value, heard.value, ALONE, rho.value))
const T = computed(() => (heard.value + ALONE) * N)
const amp = computed(() => sim.value.re.map((row, t) => row.map((v, q) => Math.hypot(v, sim.value.im[t][q]))))
const amax = computed(() => Math.max(1, ...amp.value.flat()))
const str = (p: number[]) => p.map((v) => (v ? 'x' : '.')).join('')
const last = computed(() => sim.value.x.slice(-N))

const X0 = 70, X1 = 690
const sx = (t: number) => X0 + ((t + 0.5) * (X1 - X0)) / T.value
const wcell = computed(() => (X1 - X0) / T.value)
const ROW = 14, TOP = 78
const base = computed(() => TOP + ks.value.length * ROW + 120)
const curve = computed(() => sim.value.u.map((v, t) => `${sx(t)},${base.value - Math.max(Math.min(v, 1.3), -0.3) * 80}`).join(' '))

let timers: number[] = []
function listen() {
  timers.forEach(clearTimeout); timers = []
  const t0 = audio().currentTime + 0.05
  sim.value.x.forEach((v, t) => {
    if (v) click(t0 + t * 0.125, t < heard.value * N ? 1100 : 700, 0.3)
    if (t % 4 === 0) click(t0 + t * 0.125, 220, 0.1, 0.08)
    timers.push(window.setTimeout(() => (now.value = t), 50 + t * 125))
  })
  timers.push(window.setTimeout(() => (now.value = -1), 50 + T.value * 125))
}
onUnmounted(() => timers.forEach(clearTimeout))
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <button v-for="(r, c) in RHYTHMS" :key="r[0]" :class="{ active: sel === c }" @click="sel = c">{{ r[0] }}</button>
    </div>
    <div class="controls">
      <label>cycles heard <input type="range" min="1" max="6" v-model.number="heard" /> {{ heard }}</label>
      <label>memory halves in <select v-model.number="bars"><option :value="1">1 cycle</option><option :value="2">2 cycles</option><option :value="4">4 cycles</option></select></label>
      <button :class="{ active: mode === 'all' }" @click="mode = 'all'">all 9 oscillators</button>
      <button :class="{ active: mode === 'fewest' }" @click="mode = 'fewest'">fewest</button>
      <button @click="listen">▶ listen</button>
    </div>
    <svg :viewBox="`0 0 700 ${base + 40}`" width="100%">
      <line v-for="b in heard + ALONE + 1" :key="b" :x1="X0 + (b - 1) * N * wcell" y1="30" :x2="X0 + (b - 1) * N * wcell" :y2="base + 8" stroke="var(--lg-grid)" stroke-opacity="0.35" />
      <line :x1="X0 + heard * N * wcell" y1="14" :x2="X0 + heard * N * wcell" :y2="base + 14" stroke="var(--vp-c-text-1)" stroke-dasharray="4 4" />
      <text :x="X0 + heard * N * wcell - 6" y="24" font-size="12" text-anchor="end" fill="var(--vp-c-text-2)">heard</text>
      <text :x="X0 + heard * N * wcell + 6" y="24" font-size="12" fill="var(--vp-c-text-2)">alone</text>
      <text :x="X0 - 8" y="56" font-size="11" text-anchor="end" fill="var(--vp-c-text-2)">x[n]</text>
      <g v-for="(v, t) in sim.x" :key="t">
        <rect v-if="v" :x="sx(t) - 2.5" y="36" width="5" height="30" rx="2" :fill="t < heard * N ? 'var(--lg-grid)' : 'var(--lg-onset)'" />
      </g>
      <g v-for="(k, q) in ks" :key="'k' + k">
        <text :x="X0 - 8" :y="TOP + q * ROW + 11" font-size="10" text-anchor="end" fill="var(--vp-c-text-2)">k = {{ k }}</text>
        <rect v-for="(row, t) in amp" :key="t" :x="X0 + t * wcell" :y="TOP + q * ROW" :width="wcell + 0.4" :height="ROW - 2"
          fill="var(--lg-latent)" :fill-opacity="0.04 + (0.96 * row[q]) / amax" />
      </g>
      <line :x1="X0" :y1="base" :x2="X1" :y2="base" stroke="var(--lg-grid)" />
      <line :x1="X0" :y1="base - 40" :x2="X1" :y2="base - 40" stroke="var(--vp-c-text-1)" stroke-dasharray="3 3" stroke-opacity="0.7" />
      <text :x="X0 - 8" :y="base - 36" font-size="11" text-anchor="end" fill="var(--vp-c-text-2)">1/2</text>
      <text :x="X0 - 8" :y="base + 4" font-size="11" text-anchor="end" fill="var(--vp-c-text-2)">0</text>
      <text :x="X0 - 8" :y="base - 76" font-size="11" text-anchor="end" fill="var(--vp-c-text-2)">x̂[n] 1</text>
      <polyline :points="curve" fill="none" stroke="var(--lg-latent)" stroke-width="1.8" />
      <line v-if="now >= 0" :x1="sx(now)" y1="30" :x2="sx(now)" :y2="base + 8" stroke="var(--vp-c-text-1)" />
      <text v-for="b in heard + ALONE" :key="'l' + b" :x="X0 + (b - 0.5) * N * wcell" :y="base + 28" font-size="11" text-anchor="middle" fill="var(--vp-c-text-3)">cycle {{ b }}</text>
    </svg>
    <div class="readout">
      <div>heard <span class="pattern">{{ str(pattern) }}</span>  {{ heard }} time{{ heard > 1 ? 's' : '' }}, oscillators k = {{ ks.join(', ') }}</div>
      <div>plays <span class="pattern">{{ str(last) }}</span>  {{ str(last) === str(pattern) ? 'the rhythm is held' : str(last).includes('x') ? 'another rhythm' : 'silence: not heard often enough' }}</div>
    </div>
    <div class="caption">Top: the events, heard (grey) then played by the machine (blue). Middle: how much each oscillator is
      excited. Bottom: the expectation x̂[n]; once alone, the machine plays an event whenever it reaches 1/2.</div>
  </div>
</template>
